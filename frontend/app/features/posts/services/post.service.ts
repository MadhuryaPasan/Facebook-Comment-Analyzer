import type {
  PostProvider,
  GetPostsOptions,
} from "../providers/post.provider"

export class PostService {
  constructor(
    private readonly provider: PostProvider
  ) {}

  async getPosts(options: GetPostsOptions = {}) {
    return this.provider.getPosts(options)
  }

  async getPost(postId: string) {
    return this.provider.getPost(postId)
  }
}