"""Connected developer maps for the API reference."""
from html import escape

# Router, service, client and response types for each documented route.
SPECS = {
    "get-posts": ("posts", "get_posts()", "PostService", "get_all_posts()", "get_all_posts()", "FBPostPage", "PostPageResponseDTO", "posts", "The service returns the client page. FastAPI applies the route's response model."),
    "get-page": ("posts", "get_page()", "PostService", "get_page()", "get_page_info()", "FBPage", "PageResponseDTO", "page", "The service returns the Page model. The route declares PageResponseDTO."),
    "get-post": ("posts", "get_post()", "PostService", "get_post()", "get_post_details()", "FBPost", None, "post", "The route returns the post model without an explicit response_model."),
    "get-comments-page": ("comments", "get_post_comments_page()", "CommentService", "get_comments_page()", "get_comments_page()", "FBCommentPage", "CommentPageResponseDTO", "comments", "This route requests top-level comments. The client returns a page."),
    "comment-threads": ("comments", "get_comment_threads()", "CommentService", "get_comment_threads_with_option()", "get_comment_threads() / get_comments()", "list[FBComment]", "CommentListResponseDTO", "threads", "The service chooses the nested or list path. The router wraps the list and count in CommentListResponseDTO."),
    "get-replies-page": ("comments", "get_replies_page()", "CommentService", "get_replies_page()", "get_replies_page()", "FBCommentPage", "CommentPageResponseDTO", "replies", "The client returns a page of replies for the selected comment."),
    "get-comment": ("comments", "get_comment()", "CommentService", "get_comment()", "get_comment_details()", "FBComment", None, "comment", "The route returns the comment model without an explicit response_model."),
    "create-reply": ("comments", "create_reply()", "CommentService", "create_reply()", "create_reply()", "Meta result", "MutationResponseDTO", "replies", "The router builds MutationResponseDTO from the result. The request body uses ReplyRequestDTO."),
    "delete-comment": ("comments", "delete_comment()", "CommentService", "delete_comment()", "delete_comment()", "Meta result", "MutationResponseDTO", "comment", "The router builds MutationResponseDTO from the success result."),
    "comment-report": ("report", "get_post_comment_report()", "ReportService", "create_post_comment_report()", "get_comments() via CommentService", "CommentReportDTO", "CommentReportResponseDTO", "report", "ReportService loads flat comments and replies, then calls CommentReport.create_report()."),
}


def component(x, y, title, path, lines=(), role="conditional"):
    height = 78 + 22 * len(lines)
    parts = [f'<g class="map-node {role}"><rect x="{x}" y="{y}" width="304" height="{height}" rx="6"/>',
             f'<text class="map-name" x="{x+14}" y="{y+25}">{escape(title)}</text>',
             f'<text class="map-file" x="{x+14}" y="{y+47}">{escape(path)}</text>',
             f'<path class="map-divider" d="M{x} {y+60} H{x+304}"/>']
    for i, line in enumerate(lines):
        parts.append(f'<text class="map-member" x="{x+14}" y="{y+81+i*22}">{escape(line)}</text>')
    return ''.join(parts) + '</g>'


def link(path, label="", x=0, y=0, kind="call", anchor="middle"):
    return (f'<g class="map-edge {kind}"><path d="{path}" marker-end="url(#MAP-arrow)"/>'
            + (f'<text x="{x}" y="{y}" text-anchor="{anchor}">{escape(label)}</text>' if label else '') + '</g>')


def frame(slug, height, edges, nodes, description):
    arrow = f"map-{slug}-arrow"
    content = ''.join(edges + nodes).replace("url(#MAP-arrow)", f"url(#{arrow})")
    return f'''<div class="endpoint-map" tabindex="0" aria-label="Scrollable component map">
<svg viewBox="0 0 1760 {height}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="map-{slug}-title map-{slug}-desc">
<title id="map-{slug}-title">Connected component map</title><desc id="map-{slug}-desc">{escape(description)}</desc>
<defs><marker id="{arrow}" markerWidth="9" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0 0 L9 4 L0 8 Z" fill="#65758b"/></marker></defs>
{content}</svg></div>'''


