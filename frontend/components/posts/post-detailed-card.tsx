"use client"

import React from "react"
import Image from "next/image"
import {
  Calendar,
  Copy,
  ExternalLink,
  Eye,
  EyeOff,
  Hash,
  ImageOff,
  MessageCircle,
  Share2,
  User,
} from "lucide-react"
import { AspectRatio } from "../ui/aspect-ratio"
import { Badge } from "../ui/badge"
import { Button } from "../ui/button"
import { Card, CardContent, CardFooter, CardHeader } from "../ui/card"
import { Separator } from "../ui/separator"
import { Tooltip, TooltipContent, TooltipTrigger } from "../ui/tooltip"
import { toast } from "../ui/toast"

const REACTIONS = [
  { key: "like", label: "Like", icon: "👍", color: "bg-blue-500" },
  { key: "love", label: "Love", icon: "❤️", color: "bg-rose-500" },
  { key: "care", label: "Care", icon: "🤗", color: "bg-amber-400" },
  { key: "haha", label: "Haha", icon: "😂", color: "bg-yellow-500" },
  { key: "wow", label: "Wow", icon: "😮", color: "bg-orange-500" },
  { key: "sad", label: "Sad", icon: "😢", color: "bg-sky-500" },
  { key: "angry", label: "Angry", icon: "😡", color: "bg-red-600" },
] as const

type ReactionKey = (typeof REACTIONS)[number]["key"]

const compactFormatter = new Intl.NumberFormat("en", {
  notation: "compact",
  maximumFractionDigits: 1,
})

function formatDateTime(isoString?: string) {
  if (!isoString) return "Unknown date"
  const parsed = new Date(isoString)
  if (Number.isNaN(parsed.getTime())) return isoString
  return new Intl.DateTimeFormat("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
    hour: "numeric",
    minute: "2-digit",
  }).format(parsed)
}

function renderMessageWithTags(
  message: string,
  tags?: Array<{ id: string; name: string; offset: number; length: number }>
) {
  if (!tags || tags.length === 0) return message

  const sorted = [...tags].sort((a, b) => a.offset - b.offset)
  const parts: React.ReactNode[] = []
  let cursor = 0

  sorted.forEach((tag, idx) => {
    if (tag.offset < cursor || tag.offset >= message.length) return
    if (tag.offset > cursor) {
      parts.push(message.slice(cursor, tag.offset))
    }
    const tagText = message.slice(tag.offset, tag.offset + tag.length)
    parts.push(
      <span
        key={`${tag.id}-${idx}`}
        className="font-medium text-primary underline decoration-primary/40 underline-offset-2"
      >
        {tagText}
      </span>
    )
    cursor = tag.offset + tag.length
  })

  if (cursor < message.length) {
    parts.push(message.slice(cursor))
  }

  return parts
}

