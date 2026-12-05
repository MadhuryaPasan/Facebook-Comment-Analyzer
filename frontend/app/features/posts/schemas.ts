import { z } from "zod"
import type { PostCardProps } from "@/components/posts/post-card"

export const ReactionSummarySchema = z.object({
  like: z.number().int().nonnegative().default(0),
  love: z.number().int().nonnegative().default(0),
  care: z.number().int().nonnegative().default(0),
  haha: z.number().int().nonnegative().default(0),
  wow: z.number().int().nonnegative().default(0),
  sad: z.number().int().nonnegative().default(0),
  angry: z.number().int().nonnegative().default(0),
})

export const SentimentSummarySchema = z.object({
  positive: z.number().int().nonnegative().default(0),
  neutral: z.number().int().nonnegative().default(0),
  negative: z.number().int().nonnegative().default(0),
})

export const PostDtoSchema = z.object({
  post_id: z.string(),
  message: z.string().nullable().default(null),
  image_url: z.string().nullable().default(null),
  created_time: z.string(),
  is_hidden: z.boolean().default(false),
  comment_count: z.number().int().nonnegative(),
  share_count: z.number().int().nonnegative(),
  analyzed_count: z.number().int().nonnegative().default(0),
  reaction_summary: ReactionSummarySchema,
  sentiment_summary: SentimentSummarySchema,
})

export const PostListResponseSchema = z.object({
  items: z.array(PostDtoSchema),
})

export type PostDto = z.infer<typeof PostDtoSchema>
export type PostListResponse = z.infer<typeof PostListResponseSchema>

export interface PostFilterParams {
  from?: string // YYYY-MM-DD
  to?: string // YYYY-MM-DD
}

/** Map snake_case API DTO to frontend PostCard props. */
export function mapPostToCardProps(post: PostDto): PostCardProps {
  return {
    postID: post.post_id,
    message: post.message ?? "",
    imageUrl: post.image_url ?? undefined,
    isPostHidden: post.is_hidden,
    reactions: post.reaction_summary,
    totalCommentsCount: post.comment_count,
    postShareCount: post.share_count,
    positiveComments: post.sentiment_summary.positive,
    neutralComments: post.sentiment_summary.neutral,
    negativeComments: post.sentiment_summary.negative,
    created_time: post.created_time,
  }
}