def health(slug):
    ready = slug == "get-ready"
    name = "ready()" if ready else "health()"
    nodes = [
        component(24, 24, "FastAPI app", "app/main.py", ("create_app()",), "keep"),
        component(444, 24, name, "app/main.py", ("GET /ready" if ready else "GET /health",), "change"),
        component(864, 24, "Response", "FastAPI serialization", ('status: ready' if ready else 'status: ok',), "keep"),
    ]
    edges = [link("M328 90 H444", "dispatch", 386, 78), link("M748 90 H864", "return", 806, 78)]
    if ready:
        nodes.append(component(444, 290, "Application state", "app/main.py", ("app.state.graph_client", "Checks client readiness"), "keep"))
        edges.append(link("M596 124 V290", "checks state", 610, 216, "data", "start"))
    return frame(slug, 460 if ready else 180, edges, nodes, "The route runs in the FastAPI app." + (" It checks the client stored in application state." if ready else " It returns a status without calling Meta."))



MODEL_FILE = "libs/meta_graph_client/models.py"


def field_branch(parent_x, parent_bottom, children, y, label_prefix="", model_file=MODEL_FILE):
    """Draw a field bus and one arrow per child model."""
    if not children:
        return [], []
    centers = [x + 152 for x, _, _, _ in children]
    bus_y = y - 40
    edges = [
        f'<g class="map-edge data"><path d="M{parent_x} {parent_bottom} V{bus_y}"/>'
        f'<path d="M{min(centers + [parent_x])} {bus_y} H{max(centers + [parent_x])}"/></g>'
    ]
    nodes = []
    for x, name, fields, label in children:
        edges.append(link(f"M{x+152} {bus_y} V{y}", label_prefix + label, x+162, y-12, "data", "start"))
        nodes.append(component(x, y, name, model_file, fields))
    return edges, nodes


def model_details(model):
    """Expand the actual types used by post and comment responses."""
    edges, nodes = [], []
    bottom = 850
    if model in ("FBPostPage", "FBCommentPage", "list[FBComment]"):
        item = "FBPost" if model == "FBPostPage" else "FBComment"
        item_y = 930
        fields = ("id, created_time, message", "permalink_url, full_picture") if item == "FBPost" else ("id, created_time, message", "replies: list[FBComment]")
        nodes.append(component(864, item_y, item, MODEL_FILE, fields))
        start = 782 if model != "list[FBComment]" else 782
        edges.append(link(f"M1016 {start} V{item_y}", "contains " + item, 1030, 862, "data", "start"))
        bottom = item_y + 122
    elif model in ("FBPost", "FBComment"):
        item, item_y, bottom = model, 660, 782
    else:
        return edges, nodes, bottom

    if item == "FBPost":
        children = [
            (24, "FBProfile", ("id, name",), "admin_creator"),
            (360, "FBPostReactionCount", ("like, love, care", "haha, wow, sad, angry"), "reactions"),
            (696, "FBAttachmentsEdge", ("data: list[FBAttachment]",), "attachments"),
            (1032, "FBShares", ("count",), "shares"),
            (1368, "FBCommentsEdge", ("summary: FBCommentsSummary",), "comments"),
        ]
    else:
        children = [
            (24, "FBProfile", ("id, name",), "author"),
            (360, "FBRef", ("id",), "parent"),
            (696, "FBCommentReactionCount", ("like, love, care", "haha, wow, sad, angry"), "reactions"),
            (1032, "FBCommentAttachment", ("media, target, title", "type, url"), "attachment"),
        ]
    if item == "FBComment":
        edges.append(link(f"M1168 {item_y+75} H1230 V{item_y+108} H1168", "replies", 1200, item_y+63, "data"))
    child_y = item_y + 270
    e, n = field_branch(1016, bottom, children, child_y)
    edges += e
    nodes += n
    if item == "FBPost":
        # Attachment and comment-summary types are separate fields of the post.
        nodes.append(component(696, child_y+230, "FBAttachment", MODEL_FILE, ("url, media_type", "media: FBAttachmentMedia")))
        nodes.append(component(1368, child_y+230, "FBCommentsSummary", MODEL_FILE, ("total_count, order", "can_comment")))
        edges.append(link(f"M848 {child_y+100} V{child_y+230}", "data[]", 862, child_y+170, "data", "start"))
        edges.append(link(f"M1520 {child_y+100} V{child_y+230}", "summary", 1534, child_y+170, "data", "start"))
        media_x, media_y = 696, child_y+460
        edges.append(link(f"M848 {child_y+230+122} V{media_y}", "media", 862, media_y-45, "data", "start"))
    else:
        # The attachment has both a media object and a target object.
        attach_y = child_y
        media_x, media_y = 1032, child_y+230
        nodes.append(component(1368, media_y, "FBCommentAttachmentTarget", MODEL_FILE, ("id, url",)))
        edges.append(link(f"M1184 {attach_y+122} V{media_y-40} H1520 V{media_y}", "target", 1360, media_y-52, "data"))
        edges.append(link(f"M1184 {attach_y+122} V{media_y}", "media", 1198, media_y-50, "data", "start"))
    nodes.append(component(media_x, media_y, "FBAttachmentMedia", MODEL_FILE, ("image: FBMediaImage", "source")))
    nodes.append(component(media_x, media_y+230, "FBMediaImage", MODEL_FILE, ("src, height, width",)))
    edges.append(link(f"M{media_x+152} {media_y+122} V{media_y+230}", "image", media_x+166, media_y+176, "data", "start"))
    return edges, nodes, media_y+360

