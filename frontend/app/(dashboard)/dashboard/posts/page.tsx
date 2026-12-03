import React from "react"
import { PostCard } from "@/components/posts/post-card"
import { postService } from "@/app/features/posts"
import { Button } from "@/components/ui/button"
import { Field } from "@/components/ui/field"
import { Input } from "@/components/ui/input"

const Posts = async () => {

  const postsList = [
    {
      postID: "4444",
      imageUrl: "https://images.pexels.com/photos/41049092/pexels-photo-41049092.jpeg",
      message: "hello world",
      isPostHidden: true,
      reactions: { like: 1111, love: 842, care: 120, haha: 310, wow: 54, sad: 12, angry: 5 },
      totalCommentsCount: 500,
      postShareCount: 50,
      positiveComments: 50,
      neutralComments: 10,
      negativeComments: 100,
    },
    {
      postID: "4234",
      imageUrl: "https://images.pexels.com/photos/34469327/pexels-photo-34469327.jpeg",
      message: "hello world",
      isPostHidden: false,
      reactions: { like: 44, love: 88, care: 120, haha: 310, wow: 54, sad: 12, angry: 5 },
      totalCommentsCount: 5,
      postShareCount: 8,
      positiveComments: 6,
      neutralComments: 10,
      negativeComments: 100,
    },
    {
      postID: "532",
      imageUrl: "https://images.pexels.com/photos/39429827/pexels-photo-39429827.jpeg",
      message: "hello world",
      isPostHidden: true,
      reactions: { like: 555, love: 842, care: 120, haha: 310, wow: 54, sad: 111, angry: 5 },
      totalCommentsCount: 500,
      postShareCount: 50,
      positiveComments: 50,
      neutralComments: 10,
      negativeComments: 100,
    },
    {
      postID: "6632",
      imageUrl: "https://images.pexels.com/photos/41049092/pexels-photo-41049092.jpeg",
      message: "hello world",
      isPostHidden: true,
      reactions: { like: 1111, love: 842, care: 120, haha: 310, wow: 54, sad: 12, angry: 5 },
      totalCommentsCount: 500,
      postShareCount: 50,
      positiveComments: 50,
      neutralComments: 10,
      negativeComments: 100,
    },
    {
      postID: "6423",
      imageUrl: "https://images.pexels.com/photos/34469327/pexels-photo-34469327.jpeg",
      message: "hello world",
      isPostHidden: false,
      reactions: { like: 44, love: 88, care: 120, haha: 310, wow: 54, sad: 12, angry: 5 },
      totalCommentsCount: 5,
      postShareCount: 8,
      positiveComments: 6,
      neutralComments: 10,
      negativeComments: 100,
    },
    {
      postID: "1234",
      imageUrl: "https://images.pexels.com/photos/39429827/pexels-photo-39429827.jpeg",
      message: "hello world",
      isPostHidden: true,
      reactions: { like: 555, love: 842, care: 120, haha: 310, wow: 54, sad: 111, angry: 5 },
      totalCommentsCount: 500,
      postShareCount: 50,
      positiveComments: 50,
      neutralComments: 10,
      negativeComments: 100,
    },
  ]
  // const { posts } = await postService.getPosts({
  //   limit: 25,
  // })


  return (

    <section>
      <div className="p-5">
        <span className='font-bold text-2xl'>POSTS</span>
        <div className="pt-5 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <Field orientation="horizontal" className="max-w-lg">
            <Input type="search" placeholder="Search..." />
            <Button>Search</Button>
          </Field>
          <span className='text-muted-foreground text-sm'>Showing {6} of {'2.3k'}</span>
        </div>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">

        {/* {posts.map((post, index) => (
            < PostCard
              key={index}
              postID={post.id}
              message={post.message ?? ""}
              imageUrl={post.imageUrl ?? undefined}
              isPostHidden={post.isHidden}
              reactions={post.reactions}
              totalCommentsCount={post.commentsCount}
              postShareCount={post.sharesCount}
              positiveComments={post.sentiment?.positive ?? 0}
              neutralComments={post.sentiment?.neutral ?? 0}
              negativeComments={post.sentiment?.negative ?? 0}
            />
          ))} */}
        {postsList.map((post, index) => (
          < PostCard
            key={index}
            {...post}
          />
        ))}
      </div>
    </section>
  )
}

export default Posts
