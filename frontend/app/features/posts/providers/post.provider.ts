import type { Post } from "../types/post.types"

export interface GetPostsOptions {
  limit?: number
  after?: string
}

export interface PaginatedPosts {
  posts: Post[]
  nextCursor: string | null
  hasNextPage: boolean
}

export interface PostProvider {
  getPosts(
    options?: GetPostsOptions
  ): Promise<PaginatedPosts>

  getPost(postId: string): Promise<Post | null>
}