def render(slug):
    if slug in ("get-health", "get-ready"):
        return health(slug), "The route runs in app/main.py. The readiness route checks application state."
    feature, route, service, method, client, model, dto, edge, note = SPECS[slug]
    if slug == "comment-report":
        return report_map(slug), note
    client_members = (
        (client, "_collection_params()", "_request_collection_page() / _paginate()", "_send_request() / _request_url()", "_to_model()")
        if slug in ("get-posts", "get-comments-page", "comment-threads", "get-replies-page")
        else (client, "_send_request() / _request_url()", "_to_model()")
        if slug not in ("create-reply", "delete-comment")
        else (client, "_send_request()", "Returns mutation result")
    )
    nodes = [
        component(24, 24, "Config", "app/core/config.py", ("API_V1_PREFIX",), "keep"),
        component(444, 24, "FastAPI app", "app/main.py", ("create_app()", "lifespan creates GraphClient"), "keep"),
        component(864, 24, "API v1 router", "app/api/v1/router.py", ("api_v1_router",), "keep"),
        component(1284, 24, f"{feature.title()} router", f"app/modules/{feature}/router.py", (route, "GraphClientDependency"), "change"),
        component(24, 300, "Client dependency", "app/core/dependencies.py", ("get_graph_client()",), "keep"),
        component(1284, 300, service, f"app/modules/{feature}/service.py", (method,)),
        component(864, 300, "GraphClient", "libs/meta_graph_client/client.py", client_members),
        component(444, 300, "Meta Graph API", "External service", ({"posts":"GET /{page_id}/posts", "page":"GET /{page_id}", "post":"GET /{post_id}", "comments":"GET /{post_id}/comments", "threads":"GET /{post_id}/comments", "replies":("POST /{comment_id}/comments" if slug == "create-reply" else "GET /{comment_id}/comments"), "comment":("DELETE /{comment_id}" if slug == "delete-comment" else "GET /{comment_id}")}[edge],), "keep"),
    ]
    edges = [
        link("M328 90 H444", "settings", 386, 78),
        link("M748 90 H864", "register", 806, 78),
        link("M1168 90 H1284", "include", 1226, 78),
        link("M1436 146 V300", "calls service", 1420, 226, "call", "end"),
        link("M1284 366 H1168", "calls", 1226, 354),
        link("M864 366 H748", "request", 806, 354, "external"),
        link("M500 24 V12 Q500 8 496 8 H16 Q12 8 12 12 V346 Q12 350 16 350 H24", "shared client", 24, 232, "data", "start"),
        link("M328 366 H376 Q384 366 384 358 V178 Q384 170 392 170 H1232 Q1240 170 1240 162 V120 Q1240 112 1248 112 H1284", "injects client", 812, 158, "data"),
    ]
    if slug not in ("create-reply", "delete-comment"):
        model_lines = {
            "FBPostPage": ("data: list[FBPost]", "count and cursor"),
            "FBCommentPage": ("data: list[FBComment]", "count and cursor"),
            "list[FBComment]": ("FBComment items", "Count added by router"),
            "FBPage": ("id, name, about", "category, fan_count, link"),
            "FBPost": ("id, created_time, message", "reactions, shares, attachments"),
            "FBComment": ("id, created_time, message", "replies: list[FBComment]"),
        }.get(model, ("Client result",))
        model_path = "Service result" if model == "list[FBComment]" else MODEL_FILE
        nodes.append(component(864, 660, model, model_path, model_lines))
        client_bottom = 300 + 78 + 22 * len(client_members)
        edges.append(link(f"M1016 {client_bottom} V660", "validates / builds", 1030, 566, "data", "start"))
        edges.append(link("M1436 400 V574 Q1436 582 1428 582 H1150 Q1142 582 1142 590 V660", "returns result", 1280, 570, "data"))
    else:
        nodes.append(component(864, 660, "Meta result", "GraphClient return value", ("dict[str, Any]",)))
        edges.append(link("M1436 400 V574 Q1436 582 1428 582 H1150 Q1142 582 1142 590 V660", "returns result", 1280, 570, "data"))
    if dto:
        nodes.append(component(1284, 660, dto, "app/shared/schemas.py" if slug in ("create-reply", "delete-comment") else f"app/modules/{feature}/models/schemas.py", ("Route response model",)))
        edges.append(link("M1588 112 H1608 Q1616 112 1616 120 V728 Q1616 736 1608 736 H1588", "", kind="data"))
        # Keep the label within the canvas.
        edges.append('<g class="map-label"><text x="1604" y="520" text-anchor="end">response_model</text></g>')
        relation = "extends" if slug in ("get-posts", "get-page", "get-comments-page", "get-replies-page") else "wraps result"
        edges.append(link("M1284 736 H1168", relation, 1226, 724, "data"))
    if slug == "create-reply":
        nodes.append(component(1284, 460, "ReplyRequestDTO", "app/shared/schemas.py", ("message: str",)))
        edges.append(link("M1588 510 H1600 V135 H1588", "request body", 1612, 500, "data", "start"))
    detail_edges, detail_nodes, height = model_details(model)
    edges += detail_edges
    nodes += detail_nodes
    if slug == "comment-threads":
        nodes.append(component(1284, 930, "ItemListDTO[FBComment]", "app/shared/schemas.py", ("data: list[FBComment]", "count")))
        edges.append(link("M1436 760 V930", "base class", 1450, 850, "data", "start"))
    return frame(slug, max(height, 1100 if slug == "comment-threads" else 850), edges, nodes, note), note


