import type { Post } from "../types/post.types"
import type { MetaPostResponse } from "../schemas/meta-post.schema"

export function mapMetaPostToPost(
  metaPost: MetaPostResponse
): Post {
  const getCount = (
    value?: { summary?: { total_count?: number } }
  ): number => value?.summary?.total_count ?? 0

  const imageUrl =
    metaPost.full_picture ??
    metaPost.attachments?.data?.[0]?.media?.image?.src ??
    null

  return {
    id: metaPost.id,
    message: metaPost.message ?? null,
    imageUrl,
    createdTime: metaPost.created_time ?? null,
    isHidden: metaPost.is_hidden ?? false,

    reactions: {
      like: getCount(metaPost.like),
      love: getCount(metaPost.love),
      care: getCount(metaPost.care),
      haha: getCount(metaPost.haha),
      wow: getCount(metaPost.wow),
      sad: getCount(metaPost.sad),
      angry: getCount(metaPost.angry),
    },

    commentsCount:
      metaPost.comments?.summary?.total_count ?? 0,

    sharesCount:
      metaPost.shares?.count ?? 0,

    sentiment: null,
  }
}