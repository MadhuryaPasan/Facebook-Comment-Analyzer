from collections.abc import Iterator
from datetime import date, datetime, time, timedelta, timezone
from typing import Any, Literal, Self, TypeVar

import requests
from pydantic import BaseModel, ValidationError

from .exceptions import (
    ConfigurationError,
    ExpiredAccessToken,
    FacebookAPIError,
    InvalidAccessToken,
    InvalidPageIDError,
    InvalidRequestError,
    InvalidResponse,
    NetworkError,
    PermissionDeniedError,
    RateLimitError,
)
from .models import (
    FBComment,
    FBCommentPage,
    FBPage,
    FBPost,
    GraphErrorResponse,
    FBPostPage,
)

ModelT = TypeVar("ModelT", bound=BaseModel)

CommentOrder = Literal["chronological", "reverse_chronological"]


class GraphClient:
    POST_FIELDS = [
        "id",
        "message",
        "story",
        "permalink_url",
        "created_time",
        "admin_creator",
        "full_picture",
        "shares",
        "is_hidden",
        "attachments{url,media,media_type}",
        "comments.limit(0).summary(true)",
        "reactions.type(LIKE).limit(0).summary(true).as(like)",
        "reactions.type(LOVE).limit(0).summary(true).as(love)",
        "reactions.type(CARE).limit(0).summary(true).as(care)",
        "reactions.type(HAHA).limit(0).summary(true).as(haha)",
        "reactions.type(WOW).limit(0).summary(true).as(wow)",
        "reactions.type(SAD).limit(0).summary(true).as(sad)",
        "reactions.type(ANGRY).limit(0).summary(true).as(angry)",
    ]

    COMMENT_FIELDS = [
        "id",
        "message",
        "created_time",
        "attachment",
        "from",
        "parent{id}",
        "like_count",
        "comment_count",
        "permalink_url",
        "is_hidden",
        "reactions.type(LIKE).limit(0).summary(true).as(like)",
        "reactions.type(LOVE).limit(0).summary(true).as(love)",
        "reactions.type(CARE).limit(0).summary(true).as(care)",
        "reactions.type(HAHA).limit(0).summary(true).as(haha)",
        "reactions.type(WOW).limit(0).summary(true).as(wow)",
        "reactions.type(SAD).limit(0).summary(true).as(sad)",
        "reactions.type(ANGRY).limit(0).summary(true).as(angry)",
    ]

    # Fields the models need; always added even if the caller passes custom `fields`
    REQUIRED_POST_FIELDS = ["id", "created_time"]
    REQUIRED_COMMENT_FIELDS = ["id", "created_time"]
    REQUIRED_PAGE_FIELDS = ["id", "name"]

    PAGE_FIELDS = [
        "id",
        "name",
        "about",
        "category",
        "fan_count",
        "followers_count",
        "link",
    ]

    def __init__(
        self,
        token: str,
        page_id: str,
        base_url: str = "https://graph.facebook.com/v27.0",
        pagination_size: int = 100,
    ):
        self.token = token
        self.page_id = page_id
        self.base_url = base_url.rstrip("/") if isinstance(base_url, str) else base_url
        self.timeout = (5, 30)
        self.pagination_size = self._validate_pagination_size(pagination_size)
        self.session = requests.Session()
        try:
            self.validate_inputs()
        except Exception:
            self.session.close()
            raise

    # ---------- Lifecycle ----------

    def close(self) -> None:
        """Close the HTTP session. Safe to call more than once."""
        self.session.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.close()

    # ---------- HTTP ----------

    def _request_url(
        self, method: str, url: str, params: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Send a request to a full URL (also used for paging.next URLs)."""
        try:
            response = self.session.request(
                method, url=url, params=params, timeout=self.timeout
            )
        except requests.RequestException as exc:
            raise NetworkError(f"Request failed: {type(exc).__name__}") from None
        return self._raise_for_graph_error(response)

    def _send_request(
        self, method: str, endpoint: str, params: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Send a request to an endpoint like 'me' or '{page_id}/posts', adding the token."""
        params = dict(params or {})
        params["access_token"] = self.token
        return self._request_url(method, f"{self.base_url}/{endpoint}", params)

    @staticmethod
    def _raise_for_graph_error(response: requests.Response) -> dict[str, Any]:
        status = response.status_code

        try:
            data = response.json()
        except ValueError:
            raise InvalidResponse(
                f"Non-JSON response (HTTP {status})", status
            ) from None

        if not isinstance(data, dict):
            raise InvalidResponse(f"Unexpected response format (HTTP {status})", status)

        if "error" not in data:
            if not 200 <= status < 300:
                raise InvalidResponse(
                    f"HTTP {status} without a Graph API error body", status
                )
            return data

        try:
            error = GraphErrorResponse.model_validate(data).error
        except ValidationError:
            raise InvalidResponse(
                f"Malformed Graph API error body (HTTP {status})", status
            ) from None

        if error.code == 190:
            if error.error_subcode == 463:
                exc_class = ExpiredAccessToken
            else:
                exc_class = InvalidAccessToken
        elif error.code == 10 or 200 <= error.code <= 299:
            exc_class = PermissionDeniedError
        elif error.code in (4, 17, 32, 613):
            exc_class = RateLimitError
        elif error.code == 100:
            exc_class = InvalidRequestError
        else:
            exc_class = FacebookAPIError

        raise exc_class(error, status)

    def _paginate(
        self,
        endpoint: str,
        params: dict[str, Any],
        max_results: int | None = None,
    ) -> Iterator[dict[str, Any]]:
        """
        Yield items of a collection endpoint, following paging.next.

        max_results: stop after this many items in total (None = all of them).
        """
        if max_results is not None:
            # Don't ask Facebook for a bigger page than we will use
            params = {
                **params,
                "limit": min(params.get("limit", max_results), max_results),
            }

        yielded = 0
        data = self._send_request("GET", endpoint, params)

        while True:
            items = data.get("data", [])
            if not isinstance(items, list):
                raise InvalidResponse(
                    "Invalid paginated response: 'data' must be a list."
                )

            for item in items:
                if max_results is not None and yielded >= max_results:
                    return  # limit reached: no more pages are requested
                yield item
                yielded += 1

            if max_results is not None and yielded >= max_results:
                return

            paging = data.get("paging") or {}
            if not isinstance(paging, dict):
                raise InvalidResponse(
                    "Invalid paginated response: 'paging' must be an object."
                )

            next_url = paging.get("next")
            if not next_url:
                break

            data = self._request_url("GET", self._validate_pagination_url(next_url))

    # ---------- Validation ----------

    def validate_inputs(self) -> None:
        if not isinstance(self.token, str) or not self.token.strip():
            raise ConfigurationError("Token is required.")
        if not isinstance(self.base_url, str) or not self.base_url.strip():
            raise ConfigurationError("Base URL is required.")
        self.page_id = self._validate_object_id(self.page_id, "page_id")

        me = self._send_request("GET", "me", {"fields": "id,name"})

        if me.get("id") != self.page_id:
            raise InvalidPageIDError(
                f"Token belongs to {me.get('name')}'s page ({me.get('id')}), "
                f"not page_id {self.page_id}. Use the Page access token."
            )

    @staticmethod
    def _validate_object_id(object_id: str, name: str) -> str:
        """Check an ID before putting it into a URL path."""
        if not isinstance(object_id, str):
            raise ConfigurationError(
                f"{name} must be a string, got {type(object_id).__name__}."
            )

        object_id = object_id.strip()

        if (
            not object_id
            or object_id in {".", ".."}
            or any(char in object_id for char in "/?#%&")
            or any(char.isspace() for char in object_id)
        ):
            raise ConfigurationError(f"Invalid {name}: {object_id!r}")

        return object_id

    @staticmethod
    def _validate_pagination_size(pagination_size: int) -> int:
        if isinstance(pagination_size, bool) or not isinstance(pagination_size, int):
            raise ConfigurationError("pagination_size must be an integer.")
        if not 1 <= pagination_size <= 1000:
            raise ConfigurationError("pagination_size must be between 1 and 1000.")
        return pagination_size

    def _validate_pagination_url(self, url: str) -> str:
        if not isinstance(url, str) or not url.startswith(f"{self.base_url}/"):
            raise InvalidResponse("Unexpected pagination URL.")
        return url

    @staticmethod
    def _build_fields(fields: list[str], required: list[str]) -> str:
        """Join fields into one comma-separated string, adding any required ones that are missing."""
        cleaned = [f.strip() for f in fields if isinstance(f, str) and f.strip()]
        if not cleaned:
            raise ConfigurationError("fields must be a non-empty list of strings.")

        # Compare base names so "from{id,name}" counts as "from"
        base_names = {f.split("{", 1)[0].split(".", 1)[0] for f in cleaned}
        missing = [f for f in required if f not in base_names]
        return ",".join(missing + cleaned)

    def _fields_param(
        self, fields: list[str] | None, default: list[str], required: list[str]
    ) -> str:
        return self._build_fields(fields if fields is not None else default, required)

    def _collection_params(
        self,
        fields: list[str] | None,
        default: list[str],
        required: list[str],
        pagination_size: int | None,
    ) -> dict[str, Any]:
        """Build the fields + limit params shared by every collection request."""
        limit = (
            self.pagination_size
            if pagination_size is None
            else self._validate_pagination_size(pagination_size)
        )
        return {"fields": self._fields_param(fields, default, required), "limit": limit}

    @staticmethod
    def _to_model(model: type[ModelT], payload: dict[str, Any]) -> ModelT:
        """Validate a Graph API object, turning validation failures into InvalidResponse."""
        try:
            return model.model_validate(payload)
        except ValidationError as exc:
            problems = "; ".join(
                f"{'.'.join(str(p) for p in err['loc']) or '<root>'}: {err['msg']}"
                for err in exc.errors()
            )
            raise InvalidResponse(
                f"Facebook returned an invalid {model.__name__}: {problems}"
            ) from None

    @staticmethod
    def _to_utc_datetime(value: date | datetime, name: str) -> datetime:
        """
        Turn a date or datetime into a timezone-aware UTC datetime.

        date            -> midnight (00:00) UTC of that day
        naive datetime  -> assumed to be UTC
        aware datetime  -> converted to UTC
        """
        if isinstance(
            value, datetime
        ):  # check datetime first: datetime is a subclass of date
            dt = value if value.tzinfo else value.replace(tzinfo=timezone.utc)
        elif isinstance(value, date):
            dt = datetime.combine(value, time.min, tzinfo=timezone.utc)
        else:
            raise ConfigurationError(
                f"{name} must be a date or datetime, got {type(value).__name__}."
            )

        dt = dt.astimezone(timezone.utc)
        if dt > datetime.now(timezone.utc):
            raise ConfigurationError(f"{name} cannot be in the future.")
        return dt

    @classmethod
    def _to_until_bound(cls, value: date | datetime | None) -> datetime | None:
        """Convert an inclusive date-only until to the next midnight UTC (exclusive)."""
        if value is None:
            return None
        bound = cls._to_utc_datetime(value, "until")
        if isinstance(value, datetime):
            return bound
        return bound + timedelta(days=1)

    @staticmethod
    def _validate_max_results(max_results: int | None) -> int | None:
        if max_results is None:
            return None
        if isinstance(max_results, bool) or not isinstance(max_results, int):
            raise ConfigurationError("max_results must be an integer or None.")
        if max_results < 1:
            raise ConfigurationError("max_results must be at least 1.")
        return max_results

    @staticmethod
    def _validate_order(order: str) -> str:
        if order not in ("chronological", "reverse_chronological"):
            raise ConfigurationError(
                "order must be 'chronological' or 'reverse_chronological'."
            )
        return order

    # ---------- Page ----------

    def get_page_info(self, fields: list[str] | None = None) -> FBPage:
        """Fetch information about the configured Page."""
        data = self._send_request(
            "GET",
            self.page_id,
            {
                "fields": self._fields_param(
                    fields, self.PAGE_FIELDS, self.REQUIRED_PAGE_FIELDS
                )
            },
        )
        return self._to_model(FBPage, data)

    # ---------- Posts ----------

    # def get_posts(
    #     self,
    #     since: date | datetime | None = None,
    #     max_results: int | None = None,
    #     pagination_size: int | None = None,
    #     fields: list[str] | None = None,
    # ) -> Iterator[FBPost]:
    #     """
    #     Yield posts on the Page, newest first.

    #     since=date(2026, 12, 1) -> only posts created from that day until now
    #     max_results=10          -> only the 10 newest posts (combined with `since`: at most 10 in that range)
    #     """
    #     since_dt = self._to_utc_datetime(since, "since") if since is not None else None
    #     max_results = self._validate_max_results(max_results)

    #     params = self._collection_params(
    #         fields, self.POST_FIELDS, self.REQUIRED_POST_FIELDS, pagination_size
    #     )
    #     if since_dt is not None:
    #         params["since"] = int(
    #             since_dt.timestamp()
    #         )  # Graph API expects a Unix timestamp

    #     for item in self._paginate(f"{self.page_id}/posts", params, max_results):
    #         post = self._to_model(FBPost, item)

    #         # Safety net: posts come newest first, so the first older post means we're done
    #         if since_dt is not None and post.created_time < since_dt:
    #             return

    #         yield post

    def get_post_details(self, post_id: str, fields: list[str] | None = None) -> FBPost:
        """Fetch a single post by its ID."""
        post_id = self._validate_object_id(post_id, "post_id")
        data = self._send_request(
            "GET",
            post_id,
            {
                "fields": self._fields_param(
                    fields, self.POST_FIELDS, self.REQUIRED_POST_FIELDS
                )
            },
        )
        return self._to_model(FBPost, data)

    # def get_all_posts(self):
    #     {}

    # ---------- Comments ----------

    def get_comments(
        self,
        post_id: str,
        max_results: int | None = None,
        include_replies: bool = True,
        order: CommentOrder = "chronological",
        pagination_size: int | None = None,
        fields: list[str] | None = None,
    ) -> Iterator[FBComment]:
        """
        Yield the comments on a post.

        include_replies=True  -> comments AND replies in one flat list (filter=stream);
                                 replies have `parent` set to the comment they answer.
        include_replies=False -> top-level comments only (filter=toplevel).
        max_results=10        -> stop after 10 items (replies count as items too when included).
        """
        post_id = self._validate_object_id(post_id, "post_id")
        max_results = self._validate_max_results(max_results)
        params = self._collection_params(
            fields, self.COMMENT_FIELDS, self.REQUIRED_COMMENT_FIELDS, pagination_size
        )
        params["filter"] = "stream" if include_replies else "toplevel"
        params["order"] = self._validate_order(order)
        for item in self._paginate(f"{post_id}/comments", params, max_results):
            yield self._to_model(FBComment, item)

    def get_replies(
        self,
        comment_id: str,
        max_results: int | None = None,
        order: CommentOrder = "chronological",
        pagination_size: int | None = None,
        fields: list[str] | None = None,
    ) -> Iterator[FBComment]:
        """Yield the replies to one comment. max_results=10 → only the first 10 replies."""
        comment_id = self._validate_object_id(comment_id, "comment_id")
        max_results = self._validate_max_results(max_results)
        params = self._collection_params(
            fields, self.COMMENT_FIELDS, self.REQUIRED_COMMENT_FIELDS, pagination_size
        )
        params["order"] = self._validate_order(order)
        for item in self._paginate(f"{comment_id}/comments", params, max_results):
            yield self._to_model(FBComment, item)

    def get_comment_details(
        self, comment_id: str, fields: list[str] | None = None
    ) -> FBComment:
        """Fetch a single comment (or reply) by its ID."""
        comment_id = self._validate_object_id(comment_id, "comment_id")
        data = self._send_request(
            "GET",
            comment_id,
            {
                "fields": self._fields_param(
                    fields, self.COMMENT_FIELDS, self.REQUIRED_COMMENT_FIELDS
                )
            },
        )
        return self._to_model(FBComment, data)

    def create_reply(self, comment_id: str, message: str) -> dict[str, Any]:
        """Create a Page reply to a comment and return Meta's creation response."""
        comment_id = self._validate_object_id(comment_id, "comment_id")
        if not isinstance(message, str) or not message.strip():
            raise ConfigurationError("Reply message cannot be empty.")
        return self._send_request(
            "POST", f"{comment_id}/comments", {"message": message.strip()}
        )

    def delete_comment(self, comment_id: str) -> dict[str, Any]:
        """Delete a Page comment or reply that the configured token can manage."""
        comment_id = self._validate_object_id(comment_id, "comment_id")
        return self._send_request("DELETE", comment_id)

    def get_comment_threads(
        self,
        post_id: str,
        max_threads: int | None = None,
        order: CommentOrder = "chronological",
        pagination_size: int | None = None,
        fields: list[str] | None = None,
    ) -> list[FBComment]:
        """
        Return the comments on a post as a tree, replies nested at their real depth:

            [ {comment, replies: [ {comment, replies: [...]}, ... ]}, ... ]

        max_threads=None -> all threads: one paged request (filter=stream), tree built from `parent` links.
        max_threads=10   -> only the first 10 top-level comments, each with its full reply tree
                            (replies fetched per comment, only where comment_count > 0).
        """
        max_threads = self._validate_max_results(max_threads)

        if max_threads is not None:
            return [
                self._build_thread(top, order, pagination_size, fields)
                for top in self.get_comments(
                    post_id,
                    max_results=max_threads,
                    include_replies=False,
                    order=order,
                    pagination_size=pagination_size,
                    fields=fields,
                )
            ]

        all_comments = list(
            self.get_comments(
                post_id,
                include_replies=True,
                order=order,
                pagination_size=pagination_size,
                fields=fields,
            )
        )
        return self._build_tree(all_comments)

    def get_comments_page(
        self,
        post_id: str,
        since: date | datetime | None = None,
        until: date | datetime | None = None,
        order: CommentOrder = "chronological",
        pagination_size: int | None = None,
        fields: list[str] | None = None,
        after: str | None = None,
        get_all: bool = False,
        max_results: int | None = None,
        include_replies: bool = False,
    ) -> FBCommentPage:
        """Fetch comments for a post as one page or across all Meta pages.

        Args:
            post_id: Facebook post ID whose comments are requested.
            since: Include comments created on or after this date or datetime.
            until: Include comments created on or before this date or datetime.
            order: Preferred Graph ordering, chronological or reverse_chronological.
            pagination_size: Number of comments requested per Meta page.
            fields: Graph fields to request. Defaults to COMMENT_FIELDS.
            after: Cursor returned by a previous response for load-more requests.
            get_all: Follow Meta's paging.next links until exhausted when True.
            max_results: Optional overall cap. Valid only when get_all=True; omit
                it to fetch all available matching comments.
            include_replies: Include replies in the returned stream when True;
                otherwise request top-level comments only.

        Returns:
            FBCommentPage with data and count. In one-page mode, has_more and
            next_cursor support loading the next Meta page.
        """
        post_id = self._validate_object_id(post_id, "post_id")
        since_dt = self._to_utc_datetime(since, "since") if since is not None else None
        until_dt = self._to_until_bound(until)
        if since_dt and until_dt and since_dt > until_dt:
            raise ConfigurationError("since must be earlier than or equal to until.")
        max_results = self._validate_max_results(max_results)
        if max_results is not None and not get_all:
            raise ConfigurationError("max_results requires get_all=True.")

        params = self._collection_params(fields, self.COMMENT_FIELDS, self.REQUIRED_COMMENT_FIELDS, pagination_size)
        params["filter"] = "stream" if include_replies else "toplevel"
        params["order"] = self._validate_order(order)
        if since_dt is not None:
            params["since"] = int(since_dt.timestamp())
        if until_dt is not None:
            params["until"] = int(until_dt.timestamp())
        if get_all:
            raw_items = list(self._paginate(f"{post_id}/comments", params, max_results))
            page = {"has_more": False, "next_cursor": None}
        else:
            page = self._request_collection_page(f"{post_id}/comments", params, after)
            raw_items = page["items"]

        comments: list[FBComment] = []
        for item in raw_items:
            comment = self._to_model(FBComment, item)
            if since_dt is not None and comment.created_time < since_dt:
                continue
            if until_dt is not None and (
                comment.created_time > until_dt if isinstance(until, datetime)
                else comment.created_time >= until_dt
            ):
                continue
            comments.append(comment)
        return FBCommentPage(
            data=comments,
            count=len(comments),
            has_more=page["has_more"] if not get_all else False,
            next_cursor=page["next_cursor"] if not get_all else None,
        )

    def get_replies_page(
        self,
        comment_id: str,
        since: date | datetime | None = None,
        until: date | datetime | None = None,
        order: CommentOrder = "chronological",
        pagination_size: int | None = None,
        fields: list[str] | None = None,
        after: str | None = None,
        get_all: bool = False,
        max_results: int | None = None,
        include_nested_replies: bool = False,
    ) -> FBCommentPage:
        """Fetch replies for a comment as one page or across all Meta pages.

        Args:
            comment_id: Parent comment ID.
            since: Include replies created on or after this date or datetime.
            until: Include replies created on or before this date or datetime.
            order: Preferred Graph ordering, chronological or reverse_chronological.
            pagination_size: Number of replies requested per Meta page.
            fields: Graph fields to request. Defaults to COMMENT_FIELDS.
            after: Cursor returned by a previous response for load-more requests.
            get_all: Follow Meta's paging.next links until exhausted when True.
            max_results: Optional overall cap. Valid only when get_all=True; omit
                it to fetch all available matching replies.
            include_nested_replies: Recursively fetch child replies for each result.

        Returns:
            FBCommentPage with reply data and load-more metadata when applicable.
        """
        comment_id = self._validate_object_id(comment_id, "comment_id")
        since_dt = self._to_utc_datetime(since, "since") if since is not None else None
        until_dt = self._to_until_bound(until)
        if since_dt and until_dt and since_dt > until_dt:
            raise ConfigurationError("since must be earlier than or equal to until.")
        max_results = self._validate_max_results(max_results)
        if max_results is not None and not get_all:
            raise ConfigurationError("max_results requires get_all=True.")
        params = self._collection_params(fields, self.COMMENT_FIELDS, self.REQUIRED_COMMENT_FIELDS, pagination_size)
        params["order"] = self._validate_order(order)
        if since_dt is not None:
            params["since"] = int(since_dt.timestamp())
        if until_dt is not None:
            params["until"] = int(until_dt.timestamp())
        if get_all:
            raw_items = list(self._paginate(f"{comment_id}/comments", params, max_results))
            page = {"has_more": False, "next_cursor": None}
        else:
            page = self._request_collection_page(f"{comment_id}/comments", params, after)
            raw_items = page["items"]
        replies: list[FBComment] = []
        for item in raw_items:
            reply = self._to_model(FBComment, item)
            if since_dt is not None and reply.created_time < since_dt:
                continue
            if until_dt is not None and (
                reply.created_time > until_dt if isinstance(until, datetime)
                else reply.created_time >= until_dt
            ):
                continue
            if include_nested_replies and reply.comment_count:
                reply = reply.model_copy(update={
                    "replies": self._load_reply_tree(reply, order, pagination_size, fields)
                })
            replies.append(reply)
        return FBCommentPage(
            data=replies,
            count=len(replies),
            has_more=page["has_more"] if not get_all else False,
            next_cursor=page["next_cursor"] if not get_all else None,
        )

    def _load_reply_tree(
        self, comment: FBComment, order: CommentOrder,
        pagination_size: int | None, fields: list[str] | None,
        seen: frozenset[str] = frozenset(),
    ) -> list[FBComment]:
        """Recursively load child comments, guarding against malformed cycles."""
        seen = seen | {comment.id}
        children: list[FBComment] = []
        for child in self.get_replies(comment.id, order=order, pagination_size=pagination_size, fields=fields):
            if child.id in seen:
                continue
            if child.comment_count:
                child = child.model_copy(update={
                    "replies": self._load_reply_tree(child, order, pagination_size, fields, seen)
                })
            children.append(child)
        return children

    @staticmethod
    def _build_tree(comments: list[FBComment]) -> list[FBComment]:
        """Turn a flat list of comments + replies into a nested tree using each comment's parent_id."""
        by_id = {c.id: c for c in comments}

        children: dict[str, list[FBComment]] = {}
        roots: list[FBComment] = []
        for c in comments:
            if c.parent_id and c.parent_id in by_id and c.parent_id != c.id:
                children.setdefault(c.parent_id, []).append(c)
            else:
                # Top-level comment, or a reply whose parent we can't see (hidden/deleted): its own thread
                roots.append(c)

        def build(comment: FBComment, path: set[str]) -> FBComment:
            path = path | {comment.id}  # guards against a parent cycle in bad data
            kids = [k for k in children.get(comment.id, []) if k.id not in path]
            return comment.model_copy(update={"replies": [build(k, path) for k in kids]})

        return [build(root, set()) for root in roots]

    def _build_thread(
        self,
        comment: FBComment,
        order: CommentOrder,
        pagination_size: int | None,
        fields: list[str] | None,
        _seen: frozenset[str] = frozenset(),
    ) -> FBComment:
        """Fetch a comment's replies (and their replies, ...) with get_replies and nest them."""
        seen = _seen | {comment.id}
        replies: list[FBComment] = []

        if comment.comment_count > 0:
            for reply in self.get_replies(
                comment.id, order=order, pagination_size=pagination_size, fields=fields
            ):
                if reply.id not in seen:
                    replies.append(self._build_thread(reply, order, pagination_size, fields, seen))

        return comment.model_copy(update={"replies": replies})

    def _request_collection_page(
        self,
        endpoint: str,
        params: dict[str, Any],
        after: str | None = None,
    ) -> dict[str, Any]:
        """Fetch one Graph collection page, optionally starting after a cursor."""
        request_params = dict(params)

        if after:
            request_params["after"] = after

        response = self._send_request("GET", endpoint, request_params)

        items = response.get("data", [])
        if not isinstance(items, list):
            raise InvalidResponse("Invalid paginated response: 'data' must be a list.")

        paging = response.get("paging") or {}
        if not isinstance(paging, dict):
            raise InvalidResponse(
                "Invalid paginated response: 'paging' must be an object."
            )

        cursors = paging.get("cursors") or {}
        if not isinstance(cursors, dict):
            cursors = {}

        return {
            "items": items,
            "has_more": bool(paging.get("next")),
            "next_cursor": cursors.get("after"),
        }

    # In backendmini/libs/meta_graph_client/client.py

    def _request_collection_page(
        self,
        endpoint: str,
        params: dict[str, Any],
        after: str | None = None,
    ) -> dict[str, Any]:
        """Fetch one Graph collection page, optionally starting after a cursor."""
        request_params = dict(params)

        if after:
            request_params["after"] = after

        response = self._send_request("GET", endpoint, request_params)

        items = response.get("data", [])
        if not isinstance(items, list):
            raise InvalidResponse("Invalid paginated response: 'data' must be a list.")

        paging = response.get("paging") or {}
        if not isinstance(paging, dict):
            raise InvalidResponse(
                "Invalid paginated response: 'paging' must be an object."
            )

        cursors = paging.get("cursors") or {}
        if not isinstance(cursors, dict):
            cursors = {}

        return {
            "items": items,
            "has_more": bool(paging.get("next")),
            "next_cursor": cursors.get("after"),
        }

    def get_all_posts(
        self,
        since: date | datetime | None = None,
        until: date | datetime | None = None,
        pagination_size: int | None = None,
        fields: list[str] | None = None,
        after: str | None = None,
        get_all: bool = False,
        max_results: int | None = None,
    ) -> FBPostPage:
        """
        Fetch posts from the configured Facebook Page.

        By default, fetch one page of posts for a load-more flow. Pass the returned
        `next_cursor` as `after` on the next call. Set `get_all=True` to follow Meta's
        `paging.next` links and collect posts from multiple pages.

        Args:
            since: Include posts created on or after this date or datetime.
            until: Include posts created on or before this date or datetime.
            pagination_size: Number of posts to request per Meta page. Defaults to the
                client's configured page size.
            fields: Graph API fields to request. Defaults to `POST_FIELDS`.
            after: Meta cursor from a previous response, used to load the next page.
                Ignored when `get_all=True`.
            get_all: If True, follow Meta's next-page links until no pages remain or
                `max_results` is reached. If False, fetch only one page.
            max_results: Optional maximum total number of posts to return. Applies
                only when `get_all=True`. Must be at least 1; `0` is invalid.
                Omit it to fetch all available posts without a total-results cap.

        Returns:
            FBPostPage containing the posts and count. In load-more mode, it also
            includes `has_more` and `next_cursor` for requesting the next page.
        """
        since_dt = self._to_utc_datetime(since, "since") if since is not None else None
        until_dt = self._to_until_bound(until)
        if since_dt and until_dt and since_dt > until_dt:
            raise ConfigurationError("since must be earlier than or equal to until.")
        max_results = self._validate_max_results(max_results)

        if max_results is not None and not get_all:
            raise ConfigurationError("max_results can only be used when get_all=True.")

        params = self._collection_params(
            fields,
            self.POST_FIELDS,
            self.REQUIRED_POST_FIELDS,
            pagination_size,
        )

        if since_dt is not None:
            params["since"] = int(since_dt.timestamp())
        if until_dt is not None:
            params["until"] = int(until_dt.timestamp())

        endpoint = f"{self.page_id}/posts"

        if get_all:
            posts: list[FBPost] = []

            for item in self._paginate(endpoint, params, max_results):
                post = self._to_model(FBPost, item)

                # Meta returns posts newest first.
                if since_dt is not None and post.created_time < since_dt:
                    break
                if until_dt is not None and (
                    post.created_time > until_dt if isinstance(until, datetime)
                    else post.created_time >= until_dt
                ):
                    continue

                posts.append(post)

            return FBPostPage(
                data=posts,
                count=len(posts),
                has_more=False,
                next_cursor=None,
            )

        page = self._request_collection_page(
            endpoint=endpoint,
            params=params,
            after=after,
        )

        posts = []
        for item in page["items"]:
            post = self._to_model(FBPost, item)

            if since_dt is not None and post.created_time < since_dt:
                break
            if until_dt is not None and (
                post.created_time > until_dt if isinstance(until, datetime)
                else post.created_time >= until_dt
            ):
                continue

            posts.append(post)

        return FBPostPage(
            data=posts,
            count=len(posts),
            has_more=page["has_more"],
            next_cursor=page["next_cursor"],
        )


# from collections.abc import Iterator
# from datetime import date, datetime, time, timezone
# from typing import Any, Literal, Self, TypeVar

# import requests
# from pydantic import BaseModel, ValidationError

# from .exceptions import (
#     ConfigurationError,
#     ExpiredAccessToken,
#     FacebookAPIError,
#     InvalidAccessToken,
#     InvalidPageIDError,
#     InvalidRequestError,
#     InvalidResponse,
#     NetworkError,
#     PermissionDeniedError,
#     RateLimitError,
# )
# from .models import FBComment, FBCommentThread, FBPage, FBPost, GraphErrorResponse

# ModelT = TypeVar("ModelT", bound=BaseModel)

# CommentOrder = Literal["chronological", "reverse_chronological"]


# class GraphClient:
#     POST_FIELDS = [
#         "id",
#         "message",
#         "story",
#         "created_time",
#         "updated_time",
#         "permalink_url",
#         "status_type",
#         "full_picture",
#         "shares",
#         "parent_id",
#         "comments.summary(true).limit(0)",
#         "reactions.summary(total_count).limit(0)",
#     ]

#     COMMENT_FIELDS = [
#         "id",
#         "message",
#         "created_time",
#         "from",
#         "parent{id}",
#         "like_count",
#         "comment_count",
#         "permalink_url",
#         "is_hidden",
#     ]

#     # Fields the models need; always added even if the caller passes custom `fields`
#     REQUIRED_POST_FIELDS = ["id", "created_time"]
#     REQUIRED_COMMENT_FIELDS = ["id", "created_time"]
#     REQUIRED_PAGE_FIELDS = ["id", "name"]

#     PAGE_FIELDS = [
#         "id",
#         "name",
#         "about",
#         "category",
#         "fan_count",
#         "followers_count",
#         "link",
#     ]

#     def __init__(
#         self,
#         token: str,
#         page_id: str,
#         base_url: str = "https://graph.facebook.com/v27.0",
#         pagination_size: int = 100,
#     ):
#         self.token = token
#         self.page_id = page_id
#         self.base_url = base_url.rstrip("/") if isinstance(base_url, str) else base_url
#         self.timeout = (5, 30)
#         self.pagination_size = self._validate_pagination_size(pagination_size)
#         self.session = requests.Session()
#         try:
#             self.validate_inputs()
#         except Exception:
#             self.session.close()
#             raise

#     # ---------- Lifecycle ----------

#     def close(self) -> None:
#         """Close the HTTP session. Safe to call more than once."""
#         self.session.close()

#     def __enter__(self) -> Self:
#         return self

#     def __exit__(self, exc_type, exc_value, traceback) -> None:
#         self.close()

#     # ---------- HTTP ----------

#     def _request_url(self, method: str, url: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
#         """Send a request to a full URL (also used for paging.next URLs)."""
#         try:
#             response = self.session.request(method, url=url, params=params, timeout=self.timeout)
#         except requests.RequestException as exc:
#             raise NetworkError(f"Request failed: {type(exc).__name__}") from None
#         return self._raise_for_graph_error(response)

#     def _send_request(self, method: str, endpoint: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
#         """Send a request to an endpoint like 'me' or '{page_id}/posts', adding the token."""
#         params = dict(params or {})
#         params["access_token"] = self.token
#         return self._request_url(method, f"{self.base_url}/{endpoint}", params)

#     @staticmethod
#     def _raise_for_graph_error(response: requests.Response) -> dict[str, Any]:
#         status = response.status_code

#         try:
#             data = response.json()
#         except ValueError:
#             raise InvalidResponse(f"Non-JSON response (HTTP {status})", status) from None

#         if not isinstance(data, dict):
#             raise InvalidResponse(f"Unexpected response format (HTTP {status})", status)

#         if "error" not in data:
#             if not 200 <= status < 300:
#                 raise InvalidResponse(f"HTTP {status} without a Graph API error body", status)
#             return data

#         try:
#             error = GraphErrorResponse.model_validate(data).error
#         except ValidationError:
#             raise InvalidResponse(f"Malformed Graph API error body (HTTP {status})", status) from None

#         if error.code == 190:
#             if error.error_subcode == 463:
#                 exc_class = ExpiredAccessToken
#             else:
#                 exc_class = InvalidAccessToken
#         elif error.code == 10 or 200 <= error.code <= 299:
#             exc_class = PermissionDeniedError
#         elif error.code in (4, 17, 32, 613):
#             exc_class = RateLimitError
#         elif error.code == 100:
#             exc_class = InvalidRequestError
#         else:
#             exc_class = FacebookAPIError

#         raise exc_class(error, status)

#     def _paginate(
#         self,
#         endpoint: str,
#         params: dict[str, Any],
#         max_results: int | None = None,
#     ) -> Iterator[dict[str, Any]]:
#         """
#         Yield items of a collection endpoint, following paging.next.

#         max_results: stop after this many items in total (None = all of them).
#         """
#         if max_results is not None:
#             # Don't ask Facebook for a bigger page than we will use
#             params = {**params, "limit": min(params.get("limit", max_results), max_results)}

#         yielded = 0
#         data = self._send_request("GET", endpoint, params)

#         while True:
#             items = data.get("data", [])
#             if not isinstance(items, list):
#                 raise InvalidResponse("Invalid paginated response: 'data' must be a list.")

#             for item in items:
#                 if max_results is not None and yielded >= max_results:
#                     return                      # limit reached: no more pages are requested
#                 yield item
#                 yielded += 1

#             if max_results is not None and yielded >= max_results:
#                 return

#             paging = data.get("paging") or {}
#             if not isinstance(paging, dict):
#                 raise InvalidResponse("Invalid paginated response: 'paging' must be an object.")

#             next_url = paging.get("next")
#             if not next_url:
#                 break

#             data = self._request_url("GET", self._validate_pagination_url(next_url))

#     # ---------- Validation ----------

#     def validate_inputs(self) -> None:
#         if not isinstance(self.token, str) or not self.token.strip():
#             raise ConfigurationError("Token is required.")
#         if not isinstance(self.base_url, str) or not self.base_url.strip():
#             raise ConfigurationError("Base URL is required.")
#         self.page_id = self._validate_object_id(self.page_id, "page_id")

#         me = self._send_request("GET", "me", {"fields": "id,name"})

#         if me.get("id") != self.page_id:
#             raise InvalidPageIDError(
#                 f"Token belongs to {me.get('name')}'s page ({me.get('id')}), "
#                 f"not page_id {self.page_id}. Use the Page access token."
#             )

#     @staticmethod
#     def _validate_object_id(object_id: str, name: str) -> str:
#         """Check an ID before putting it into a URL path."""
#         if not isinstance(object_id, str):
#             raise ConfigurationError(f"{name} must be a string, got {type(object_id).__name__}.")

#         object_id = object_id.strip()

#         if (
#             not object_id
#             or object_id in {".", ".."}
#             or any(char in object_id for char in "/?#%&")
#             or any(char.isspace() for char in object_id)
#         ):
#             raise ConfigurationError(f"Invalid {name}: {object_id!r}")

#         return object_id

#     @staticmethod
#     def _validate_pagination_size(pagination_size: int) -> int:
#         if isinstance(pagination_size, bool) or not isinstance(pagination_size, int):
#             raise ConfigurationError("pagination_size must be an integer.")
#         if not 1 <= pagination_size <= 100:
#             raise ConfigurationError("pagination_size must be between 1 and 100.")
#         return pagination_size

#     def _validate_pagination_url(self, url: str) -> str:
#         if not isinstance(url, str) or not url.startswith(f"{self.base_url}/"):
#             raise InvalidResponse("Unexpected pagination URL.")
#         return url

#     @staticmethod
#     def _build_fields(fields: list[str], required: list[str]) -> str:
#         """Join fields into one comma-separated string, adding any required ones that are missing."""
#         cleaned = [f.strip() for f in fields if isinstance(f, str) and f.strip()]
#         if not cleaned:
#             raise ConfigurationError("fields must be a non-empty list of strings.")

#         # Compare base names so "from{id,name}" counts as "from"
#         base_names = {f.split("{", 1)[0].split(".", 1)[0] for f in cleaned}
#         missing = [f for f in required if f not in base_names]
#         return ",".join(missing + cleaned)

#     def _fields_param(self, fields: list[str] | None, default: list[str], required: list[str]) -> str:
#         return self._build_fields(fields if fields is not None else default, required)

#     def _collection_params(
#         self,
#         fields: list[str] | None,
#         default: list[str],
#         required: list[str],
#         pagination_size: int | None,
#     ) -> dict[str, Any]:
#         """Build the fields + limit params shared by every collection request."""
#         limit = self.pagination_size if pagination_size is None else self._validate_pagination_size(pagination_size)
#         return {"fields": self._fields_param(fields, default, required), "limit": limit}

#     @staticmethod
#     def _to_model(model: type[ModelT], payload: dict[str, Any]) -> ModelT:
#         """Validate a Graph API object, turning validation failures into InvalidResponse."""
#         try:
#             return model.model_validate(payload)
#         except ValidationError as exc:
#             problems = "; ".join(
#                 f"{'.'.join(str(p) for p in err['loc']) or '<root>'}: {err['msg']}" for err in exc.errors()
#             )
#             raise InvalidResponse(f"Facebook returned an invalid {model.__name__}: {problems}") from None

#     @staticmethod
#     def _to_utc_datetime(value: date | datetime, name: str) -> datetime:
#         """
#         Turn a date or datetime into a timezone-aware UTC datetime.

#         date            -> midnight (00:00) UTC of that day
#         naive datetime  -> assumed to be UTC
#         aware datetime  -> converted to UTC
#         """
#         if isinstance(value, datetime):              # check datetime first: datetime is a subclass of date
#             dt = value if value.tzinfo else value.replace(tzinfo=timezone.utc)
#         elif isinstance(value, date):
#             dt = datetime.combine(value, time.min, tzinfo=timezone.utc)
#         else:
#             raise ConfigurationError(f"{name} must be a date or datetime, got {type(value).__name__}.")

#         dt = dt.astimezone(timezone.utc)
#         if dt > datetime.now(timezone.utc):
#             raise ConfigurationError(f"{name} cannot be in the future.")
#         return dt

#     @staticmethod
#     def _validate_max_results(max_results: int | None) -> int | None:
#         if max_results is None:
#             return None
#         if isinstance(max_results, bool) or not isinstance(max_results, int):
#             raise ConfigurationError("max_results must be an integer or None.")
#         if max_results < 1:
#             raise ConfigurationError("max_results must be at least 1.")
#         return max_results

#     @staticmethod
#     def _validate_order(order: str) -> str:
#         if order not in ("chronological", "reverse_chronological"):
#             raise ConfigurationError("order must be 'chronological' or 'reverse_chronological'.")
#         return order

#     # ---------- Page ----------

#     def get_page_info(self, fields: list[str] | None = None) -> FBPage:
#         """Fetch information about the configured Page."""
#         data = self._send_request(
#             "GET",
#             self.page_id,
#             {"fields": self._fields_param(fields, self.PAGE_FIELDS, self.REQUIRED_PAGE_FIELDS)},
#         )
#         return self._to_model(FBPage, data)

#     # ---------- Posts ----------

#     def get_posts(
#         self,
#         since: date | datetime | None = None,
#         max_results: int | None = None,
#         pagination_size: int | None = None,
#         fields: list[str] | None = None,
#     ) -> Iterator[FBPost]:
#         """
#         Yield posts on the Page, newest first.

#         since=date(2026, 12, 1) -> only posts created from that day until now
#         max_results=10          -> only the 10 newest posts (combined with `since`: at most 10 in that range)
#         """
#         since_dt = self._to_utc_datetime(since, "since") if since is not None else None
#         max_results = self._validate_max_results(max_results)

#         params = self._collection_params(fields, self.POST_FIELDS, self.REQUIRED_POST_FIELDS, pagination_size)
#         if since_dt is not None:
#             params["since"] = int(since_dt.timestamp())     # Graph API expects a Unix timestamp

#         for item in self._paginate(f"{self.page_id}/posts", params, max_results):
#             post = self._to_model(FBPost, item)

#             # Safety net: posts come newest first, so the first older post means we're done
#             if since_dt is not None and post.created_time < since_dt:
#                 return

#             yield post

#     def get_post_details(self, post_id: str, fields: list[str] | None = None) -> FBPost:
#         """Fetch a single post by its ID."""
#         post_id = self._validate_object_id(post_id, "post_id")
#         data = self._send_request(
#             "GET",
#             post_id,
#             {"fields": self._fields_param(fields, self.POST_FIELDS, self.REQUIRED_POST_FIELDS)},
#         )
#         return self._to_model(FBPost, data)

#     # ---------- Comments ----------

#     def get_comments(
#         self,
#         post_id: str,
#         max_results: int | None = None,
#         include_replies: bool = True,
#         order: CommentOrder = "chronological",
#         pagination_size: int | None = None,
#         fields: list[str] | None = None,
#     ) -> Iterator[FBComment]:
#         """
#         Yield the comments on a post.

#         include_replies=True  -> comments AND replies in one flat list (filter=stream);
#                                  replies have `parent` set to the comment they answer.
#         include_replies=False -> top-level comments only (filter=toplevel).
#         max_results=10        -> stop after 10 items (replies count as items too when included).
#         """
#         post_id = self._validate_object_id(post_id, "post_id")
#         max_results = self._validate_max_results(max_results)
#         params = self._collection_params(fields, self.COMMENT_FIELDS, self.REQUIRED_COMMENT_FIELDS, pagination_size)
#         params["filter"] = "stream" if include_replies else "toplevel"
#         params["order"] = self._validate_order(order)
#         for item in self._paginate(f"{post_id}/comments", params, max_results):
#             yield self._to_model(FBComment, item)

#     def get_replies(
#         self,
#         comment_id: str,
#         max_results: int | None = None,
#         order: CommentOrder = "chronological",
#         pagination_size: int | None = None,
#         fields: list[str] | None = None,
#     ) -> Iterator[FBComment]:
#         """Yield the replies to one comment. max_results=10 → only the first 10 replies."""
#         comment_id = self._validate_object_id(comment_id, "comment_id")
#         max_results = self._validate_max_results(max_results)
#         params = self._collection_params(fields, self.COMMENT_FIELDS, self.REQUIRED_COMMENT_FIELDS, pagination_size)
#         params["order"] = self._validate_order(order)
#         for item in self._paginate(f"{comment_id}/comments", params, max_results):
#             yield self._to_model(FBComment, item)

#     def get_comment_details(self, comment_id: str, fields: list[str] | None = None) -> FBComment:
#         """Fetch a single comment (or reply) by its ID."""
#         comment_id = self._validate_object_id(comment_id, "comment_id")
#         data = self._send_request(
#             "GET",
#             comment_id,
#             {"fields": self._fields_param(fields, self.COMMENT_FIELDS, self.REQUIRED_COMMENT_FIELDS)},
#         )
#         return self._to_model(FBComment, data)

#     def get_comment_threads(
#         self,
#         post_id: str,
#         max_threads: int | None = None,
#         order: CommentOrder = "chronological",
#         pagination_size: int | None = None,
#         fields: list[str] | None = None,
#     ) -> list[FBCommentThread]:
#         """
#         Return the comments on a post as a tree, replies nested at their real depth:

#             [ {comment, replies: [ {comment, replies: [...]}, ... ]}, ... ]

#         max_threads=None -> all threads: one paged request (filter=stream), tree built from `parent` links.
#         max_threads=10   -> only the first 10 top-level comments, each with its full reply tree
#                             (replies fetched per comment, only where comment_count > 0).
#         """
#         max_threads = self._validate_max_results(max_threads)

#         if max_threads is not None:
#             return [
#                 self._build_thread(top, order, pagination_size, fields)
#                 for top in self.get_comments(
#                     post_id,
#                     max_results=max_threads,
#                     include_replies=False,
#                     order=order,
#                     pagination_size=pagination_size,
#                     fields=fields,
#                 )
#             ]

#         all_comments = list(
#             self.get_comments(
#                 post_id,
#                 include_replies=True,
#                 order=order,
#                 pagination_size=pagination_size,
#                 fields=fields,
#             )
#         )
#         return self._build_tree(all_comments)

#     @staticmethod
#     def _build_tree(comments: list[FBComment]) -> list[FBCommentThread]:
#         """Turn a flat list of comments + replies into a nested tree using each comment's parent_id."""
#         by_id = {c.id: c for c in comments}

#         children: dict[str, list[FBComment]] = {}
#         roots: list[FBComment] = []
#         for c in comments:
#             if c.parent_id and c.parent_id in by_id and c.parent_id != c.id:
#                 children.setdefault(c.parent_id, []).append(c)
#             else:
#                 # Top-level comment, or a reply whose parent we can't see (hidden/deleted): its own thread
#                 roots.append(c)

#         def build(comment: FBComment, path: set[str]) -> FBCommentThread:
#             path = path | {comment.id}                       # guards against a parent cycle in bad data
#             kids = [k for k in children.get(comment.id, []) if k.id not in path]
#             return FBCommentThread(comment=comment, replies=[build(k, path) for k in kids])

#         return [build(root, set()) for root in roots]

#     def _build_thread(
#         self,
#         comment: FBComment,
#         order: CommentOrder,
#         pagination_size: int | None,
#         fields: list[str] | None,
#         _seen: frozenset[str] = frozenset(),
#     ) -> FBCommentThread:
#         """Fetch a comment's replies (and their replies, ...) with get_replies and nest them."""
#         seen = _seen | {comment.id}
#         replies: list[FBCommentThread] = []

#         if comment.comment_count > 0:
#             for reply in self.get_replies(comment.id, order=order, pagination_size=pagination_size, fields=fields):
#                 if reply.id not in seen:
#                     replies.append(self._build_thread(reply, order, pagination_size, fields, seen))

#         return FBCommentThread(comment=comment, replies=replies)
