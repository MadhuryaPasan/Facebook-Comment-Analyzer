import React, { Suspense } from "react"
import { AlertCircle } from "lucide-react"
import { PostCard } from "@/components/posts/post-card"
import { PostCardSkeleton } from "@/components/posts/post-card-skeleton"
import { postService } from "@/app/features/posts/service"
import { mapPostToCardProps } from "@/app/features/posts/schemas"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { Button } from "@/components/ui/button"
import { Field } from "@/components/ui/field"
import { Input } from "@/components/ui/input"

interface PostPageProps {
  searchParams: Promise<{
    from?: string
    to?: string
  }>
}

function PostsGridSkeleton() {
  return (
    <div className="grid grid-cols-1 gap-5 px-5 pb-8 md:grid-cols-2 lg:grid-cols-4">
      {Array.from({ length: 5 }).map((_, index) => (
        <PostCardSkeleton key={index} />
      ))}
    </div>
  )
}

async function PostsGrid({ searchParams }: PostPageProps) {
  const { from, to } = await searchParams
  const result = await postService.getPosts({ from, to })

  if (!result.ok) {
    return (
      <div className="px-5">
        <Alert variant="destructive">
          <AlertCircle className="size-4" />
          <AlertTitle>Failed to load posts ({result.error.code})</AlertTitle>
          <AlertDescription>{result.error.message}</AlertDescription>
        </Alert>
      </div>
    )
  }

  const posts = result.data.items

  if (posts.length === 0) {
    return (
      <div className="px-5 py-12 text-center text-sm text-muted-foreground">
        No posts found.
      </div>
    )
  }

  return (
    <div className="grid grid-cols-1 gap-5 px-5 pb-8 md:grid-cols-2 lg:grid-cols-4">
      {posts.map((post) => (
        <PostCard key={post.post_id} {...mapPostToCardProps(post)} />
      ))}
    </div>
  )
}

export default function PostsPage({ searchParams }: PostPageProps) {
  return (
    <section>
      <div className="p-5">
        <span className="text-2xl font-bold">POSTS</span>
        <div className="flex flex-col gap-3 pt-5 sm:flex-row sm:items-center sm:justify-between">
          <Field orientation="horizontal" className="max-w-lg">
            <Input type="search" placeholder="Search..." />
            <Button>Search</Button>
          </Field>
        </div>
      </div>

      <Suspense fallback={<PostsGridSkeleton />}>
        <PostsGrid searchParams={searchParams} />
        {/* <PostsGridSkeleton /> */}
      </Suspense>
    </section>
  )
}