const PostDetailedCard = ({ id }: { id: string }) => {
  const [failedUrl, setFailedUrl] = React.useState<string | null>(null)

  const post = {
    "admin_creator": {
      "name": "Mp MP",
      "id": "29136981245965771",
    },
    "created_time": "2026-11-26T16:34:15+0000",
    "full_picture": "https://scontent.fcmb11-3.fna.fbcdn.net/v/t15.5256-10/901549132_1168335042257616_1530249477823319941_n.jpg?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=5fad0e&_nc_eui2=AeFDofJ_vKgyJXmBqIXI0c_5xp74_gFol73Gnvj-AWiXvZeL6NCDcXAHCBy0Dhno7oZMM4Gtv8qHNC9mYyyWh-Yr&_nc_ohc=LPlLcdUFd1kQ7kNvwFNM0cj&_nc_oc=AdoRjDiqbVRKwlm2qDZi_DKxJyzDFyiByI1sfPfnzDYgvHWUt0KJRwn7duBJ-MOnmYu1H6DSkQhMTDalbMUTTV1y&_nc_zt=23&_nc_ht=scontent.fcmb11-3.fna&edm=AKIiGfEEAAAA&_nc_gid=ZzQbElW7fs6M-WiXGYkUzQ&_nc_tpa=Q5bMBQJHKqVzX2WO54NHjHAaSYJY0X2mCsRKiECmTcp_5qJUG5TD6BITKy8fL6M9TaiNg5WUD3Px1pKWYw&oh=00_AQWe_AQB_YcPM6FpQf7yI4hgMs0XLrmS3-saQKmw7n7lSQ&oe=6B12062F",
    "message": "test video #testttttttt",
    "message_tags": [
      {
        "id": "338418606284322",
        "name": "#testttttttt",
        "offset": 11,
        "length": 12,
      },
    ],
    "shares": {
      "count": 1,
    },
    "is_hidden": false,
    "attachments": {
      "data": [
        {
          "url": "https://www.facebook.com/reel/1809691523572531/",
          "media": {
            "image": {
              "height": 405,
              "src": "https://scontent.fcmb11-3.fna.fbcdn.net/v/t15.5256-10/901549132_1168335042257616_1530249477823319941_n.jpg?stp=dst-jpg_s720x720_tt6&_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=5fad0e&_nc_eui2=AeFDofJ_vKgyJXmBqIXI0c_5xp74_gFol73Gnvj-AWiXvZeL6NCDcXAHCBy0Dhno7oZMM4Gtv8qHNC9mYyyWh-Yr&_nc_ohc=LPlLcdUFd1kQ7kNvwFNM0cj&_nc_oc=AdoRjDiqbVRKwlm2qDZi_DKxJyzDFyiByI1sfPfnzDYgvHWUt0KJRwn7duBJ-MOnmYu1H6DSkQhMTDalbMUTTV1y&_nc_zt=23&_nc_ht=scontent.fcmb11-3.fna&edm=AKIiGfEEAAAA&_nc_gid=ZzQbElW7fs6M-WiXGYkUzQ&_nc_tpa=Q5bMBQKgk5Z8Q7R7J8C_jpuy3R3OXNdbWGbOMjHnDFYWADsILEp1BjnZOK1RBUTlAXhT8bHHGnCjH4OQCg&oh=00_AQVBO2hyzcDGCWH1fbrQH8oywEUYpHz4vUO2z__tu4x9yA&oe=6B12062F",
              "width": 720,
            },
            "source": "https://scontent.fcmb11-3.fna.fbcdn.net/o1/v/t2/f2/m366/AQO-8sDdchM7hgJT-wZCoGLRAWdxC3-n9fP6RpEGp4gT25aYCSuBpaOTOtxR4g5PLx6QZ6J-z7-D71G3WlQ1bFMxBzpuZrYiq21K_PNygkKp-A.mp4?_nc_cat=104&_nc_oc=AdoTy09KScYwv_PtVvbVM_VGgJ7Wyej8YgwtKQCvwEjOE5-bFMzANKnxOSl3gQQWWPP3hJQ4EqOCwx3C4PHhV4mx&_nc_sid=5e9851&_nc_ht=scontent.fcmb11-3.fna.fbcdn.net&_nc_ohc=jmOqVHcVKxUQ7kNvwGl7vBa&efg=eyJ2ZW5jb2RlX3RhZyI6Inhwdl9wcm9ncmVzc2l2ZS5GQUNFQk9PSy4uQzMuMTI4MC5kYXNoX2gyNjQtYmFzaWMtZ2VuMl83MjBwIiwieHB2X2Fzc2V0X2lkIjoxMTQ2NzM2Njg4MTM1OTUyLCJhc3NldF9hZ2VfZGF5cyI6MiwidmlfdXNlY2FzZV9pZCI6MTAxMjIsImR1cmF0aW9uX3MiOjIsInVybGdlbl9zb3VyY2UiOiJ3d3cifQ%3D%3D&ccb=17-1&vs=26b4347b67a22438&_nc_vs=HBksFQIYRWZiX2VwaGVtZXJhbC9COTg0NTRBNzY3MDg0QUQzOURDQ0U5QUM3RTVCMjFBMF9tdF8xX3ZpZGVvX2Rhc2hpbml0Lm1wNBUAAsgBEgAVAhhAZmJfcGVybWFuZW50LzdCRTU1QjVGOTRFODQwMkFCMjYzNTQyNkY0OEQyMTBBX2F1ZGlvX2Rhc2hpbml0Lm1wNBUCAsgBEgAoABgAGwOIB3VzZV9vaWwBMRJwcm9ncmVzc2l2ZV9yWNpcGUBMRJjb3B5X3NhbXBsZV9ncm91cHMBMRUAACag_JOP7ryJBBUCKAJDMywXQAVT987ZFocYGWRhc2hfaDI2NC1iYXNpYy1nZW4yXzcyMHARAHUCZZSeAQA&_nc_gid=ZzQbElW7fs6M-WiXGYkUzQ&edm=AKIiGfEEAAAA&_nc_map=urlgen_bucketless&_nc_zt=28&_nc_eui2=AeGGxHVlpgZ9TkjqrA-mmJSm9Ly7G6uyP-X0vLsbq7I_5TV9l-wV8sX9N6bnGtXAm1LwA9gfr10qieUjZerXKUJW&_nc_tpa=Q5bMBQLGCquKsjodqz5MWLMWiF3boLseTr-kXHh1_-3Ab5Fl4XU2cVbBvf6iAi7EPKw8jl8uc5aoWehp5A&_nc_enc=U7ent4Ma9aeRIszLSEfQx5m2bmGHoqorYYW0ExmMomVMsrCZEkJnsw1rXFS79dzf_PgxkMXK129G4PzTfewEkNgzCPO3whjJn3qUmh_93H9jj-nEgh6rbiDvu_mlqstkHJ2VGM2UGml-XY3I&oh=00_AQWmYoTSAI_cEh1V7pqk36LwiNsaZ6_L8bRjLFhexFzs9A&oe=6B12288C&bitrate=208952&tag=dash_h264-basic-gen2_720p",
          },
          "media_type": "video",
        },
      ],
    },
    "comments": {
      "data": [],
      "summary": {
        "order": "ranked",
        "total_count": 1,
        "can_comment": true,
      },
    },
    "like": {
      "data": [],
      "summary": {
        "total_count": 1,
        "viewer_reaction": "LIKE",
      },
    },
    "love": {
      "data": [],
      "summary": {
        "total_count": 0,
        "viewer_reaction": "LIKE",
      },
    },
    "care": {
      "data": [],
      "summary": {
        "total_count": 0,
        "viewer_reaction": "LIKE",
      },
    },
    "haha": {
      "data": [],
      "summary": {
        "total_count": 1,
        "viewer_reaction": "LIKE",
      },
    },
    "wow": {
      "data": [],
      "summary": {
        "total_count": 1,
        "viewer_reaction": "LIKE",
      },
    },
    "sad": {
      "data": [],
      "summary": {
        "total_count": 0,
        "viewer_reaction": "LIKE",
      },
    },
    "angry": {
      "data": [],
      "summary": {
        "total_count": 0,
        "viewer_reaction": "LIKE",
      },
    },
    "id": "1403723142829428_122113863777533765",
  }

  let attachement = null

  const media = post.attachments.data[0]
  // const media_type = media.media_type;
  let media_type = "photo"
  if (media_type === "video") {
    attachement = (
      <iframe
        src={media?.media?.source}
        title="YouTube video player"
        allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
        allowFullScreen
        className="inset-0 h-full w-full border-0"
      />
    )
  } else if (media_type === "photo") {
    const imageUrl = "https://images.pexels.com/photos/34469327/pexels-photo-34469327.jpeg"
    const showImage = Boolean(imageUrl) && failedUrl !== imageUrl
    attachement = showImage ? (
      <div className="relative h-full w-full">
        {/* this is for the blur effect */}
        <Image
          src={imageUrl as string}
          fill
          alt=""
          sizes="(max-width: 640px) 100vw, 384px"
          aria-hidden="true"
          unoptimized
          className="pointer-events-none scale-110 object-cover opacity-50 blur-xl"
        />

        {/* this is to display the actual image. */}
        <Image
          src={imageUrl as string}
          alt="Post attachment"
          fill
          sizes="(max-width: 640px) 100vw, 384px"
          unoptimized
          onError={() => setFailedUrl(imageUrl ?? null)}
          className="object-contain"
        />
      </div>
    ) : (
      <div className="flex h-full w-full flex-col items-center justify-center gap-2 text-sm text-muted-foreground">
        <ImageOff className="size-5" aria-hidden="true" />
        No image available
      </div>
    )
  } else {
    attachement = (
      <div className="flex h-full w-full flex-col items-center justify-center gap-2 text-sm text-muted-foreground">
        <ImageOff className="size-5" aria-hidden="true" />
        No media available
      </div>
    )
  }

  const reactionItems = REACTIONS.map((item) => ({
    ...item,
    count: post[item.key]?.summary?.total_count ?? 0,
  }))
  const totalReactions = reactionItems.reduce((acc, item) => acc + item.count, 0)
  const activeReactions = reactionItems.filter((item) => item.count > 0)
  const commentsCount = post.comments?.summary?.total_count ?? 0
  const sharesCount = post.shares?.count ?? 0
  const activePostId = id || post.id

  const handleCopyId = async () => {
    try {
      await navigator.clipboard.writeText(activePostId)
      toast.add({
        type: "success",
        description: "Post ID copied to clipboard",
      })
    } catch {
      toast.add({
        type: "error",
        description: "Could not copy Post ID",
      })
    }
  }

  return (
    <Card className="flex h-full flex-col overflow-y-auto">
      <CardHeader className="flex flex-row items-center justify-between gap-3 space-y-0 pb-3">
        <div className="flex items-center gap-3">
          <div className="flex size-9 shrink-0 items-center justify-center rounded-full bg-muted text-muted-foreground">
            <User className="size-4" aria-hidden="true" />
          </div>
          <div className="flex flex-col">
            <span className="text-sm font-medium leading-none">
              {post.admin_creator?.name || "Unknown creator"}
            </span>
            <span className="mt-1 flex items-center gap-1.5 text-xs text-muted-foreground">
              <Calendar className="size-3" aria-hidden="true" />
              {formatDateTime(post.created_time)}
            </span>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <Badge variant={post.is_hidden ? "secondary" : "outline"} className="gap-1">
            {post.is_hidden ? (
              <>
                <EyeOff className="size-3 text-muted-foreground" aria-hidden="true" />
                Hidden
              </>
            ) : (
              <>
                <Eye className="size-3 text-primary" aria-hidden="true" />
                Public
              </>
            )}
          </Badge>

          {media?.url && (
            <Tooltip>
              <TooltipTrigger
                render={
                  <Button
                    type="button"
                    variant="outline"
                    size="icon"
                    className="size-8"
                    aria-label="Open original post"
                    onClick={() => window.open(media.url, "_blank", "noopener,noreferrer")}
                  >
                    <ExternalLink className="size-3.5" />
                  </Button>
                }
              />
              <TooltipContent>Open original post</TooltipContent>
            </Tooltip>
          )}
        </div>
      </CardHeader>

      <CardContent className="flex flex-1 flex-col gap-4">
        <AspectRatio ratio={16 / 9} className="overflow-hidden rounded-xl bg-muted">
          {attachement}
        </AspectRatio>

        <div className="flex flex-col gap-2">
          <p className="whitespace-pre-wrap text-sm leading-relaxed">
            {post.message
              ? renderMessageWithTags(post.message, post.message_tags)
              : "No message available!"}
          </p>

          {post.message_tags && post.message_tags.length > 0 && (
            <div className="flex flex-wrap gap-1.5">
              {post.message_tags.map((tag) => (
                <Badge key={tag.id} variant="secondary" className="gap-1 font-normal">
                  <Hash className="size-3 text-muted-foreground" aria-hidden="true" />
                  {tag.name.replace(/^#/, "")}
                </Badge>
              ))}
            </div>
          )}
        </div>

        <Separator />

        <div className="grid grid-cols-3 gap-2">
          <Card className="bg-muted/40 py-2.5 shadow-none">
            <CardContent className="px-3 py-0">
              <div className="text-xs text-muted-foreground">Reactions</div>
              <div className="mt-0.5 text-base font-semibold tabular-nums">
                {compactFormatter.format(totalReactions)}
              </div>
            </CardContent>
          </Card>

          <Card className="bg-muted/40 py-2.5 shadow-none">
            <CardContent className="px-3 py-0">
              <div className="flex items-center gap-1 text-xs text-muted-foreground">
                <MessageCircle className="size-3" aria-hidden="true" />
                Comments
              </div>
              <div className="mt-0.5 text-base font-semibold tabular-nums">
                {compactFormatter.format(commentsCount)}
              </div>
            </CardContent>
          </Card>

          <Card className="bg-muted/40 py-2.5 shadow-none">
            <CardContent className="px-3 py-0">
              <div className="flex items-center gap-1 text-xs text-muted-foreground">
                <Share2 className="size-3" aria-hidden="true" />
                Shares
              </div>
              <div className="mt-0.5 text-base font-semibold tabular-nums">
                {compactFormatter.format(sharesCount)}
              </div>
            </CardContent>
          </Card>
        </div>

        <div className="flex flex-col gap-2">
          <div className="flex items-center justify-between text-xs text-muted-foreground">
            <span>Reactions breakdown</span>
            <span className="tabular-nums">{totalReactions} total</span>
          </div>

          {totalReactions > 0 && (
            <div
              role="img"
              aria-label={activeReactions
                .map((r) => `${r.count} ${r.label}`)
                .join(", ")}
              className="flex h-2 w-full gap-0.5 overflow-hidden rounded-full bg-muted"
            >
              {activeReactions.map((r) => (
                <Tooltip key={r.key}>
                  <TooltipTrigger
                    render={
                      <div
                        style={{ flexGrow: r.count, flexBasis: 0 }}
                        className={`h-full min-w-1 transition-[flex-grow] duration-300 ${r.color}`}
                      />
                    }
                  />
                  <TooltipContent>
                    {r.label}: {r.count} ({Math.round((r.count / totalReactions) * 100)}%)
                  </TooltipContent>
                </Tooltip>
              ))}
            </div>
          )}

          <div className="flex flex-wrap gap-1.5">
            {reactionItems.map((r) => (
              <div
                key={r.key}
                className={`flex items-center gap-1.5 rounded-md border px-2 py-1 text-xs tabular-nums ${
                  r.count > 0
                    ? "bg-background text-foreground"
                    : "bg-muted/20 text-muted-foreground opacity-60"
                }`}
              >
                <span aria-hidden="true">{r.icon}</span>
                <span>{r.count}</span>
              </div>
            ))}
          </div>
        </div>
      </CardContent>

      <CardFooter className="flex flex-col gap-2 border-t pt-4 text-xs">
        <div className="flex w-full items-center justify-between gap-2">
          <span className="text-muted-foreground">Post ID</span>
          <Button
            type="button"
            variant="ghost"
            size="sm"
            onClick={handleCopyId}
            className="h-auto max-w-[210px] gap-1.5 px-1.5 py-0.5 font-mono text-xs"
            title={activePostId}
          >
            <span className="truncate">{activePostId}</span>
            <Copy className="size-3 shrink-0 text-muted-foreground" aria-hidden="true" />
          </Button>
        </div>

        <div className="flex w-full items-center justify-between gap-2">
          <span className="text-muted-foreground">Comments</span>
          <span className="text-muted-foreground">
            {post.comments?.summary?.can_comment ? "Can comment" : "Disabled"} (
            {post.comments?.summary?.order || "default"})
          </span>
        </div>

        <div className="flex w-full items-center justify-between gap-2">
          <span className="text-muted-foreground">Creator ID</span>
          <span className="font-mono text-muted-foreground">
            {post.admin_creator?.id || "N/A"}
          </span>
        </div>
      </CardFooter>
    </Card>
  )
}

export default PostDetailedCard



































// // version 1
// "use client"
// import React from 'react'
// import { AspectRatio } from '../ui/aspect-ratio'
// import Image from 'next/image'
// import { ImageOff } from 'lucide-react'
// import { Card, CardContent } from '../ui/card'

// const PostDetailedCard = (
//     { id }: { id: string }
// ) => {

//     const post = {
//         "admin_creator": {
//             "name": "Mp MP",
//             "id": "29136981245965771"
//         },
//         "created_time": "2026-11-26T16:34:15+0000",
//         "full_picture": "https://scontent.fcmb11-3.fna.fbcdn.net/v/t15.5256-10/901549132_1168335042257616_1530249477823319941_n.jpg?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=5fad0e&_nc_eui2=AeFDofJ_vKgyJXmBqIXI0c_5xp74_gFol73Gnvj-AWiXvZeL6NCDcXAHCBy0Dhno7oZMM4Gtv8qHNC9mYyyWh-Yr&_nc_ohc=LPlLcdUFd1kQ7kNvwFNM0cj&_nc_oc=AdoRjDiqbVRKwlm2qDZi_DKxJyzDFyiByI1sfPfnzDYgvHWUt0KJRwn7duBJ-MOnmYu1H6DSkQhMTDalbMUTTV1y&_nc_zt=23&_nc_ht=scontent.fcmb11-3.fna&edm=AKIiGfEEAAAA&_nc_gid=ZzQbElW7fs6M-WiXGYkUzQ&_nc_tpa=Q5bMBQJHKqVzX2WO54NHjHAaSYJY0X2mCsRKiECmTcp_5qJUG5TD6BITKy8fL6M9TaiNg5WUD3Px1pKWYw&oh=00_AQWe_AQB_YcPM6FpQf7yI4hgMs0XLrmS3-saQKmw7n7lSQ&oe=6B12062F",
//         "message": "test video #testttttttt",
//         "message_tags": [
//             {
//                 "id": "338418606284322",
//                 "name": "#testttttttt",
//                 "offset": 11,
//                 "length": 12
//             }
//         ],
//         "shares": {
//             "count": 1
//         },
//         "is_hidden": false,
//         "attachments": {
//             "data": [
//                 {
//                     "url": "https://www.facebook.com/reel/1809691523572531/",
//                     "media": {
//                         "image": {
//                             "height": 405,
//                             "src": "https://scontent.fcmb11-3.fna.fbcdn.net/v/t15.5256-10/901549132_1168335042257616_1530249477823319941_n.jpg?stp=dst-jpg_s720x720_tt6&_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=5fad0e&_nc_eui2=AeFDofJ_vKgyJXmBqIXI0c_5xp74_gFol73Gnvj-AWiXvZeL6NCDcXAHCBy0Dhno7oZMM4Gtv8qHNC9mYyyWh-Yr&_nc_ohc=LPlLcdUFd1kQ7kNvwFNM0cj&_nc_oc=AdoRjDiqbVRKwlm2qDZi_DKxJyzDFyiByI1sfPfnzDYgvHWUt0KJRwn7duBJ-MOnmYu1H6DSkQhMTDalbMUTTV1y&_nc_zt=23&_nc_ht=scontent.fcmb11-3.fna&edm=AKIiGfEEAAAA&_nc_gid=ZzQbElW7fs6M-WiXGYkUzQ&_nc_tpa=Q5bMBQKgk5Z8Q7R7J8C_jpuy3R3OXNdbWGbOMjHnDFYWADsILEp1BjnZOK1RBUTlAXhT8bHHGnCjH4OQCg&oh=00_AQVBO2hyzcDGCWH1fbrQH8oywEUYpHz4vUO2z__tu4x9yA&oe=6B12062F",
//                             "width": 720
//                         },
//                         "source": "https://scontent.fcmb11-3.fna.fbcdn.net/o1/v/t2/f2/m366/AQO-8sDdchM7hgJT-wZCoGLRAWdxC3-n9fP6RpEGp4gT25aYCSuBpaOTOtxR4g5PLx6QZ6J-z7-D71G3WlQ1bFMxBzpuZrYiq21K_PNygkKp-A.mp4?_nc_cat=104&_nc_oc=AdoTy09KScYwv_PtVvbVM_VGgJ7Wyej8YgwtKQCvwEjOE5-bFMzANKnxOSl3gQQWWPP3hJQ4EqOCwx3C4PHhV4mx&_nc_sid=5e9851&_nc_ht=scontent.fcmb11-3.fna.fbcdn.net&_nc_ohc=jmOqVHcVKxUQ7kNvwGl7vBa&efg=eyJ2ZW5jb2RlX3RhZyI6Inhwdl9wcm9ncmVzc2l2ZS5GQUNFQk9PSy4uQzMuMTI4MC5kYXNoX2gyNjQtYmFzaWMtZ2VuMl83MjBwIiwieHB2X2Fzc2V0X2lkIjoxMTQ2NzM2Njg4MTM1OTUyLCJhc3NldF9hZ2VfZGF5cyI6MiwidmlfdXNlY2FzZV9pZCI6MTAxMjIsImR1cmF0aW9uX3MiOjIsInVybGdlbl9zb3VyY2UiOiJ3d3cifQ%3D%3D&ccb=17-1&vs=26b4347b67a22438&_nc_vs=HBksFQIYRWZiX2VwaGVtZXJhbC9COTg0NTRBNzY3MDg0QUQzOURDQ0U5QUM3RTVCMjFBMF9tdF8xX3ZpZGVvX2Rhc2hpbml0Lm1wNBUAAsgBEgAVAhhAZmJfcGVybWFuZW50LzdCRTU1QjVGOTRFODQwMkFCMjYzNTQyNkY0OEQyMTBBX2F1ZGlvX2Rhc2hpbml0Lm1wNBUCAsgBEgAoABgAGwOIB3VzZV9vaWwBMRJwcm9ncmVzc2l2ZV9yZWNpcGUBMRJjb3B5X3NhbXBsZV9ncm91cHMBMRUAACag_JOP7ryJBBUCKAJDMywXQAVT987ZFocYGWRhc2hfaDI2NC1iYXNpYy1nZW4yXzcyMHARAHUCZZSeAQA&_nc_gid=ZzQbElW7fs6M-WiXGYkUzQ&edm=AKIiGfEEAAAA&_nc_map=urlgen_bucketless&_nc_zt=28&_nc_eui2=AeGGxHVlpgZ9TkjqrA-mmJSm9Ly7G6uyP-X0vLsbq7I_5TV9l-wV8sX9N6bnGtXAm1LwA9gfr10qieUjZerXKUJW&_nc_tpa=Q5bMBQLGCquKsjodqz5MWLMWiF3boLseTr-kXHh1_-3Ab5Fl4XU2cVbBvf6iAi7EPKw8jl8uc5aoWehp5A&_nc_enc=U7ent4Ma9aeRIszLSEfQx5m2bmGHoqorYYW0ExmMomVMsrCZEkJnsw1rXFS79dzf_PgxkMXK129G4PzTfewEkNgzCPO3whjJn3qUmh_93H9jj-nEgh6rbiDvu_mlqstkHJ2VGM2UGml-XY3I&oh=00_AQWmYoTSAI_cEh1V7pqk36LwiNsaZ6_L8bRjLFhexFzs9A&oe=6B12288C&bitrate=208952&tag=dash_h264-basic-gen2_720p"
//                     },
//                     "media_type": "video"
//                 }
//             ]
//         },
//         "comments": {
//             "data": [],
//             "summary": {
//                 "order": "ranked",
//                 "total_count": 1,
//                 "can_comment": true
//             }
//         },
//         "like": {
//             "data": [],
//             "summary": {
//                 "total_count": 1,
//                 "viewer_reaction": "LIKE"
//             }
//         },
//         "love": {
//             "data": [],
//             "summary": {
//                 "total_count": 0,
//                 "viewer_reaction": "LIKE"
//             }
//         },
//         "care": {
//             "data": [],
//             "summary": {
//                 "total_count": 0,
//                 "viewer_reaction": "LIKE"
//             }
//         },
//         "haha": {
//             "data": [],
//             "summary": {
//                 "total_count": 1,
//                 "viewer_reaction": "LIKE"
//             }
//         },
//         "wow": {
//             "data": [],
//             "summary": {
//                 "total_count": 1,
//                 "viewer_reaction": "LIKE"
//             }
//         },
//         "sad": {
//             "data": [],
//             "summary": {
//                 "total_count": 0,
//                 "viewer_reaction": "LIKE"
//             }
//         },
//         "angry": {
//             "data": [],
//             "summary": {
//                 "total_count": 0,
//                 "viewer_reaction": "LIKE"
//             }
//         },
//         "id": "1403723142829428_122113863777533765",
//     }


//     // const post = {
//     //     "admin_creator": {
//     //         "name": "Mp MP",
//     //         "id": "29136981245965771"
//     //     },
//     //     "created_time": "2026-11-26T16:27:47+0000",
//     //     "full_picture": "https://scontent.fcmb3-2.fna.fbcdn.net/v/t39.30808-6/922984852_122113861347533765_5653494865631971829_n.jpg?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=127cfc&_nc_eui2=AeHNoMR8lzOXhN5XSa1rImt1Ek_CNDIEL4gST8I0MgQviJyPS2YTm2KezREPXxvDycvb4p3w7loBJqqo1V31wkzu&_nc_ohc=pTr_iN6NtKYQ7kNvwH0-eYZ&_nc_oc=AdqgxXGztUtRzgbCcIuE2842bHRvyabJo3osD9_pQtgmtYBk0sH6KF3gp08hkMShoCMBbzMH-riq4iV0F7i7ZY7J&_nc_zt=23&_nc_ht=scontent.fcmb3-2.fna&edm=AKIiGfEEAAAA&_nc_gid=ZzQbElW7fs6M-WiXGYkUzQ&_nc_tpa=Q5bMBQIaYy-LECPCKrYVIBHQvtHoDPgntJvfqHsPwpUER-Dla2wVpiptwuFBPOEIRH-ORq0hDeltfEV3cQ&oh=00_AQWVDsJIAVXyq_sCIjzqh-Fl_t4YnbH8R88HBNaIGpI4Vw&oe=6B1218F2",
//     //     "message": "test image",
//     //     "is_hidden": false,
//     //     "attachments": {
//     //         "data": [
//     //             {
//     //                 "url": "https://www.facebook.com/photo.php?fbid=122113861341533765&set=a.122109882927533765&type=3",
//     //                 "media": {
//     //                     "image": {
//     //                         "height": 720,
//     //                         "src": "https://scontent.fcmb3-2.fna.fbcdn.net/v/t39.30808-6/922984852_122113861347533765_5653494865631971829_n.jpg?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=127cfc&_nc_eui2=AeHNoMR8lzOXhN5XSa1rImt1Ek_CNDIEL4gST8I0MgQviJyPS2YTm2KezREPXxvDycvb4p3w7loBJqqo1V31wkzu&_nc_ohc=pTr_iN6NtKYQ7kNvwH0-eYZ&_nc_oc=AdqgxXGztUtRzgbCcIuE2842bHRvyabJo3osD9_pQtgmtYBk0sH6KF3gp08hkMShoCMBbzMH-riq4iV0F7i7ZY7J&_nc_zt=23&_nc_ht=scontent.fcmb3-2.fna&edm=AKIiGfEEAAAA&_nc_gid=ZzQbElW7fs6M-WiXGYkUzQ&_nc_tpa=Q5bMBQI8WjDZ0gsrQNeFqDqQmWSox6l2m2l4iMs9y-34nkkakAGxdyLDEscBwqBs3A4H81DErsRFRuk-Ig&oh=00_AQVCCluEq5fOpoY7ipB8XKhbEzDujqkbzRvy26DyMBPAZg&oe=6B1218F2",
//     //                         "width": 1280
//     //                     }
//     //                 },
//     //                 "media_type": "photo"
//     //             }
//     //         ]
//     //     },
//     //     "comments": {
//     //         "data": [],
//     //         "summary": {
//     //             "order": "chronological",
//     //             "total_count": 0,
//     //             "can_comment": true
//     //         }
//     //     },
//     //     "like": {
//     //         "data": [],
//     //         "summary": {
//     //             "total_count": 0,
//     //             "viewer_reaction": "NONE"
//     //         }
//     //     },
//     //     "love": {
//     //         "data": [],
//     //         "summary": {
//     //             "total_count": 0,
//     //             "viewer_reaction": "NONE"
//     //         }
//     //     },
//     //     "care": {
//     //         "data": [],
//     //         "summary": {
//     //             "total_count": 0,
//     //             "viewer_reaction": "NONE"
//     //         }
//     //     },
//     //     "haha": {
//     //         "data": [],
//     //         "summary": {
//     //             "total_count": 0,
//     //             "viewer_reaction": "NONE"
//     //         }
//     //     },
//     //     "wow": {
//     //         "data": [],
//     //         "summary": {
//     //             "total_count": 0,
//     //             "viewer_reaction": "NONE"
//     //         }
//     //     },
//     //     "sad": {
//     //         "data": [],
//     //         "summary": {
//     //             "total_count": 0,
//     //             "viewer_reaction": "NONE"
//     //         }
//     //     },
//     //     "angry": {
//     //         "data": [],
//     //         "summary": {
//     //             "total_count": 0,
//     //             "viewer_reaction": "NONE"
//     //         }
//     //     },
//     //     "id": "1403723142829428_122113861521533765"
//     // }

//     let attachement = null;

//     const media = post.attachments.data[0];
//     // const media_type = media.media_type;
//     let media_type = "photo";
//     if (media_type === "video") {

//         attachement = (
//             <iframe
//                 src={media?.media?.source}
//                 title="YouTube video player"
//                 allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
//                 allowFullScreen
//                 className=" inset-0 h-full w-full border-0 "
//             />
//         );

//     } else if (media_type === "photo") {
//         const imageUrl = "https://images.pexels.com/photos/34469327/pexels-photo-34469327.jpeg";
//         // Remember which URL failed instead of resetting state in an effect.
//         const [failedUrl, setFailedUrl] = React.useState<string | null>(null)
//         const showImage = Boolean(imageUrl) && failedUrl !== imageUrl
//         attachement = (
//             showImage ? (
//                 <div className="relative h-full w-full">

//                     {/*  this is for the blur effect */}
//                     <Image
//                         src={imageUrl as string}
//                         fill
//                         alt=""
//                         sizes="(max-width: 640px) 100vw, 384px"
//                         aria-hidden="true"
//                         unoptimized
//                         className="pointer-events-none scale-110 object-cover opacity-50 blur-xl"
//                     />

//                     {/* this is to display the actual image. */}
//                     <Image
//                         src={imageUrl as string}
//                         alt="Post attachment"
//                         fill
//                         sizes="(max-width: 640px) 100vw, 384px"
//                         unoptimized
//                         onError={() => setFailedUrl(imageUrl ?? null)}
//                         className="object-contain"
//                     />
//                 </div>
//             ) : (
//                 <div className="flex h-full w-full flex-col items-center justify-center gap-2 text-sm text-muted-foreground">
//                     <ImageOff className="size-5" aria-hidden="true" />
//                     No image available
//                 </div>
//             ))

//     } else {
//         attachement = (
//             <div className="flex h-full w-full flex-col items-center justify-center gap-2 text-sm text-muted-foreground">
//                 <ImageOff className="size-5" aria-hidden="true" />
//                 No media available
//             </div>
//         )

//     }



//     return (
//         <div className='flex flex-col gap-3'>

//             <AspectRatio ratio={16 / 9} className="bg-muted rounded-xl overflow-hidden">
//                 {attachement}
//             </AspectRatio>

//             <Card>
//                 <CardContent className=''>
//                     {post.message}
//                 </CardContent>
//             </Card>

//         </div>
//     )
// }

// export default PostDetailedCard