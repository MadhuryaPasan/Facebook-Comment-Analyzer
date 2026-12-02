import "server-only"

import type {
  PostProvider,
  GetPostsOptions,
  PaginatedPosts,
} from "./post.provider"

import type {
  MetaPostResponse,
  MetaPostsResponse,
} from "../schemas/meta-post.schema"

import { mapMetaPostToPost } from "../mappers/meta-post.mapper"

const GRAPH_API_VERSION = process.env.META_GRAPH_API_VERSION
const PAGE_ID = process.env.META_PAGE_ID
const ACCESS_TOKEN = process.env.META_ACCESS_TOKEN

const POST_FIELDS = [
  "admin_creator",
  "created_time",
  "full_picture",
  "message",
  "message_tags",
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
].join(",")

export class MetaPostProvider implements PostProvider {
  private getBaseUrl() {
    if (!GRAPH_API_VERSION || !PAGE_ID || !ACCESS_TOKEN) {
      throw new Error("Meta API environment variables are missing")
    }

    return `https://graph.facebook.com/${GRAPH_API_VERSION}/${PAGE_ID}/posts`
  }

  async getPosts(
    options: GetPostsOptions = {}
  ): Promise<PaginatedPosts> {
    const url = new URL(this.getBaseUrl())

    url.searchParams.set("fields", POST_FIELDS)
    url.searchParams.set("limit", String(options.limit ?? 25))
    url.searchParams.set("access_token", ACCESS_TOKEN!)

    if (options.after) {
      url.searchParams.set("after", options.after)
    }

    const response = await fetch(url, {
      method: "GET",
      cache: "no-store",
    })

    if (!response.ok) {
      throw new Error(
        `Meta API request failed: ${response.status}`
      )
    }

    const result: MetaPostsResponse = await response.json()

    const posts = result.data.map(mapMetaPostToPost)

    return {
      posts,
      nextCursor: result.paging?.cursors?.after ?? null,
      hasNextPage: Boolean(result.paging?.next),
    }
  }

  async getPost(postId: string) {
    const result = await this.getPosts({ limit: 25 })

    return result.posts.find(post => post.id === postId) ?? null
  }
}