def report_map(slug):
    nodes = [
        component(24, 24, "Config", "app/core/config.py", ("API_V1_PREFIX",), "keep"),
        component(444, 24, "FastAPI app", "app/main.py", ("create_app()", "lifespan creates GraphClient"), "keep"),
        component(864, 24, "API v1 router", "app/api/v1/router.py", ("api_v1_router",), "keep"),
        component(1284, 24, "Report router", "app/modules/report/router.py", ("get_post_comment_report()", "GraphClientDependency"), "change"),
        component(1284, 300, "ReportService", "app/modules/report/service.py", ("create_post_comment_report()",)),
        component(864, 300, "CommentService", "app/modules/comments/service.py", ("get_comment_threads_with_option()",)),
        component(444, 300, "GraphClient", "libs/meta_graph_client/client.py", ("get_comments()", "_paginate()")),
        component(24, 300, "Meta Graph API", "External service", ("Comment and reply data",), "keep"),
        component(24, 660, "Client dependency", "app/core/dependencies.py", ("get_graph_client()",), "keep"),
        component(1284, 660, "CommentReport", "libs/comment_analyzer/report.py", ("create_report()", "TypeSafeClient.system_one()")),
        component(864, 660, "Ollama", "Local model server", ("Decision model",), "keep"),
        component(444, 660, "FBComment", MODEL_FILE, ("id, message, author", "reactions, attachment, replies")),
        component(444, 900, "CommentReportDTO", "libs/comment_analyzer/models.py", ("total_customer_threads", "issues, sentiment, urgency", "spam, no_message")),
        component(1284, 900, "CommentReportResponseDTO", "app/modules/report/models/schemas.py", ("data: CommentReportDTO",)),
    ]
    edges = [
        link("M328 90 H444", "settings", 386, 78), link("M748 90 H864", "register", 806, 78),
        link("M1168 90 H1284", "include", 1226, 78), link("M1436 146 V300", "calls", 1420, 226, "call", "end"),
        link("M1284 366 H1168", "calls", 1226, 354), link("M864 366 H748", "calls", 806, 354),
        link("M444 366 H328", "request", 386, 354, "external"),
        link("M596 444 V660", "comment data", 610, 552, "data", "start"),
        link("M500 24 V12 Q500 8 496 8 H16 Q12 8 12 12 V706 Q12 710 16 710 H24", "shared client", 24, 238, "data", "start"),
        link("M328 710 H360 V258 H1248 Q1256 258 1256 250 V120 Q1256 112 1264 112 H1284", "injects client", 804, 246, "data"),
        link("M1436 400 V660", "classifies", 1420, 548, "data", "end"),
        link("M1284 740 H1168", "via SDK", 1226, 728, "external"),
        link("M1284 750 H1220 Q1212 750 1212 758 V850 Q1212 858 1204 858 H604 Q596 858 596 866 V900", "report counts", 900, 846, "data"),
        link("M1588 112 H1608 Q1616 112 1616 120 V968 Q1616 976 1608 976 H1588", "", kind="data"),
        link("M1284 976 H748", "wraps report", 1016, 964, "data"),
    ]
    # The outer response connector stays within the diagram.
    edges = [part.replace("1608", "1592").replace("1616", "1598") for part in edges]
    children = [
        (24, "IssueCountsDTO", ("Issue counts",), "issues"),
        (360, "SentimentCountsDTO", ("positive, neutral, negative",), "sentiment"),
        (696, "UrgencyCountsDTO", ("routine, urgent",), "urgency"),
        (1032, "SpamReportDTO", ("count, comment_ids",), "spam"),
        (1368, "NoMessageReportDTO", ("count, comment_ids",), "no_message"),
    ]
    detail_edges, detail_nodes = field_branch(596, 1044, children, 1240, model_file="libs/comment_analyzer/models.py")
    edges += detail_edges
    nodes += detail_nodes
    return frame(slug, 1390, edges, nodes, "The report service fetches comments through CommentService and GraphClient, then calls CommentReport and Ollama. The router wraps the report.")


