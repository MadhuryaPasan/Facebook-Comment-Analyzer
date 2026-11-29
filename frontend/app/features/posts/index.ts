import { MetaPostProvider } from "./providers/meta-post.provider"
import { PostService } from "./services/post.service"

const metaPostProvider = new MetaPostProvider()

export const postService = new PostService(metaPostProvider)