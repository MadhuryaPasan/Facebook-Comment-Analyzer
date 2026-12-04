import { cache } from "react"
import { apiFetch, type Result } from "@/lib/api/client"

import {
  PostDtoSchema,
  PostListResponseSchema,
  type PostDto,
  type PostFilterParams,
  type PostListResponse,
} from "./schemas"

export const postService = {
  getPosts: cache(
    async (filters?: PostFilterParams): Promise<Result<PostListResponse>> => {
      return apiFetch("/posts", {
        schema: PostListResponseSchema,
        query: {
          from: filters?.from,
          to: filters?.to,
        },
        // next: { revalidate: 60, tags: ["posts"] }, // or cache: "no-store" for always-live data
      })
    }
  ),

  getPostById: cache(async (postId: string): Promise<Result<PostDto>> => {
    return apiFetch(`/posts/${encodeURIComponent(postId)}`, {
      schema: PostDtoSchema,
      next: { revalidate: 60, tags: ["posts", `post:${postId}`] },
    })
  }),
}