def section(slug):
    diagram, note = render(slug)
    return f'''<h3>Connected developer map</h3>
<ul class="map-legend" aria-label="Diagram legend">
  <li><span class="legend-box change" aria-hidden="true"></span><span><strong>Green</strong> — Route or router</span></li>
  <li><span class="legend-box conditional" aria-hidden="true"></span><span><strong>Orange</strong> — Change when behavior or data changes</span></li>
  <li><span class="legend-box keep" aria-hidden="true"></span><span><strong>Gray</strong> — Shared component, usually unchanged</span></li>
  <li><span class="legend-arrow" aria-hidden="true">╌╌➜</span><span><strong>Dashed arrow</strong> — Data, dependency, or model use</span></li>
</ul>
<button type="button" class="map-expand" data-expand-map hidden>Expand map</button>
{diagram}<p class="diagram-note">{escape(note)} Paths are relative to <code>backendmini/</code>.</p>'''


CSS = """
.endpoint-map{overflow-x:auto;border:1px solid var(--rule);border-radius:6px;margin:1rem 0;background:var(--paper)}
.endpoint-map svg{display:block;width:100%;min-width:1500px;height:auto}
.map-legend{display:flex;flex-wrap:wrap;gap:.5rem 1.2rem;list-style:none;padding:0;margin:.8rem 0;font-size:.8rem}
.map-legend li{display:flex;align-items:center;gap:.45rem;margin:0}
.legend-box{display:inline-block;width:1.25rem;height:1rem;border:1.5px solid;border-radius:3px;flex:none}
.legend-box.change{background:#e2f1e7;border-color:#39734b}
.legend-box.conditional{background:#fff0d5;border-color:#996818}
.legend-box.keep{background:#e8ebef;border-color:#68748a}
.legend-arrow{font:600 1rem ui-monospace,monospace;color:var(--muted);white-space:nowrap}
.map-node rect{stroke-width:1.5}
.map-node.change rect{fill:#e2f1e7;stroke:#39734b}
.map-node.conditional rect{fill:#fff0d5;stroke:#996818}
.map-node.keep rect{fill:#e8ebef;stroke:#68748a}
.map-name{font:600 17px system-ui;fill:#20283a}
.map-file,.map-member{font:12px ui-monospace,Consolas,monospace;fill:#38445a}
.map-divider{stroke:#9da7b4;stroke-width:1}
.map-edge path{fill:none;stroke:#65758b;stroke-width:1.8}
.map-edge.data path{stroke-dasharray:5 4}
.map-edge.external path{stroke:#2459a6}
.map-edge text,.map-label text{font:600 13px system-ui;fill:var(--ink);paint-order:stroke;stroke:var(--paper);stroke-width:5;stroke-linejoin:round}
.map-expand{border:1px solid var(--rule-strong);border-radius:5px;background:var(--paper);padding:.35rem .7rem;font-size:.8rem}
.map-dialog{width:96vw;max-width:96vw;max-height:94vh;padding:1rem;border:1px solid var(--rule-strong);border-radius:8px;background:var(--paper);color:var(--ink)}
.map-dialog::backdrop{background:rgba(20,25,35,.55)}
.map-dialog .endpoint-map{max-height:78vh}
.map-dialog-header{display:flex;align-items:center;justify-content:space-between;gap:1rem}
@media print{.map-expand{display:none}.endpoint-map{overflow:visible}.endpoint-map svg{min-width:0}}
"""

JS = r"""
(() => {
  if (!('HTMLDialogElement' in window)) return;
  for (const button of document.querySelectorAll('[data-expand-map]')) {
    const map = button.nextElementSibling;
    if (!map?.classList.contains('endpoint-map')) continue;
    button.hidden = false;
    button.addEventListener('click', () => {
      const placeholder = document.createComment('map location');
      map.before(placeholder);
      const dialog = document.createElement('dialog');
      dialog.className = 'map-dialog';
      const header = document.createElement('div');
      header.className = 'map-dialog-header';
      const title = document.createElement('strong');
      title.textContent = 'Connected developer map';
      const close = document.createElement('button');
      close.type = 'button';
      close.className = 'map-expand';
      close.textContent = 'Close';
      close.addEventListener('click', () => dialog.close());
      header.append(title, close);
      dialog.append(header, map);
      document.body.append(dialog);
      dialog.addEventListener('close', () => {
        placeholder.replaceWith(map);
        dialog.remove();
        button.focus();
      }, {once: true});
      dialog.showModal();
    });
  }
})();
"""
