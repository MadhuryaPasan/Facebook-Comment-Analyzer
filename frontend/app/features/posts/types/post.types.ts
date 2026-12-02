export interface Post {
  id: string
  message: string | null
  imageUrl: string | null
  createdTime: string | null
  isHidden: boolean

  reactions: {
    like: number
    love: number
    care: number
    haha: number
    wow: number
    sad: number
    angry: number
  }

  commentsCount: number
  sharesCount: number

  sentiment: {
    positive: number
    neutral: number
    negative: number
  } | null
}