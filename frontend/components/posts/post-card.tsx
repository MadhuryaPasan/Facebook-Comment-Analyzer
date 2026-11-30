"use client"

import React from "react"
import Image from "next/image"
import { Copy, ExternalLink, ImageOff, MessageCircle, Share2, Trash } from "lucide-react"
import { Card, CardContent, CardFooter, CardHeader } from "../ui/card"
import { Button } from "../ui/button"
import { Badge } from "../ui/badge"
import { ToggleGroup, ToggleGroupItem } from "../ui/toggle-group"
import { Tooltip, TooltipContent, TooltipTrigger } from "../ui/tooltip"
import { AspectRatio } from "../ui/aspect-ratio"
import { useRouter } from "next/navigation"
import { ContextMenu, ContextMenuContent, ContextMenuGroup, ContextMenuItem, ContextMenuSeparator, ContextMenuShortcut, ContextMenuSub, ContextMenuSubContent, ContextMenuSubTrigger, ContextMenuTrigger } from "../ui/context-menu"
import { toast } from "../ui/toast"
import ReactionsCard from "../reactions"

const REACTION_META = [
  { key: "like", label: "Like", icon: "👍" },
  { key: "love", label: "Love", icon: "❤️" },
  { key: "care", label: "Care", icon: "🤗" },
  { key: "haha", label: "Haha", icon: "😂" },
  { key: "wow", label: "Wow", icon: "😮" },
  { key: "sad", label: "Sad", icon: "😢" },
  { key: "angry", label: "Angry", icon: "😡" },
] as const

export type ReactionKey = (typeof REACTION_META)[number]["key"]
export type ReactionCounts = Partial<Record<ReactionKey, number>>

export interface PostCardProps {
  postID?: string
  message?: string
  imageUrl?: string
  isPostHidden?: boolean
  btnLabel?: string
  reactions?: ReactionCounts
  selectedReaction?: string[]
  positiveComments?: number
  neutralComments?: number
  negativeComments?: number
  totalCommentsCount?: number
  postShareCount?: number
  selectedSentiment?: string[]
}

const toSafeCount = (value?: number): number => {
  if (typeof value !== "number" || !Number.isFinite(value) || value < 0) {
    return 0
  }
  return value
}

const compactFormatter = new Intl.NumberFormat("en", {
  notation: "compact",
  maximumFractionDigits: 1,
})

const formatCount = (count?: number) => compactFormatter.format(toSafeCount(count))

// Whole numbers read faster than "60.34%"; tiny non-zero values stay visible.
const formatPct = (value: number) =>
  value > 0 && value < 1 ? "<1%" : `${Math.round(value)}%`

const SECTION_LABEL = "text-xs font-medium tracking-wide text-muted-foreground"

function StatItem({
  value,
  icon,
  count,
  label,
}: {
  value: string
  icon: React.ReactNode
  count: number
  label: string
}) {
  return (
    <ToggleGroupItem
      value={value}
      aria-label={`${count} ${label}`}
      className="flex h-auto flex-1 items-center justify-start gap-3 rounded-xl border bg-muted/30 px-3.5 py-2.5 text-left"
    >
      <span className="text-muted-foreground" aria-hidden="true">
        {icon}
      </span>
      <span className="flex flex-col leading-tight">
        <span className="text-lg font-semibold tabular-nums">
          {formatCount(count)}
        </span>
        <span className="text-xs font-normal text-muted-foreground">{label}</span>
      </span>
    </ToggleGroupItem>
  )
}

function SentimentOption({
  value,
  label,
  count,
  pct,
  dotClass,
}: {
  value: string
  label: string
  count: number
  pct: number
  dotClass: string
}) {
  return (
    <ToggleGroupItem
      value={value}
      aria-label={`${label}: ${count} comments, ${formatPct(pct)}`}
      className="flex h-auto min-w-0 flex-1 flex-col items-start gap-0.5 rounded-lg px-2 py-2"
    >
      <span className="flex items-center gap-1.5 text-xs font-normal text-muted-foreground">
        <span className={`size-2 rounded-full ${dotClass}`} aria-hidden="true" />
        {label}
      </span>
      <span className="text-base font-semibold tabular-nums text-foreground">
        {formatCount(count)}
      </span>
      <span className="text-xs font-normal tabular-nums text-muted-foreground">
        {formatPct(pct)}
      </span>
    </ToggleGroupItem>
  )
}

function BarSegment({
  count,
  tooltip,
  className,
}: {
  count: number
  tooltip: string
  className: string
}) {
  if (count <= 0) return null
  return (
    <Tooltip>
      <TooltipTrigger
        render={
          <div
            // grow proportionally to the count, never collapse below 4px
            style={{ flexGrow: count, flexBasis: 0 }}
            className={`h-full min-w-1 transition-[flex-grow] duration-300 ${className}`}
          />
        }
      />
      <TooltipContent>{tooltip}</TooltipContent>
    </Tooltip>
  )
}

export const PostCard = ({
  postID,
  message = "",
  imageUrl,
  isPostHidden = true,
  btnLabel = "View Post",
  reactions = { like: 0, love: 0, care: 0, haha: 0, wow: 0, sad: 0, angry: 0 },
  totalCommentsCount = 0,
  postShareCount = 0,
  selectedReaction,
  selectedSentiment,
  positiveComments = 0,
  neutralComments = 0,
  negativeComments = 0,
}: PostCardProps) => {

  const router = useRouter();

  const resolvedCommentsCount = toSafeCount(totalCommentsCount)
  const resolvedSharesCount = toSafeCount(postShareCount)

  // Remember which URL failed instead of resetting state in an effect.
  const [failedUrl, setFailedUrl] = React.useState<string | null>(null)
  const showImage = Boolean(imageUrl) && failedUrl !== imageUrl

  const totalReactions = REACTION_META.reduce(
    (sum, { key }) => sum + toSafeCount(reactions[key]),
    0
  )

  const safePositive = toSafeCount(positiveComments)
  const safeNeutral = toSafeCount(neutralComments)
  const safeNegative = toSafeCount(negativeComments)
  const sentimentTotal = safePositive + safeNeutral + safeNegative
  const denominator = sentimentTotal || 1

  const positivePct = (safePositive / denominator) * 100
  const neutralPct = (safeNeutral / denominator) * 100
  const negativePct = (safeNegative / denominator) * 100

  const statusLabel = isPostHidden ? "Hidden" : "Public"
  const statusHint = isPostHidden
    ? "This post is not visible to the public"
    : "This post is visible to the public"

  return (
    <ContextMenu>
      <ContextMenuTrigger>



        <Card
          data-post-id={postID}
          className="mx-auto w-full max-w-sm gap-0 overflow-hidden pt-0 shadow-lg"
        >
          <AspectRatio ratio={16 / 9} className="bg-muted cursor-pointer" onClick={() => router.push(`/dashboard/posts/${postID}`)}>
            <div className="absolute top-3 right-3 z-10">
              <Tooltip>
                <TooltipTrigger
                  render={
                    <Badge
                      variant="secondary"
                      className="h-7 gap-1.5 bg-background/70 px-2.5 text-foreground shadow-sm backdrop-blur"
                    >
                      <span
                        className={`size-2 rounded-full ${isPostHidden ? "bg-slate-500" : "bg-green-500"
                          }`}
                        aria-hidden="true"
                      />
                      {statusLabel}
                    </Badge>
                  }
                />
                <TooltipContent>{statusHint}</TooltipContent>
              </Tooltip>
            </div>

            {showImage ? (
              <Image
                src={imageUrl as string}
                alt="Post attachment"
                fill
                sizes="(max-width: 640px) 100vw, 384px"
                unoptimized
                onError={() => setFailedUrl(imageUrl ?? null)}
                className="object-cover dark:brightness-90"
              />
            ) : (
              <div className="flex h-full w-full flex-col items-center justify-center gap-2 text-sm text-muted-foreground">
                <ImageOff className="size-5" aria-hidden="true" />
                No image available
              </div>
            )}
          </AspectRatio>

          <CardHeader className="px-5 pt-4 pb-0">
            <p
              title={message.trim() || undefined}
              className="line-clamp-2 min-h-[2lh] text-sm leading-relaxed font-medium"
            >
              {message.trim() || "No message available!"}
            </p>
          </CardHeader>

          <CardContent className="flex flex-col gap-5 px-5 pt-4">
            <section className="flex flex-col gap-2">
              <div className={`flex items-center justify-between ${SECTION_LABEL}`}>
                <h3>REACTIONS</h3>
                <span className="tabular-nums">{formatCount(totalReactions)}</span>
              </div>

              {/* <ToggleGroup
                value={selectedReaction ?? []}
                aria-label="Reactions"
                className="grid w-full grid-cols-7 gap-1 rounded-xl bg-muted/40 p-1"
              >
                {REACTION_META.map((reaction) => {
                  const count = toSafeCount(reactions[reaction.key])
                  return (
                    <Tooltip key={reaction.key}>
                      <TooltipTrigger
                        render={
                          <ToggleGroupItem
                            value={reaction.key}
                            aria-label={`${reaction.label} (${count})`}
                            className="flex h-auto min-w-0 flex-col items-center gap-1 rounded-lg px-0 py-2 text-muted-foreground"
                          >
                            <span className="text-lg leading-none" aria-hidden="true">
                              {reaction.icon}
                            </span>
                            <span className="text-xs font-medium tabular-nums">
                              {formatCount(count)}
                            </span>
                          </ToggleGroupItem>
                        }
                      />
                      <TooltipContent>
                        <p>{`${reaction.label} (${count})`}</p>
                      </TooltipContent>
                    </Tooltip>
                  )
                })}
              </ToggleGroup> */}
              <ReactionsCard reactions={reactions}/>
            </section>

            <ToggleGroup value={[]} aria-label="Engagement" className="flex w-full gap-3">

              <StatItem
                value="comments"
                icon={<MessageCircle className="size-5" />}
                count={resolvedCommentsCount}
                label={resolvedCommentsCount === 1 ? "Comment" : "Comments"}
              />

              <StatItem
                value="shares"
                icon={<Share2 className="size-5" />}
                count={resolvedSharesCount}
                label={resolvedSharesCount === 1 ? "Share" : "Shares"}
              />
            </ToggleGroup>

            <section className="flex flex-col gap-3">
              <h3 className={SECTION_LABEL}>COMMENT SENTIMENT</h3>

              <div
                role="img"
                aria-label={`${safePositive} positive, ${safeNeutral} neutral, ${safeNegative} negative comments`}
                className="flex h-2.5 w-full gap-0.5 overflow-hidden rounded-full bg-muted"
              >
                <BarSegment
                  count={safePositive}
                  tooltip={`${safePositive} positive comments`}
                  className="bg-green-500"
                />
                <BarSegment
                  count={safeNeutral}
                  tooltip={`${safeNeutral} neutral comments`}
                  className="bg-slate-400"
                />
                <BarSegment
                  count={safeNegative}
                  tooltip={`${safeNegative} negative comments`}
                  className="bg-red-500"
                />
              </div>

              <ToggleGroup
                value={selectedSentiment ?? []}
                aria-label="Comment sentiment"
                className="flex w-full items-stretch justify-between gap-1"
                size="sm"
              >
                <SentimentOption
                  value="positive"
                  label="Positive"
                  count={safePositive}
                  pct={positivePct}
                  dotClass="bg-green-500"
                />
                <SentimentOption
                  value="neutral"
                  label="Neutral"
                  count={safeNeutral}
                  pct={neutralPct}
                  dotClass="bg-slate-400"
                />
                <SentimentOption
                  value="negative"
                  label="Negative"
                  count={safeNegative}
                  pct={negativePct}
                  dotClass="bg-red-500"
                />
              </ToggleGroup>
            </section>
          </CardContent>

          <CardFooter className="px-5 pt-5 pb-5">
            <Button
              type="button"
              className="h-11 w-full"
              onClick={() => router.push(`/dashboard/posts/${postID}`)}
            >
              {btnLabel}
            </Button>
          </CardFooter>
        </Card>

      </ContextMenuTrigger>
      <PostContextMenueLogic postID={postID} />
    </ContextMenu>
  )
}






function PostContextMenueLogic({ postID }: { postID?: string }) {
  const router = useRouter();
  const handleCopy = async () => {
    if (!postID) return

    try {
      await navigator.clipboard.writeText(postID)
      toast.add({
        type: "success",
        description: `Copied to clipboard`,
      })
    } catch (err) {
      console.error("Failed to copy:", err)
      toast.add({
        type: "error",
        description: "Could not copy the Post ID to your clipboard.",
      })
    }
  }

  return (
    <ContextMenuContent className="w-48">
      <ContextMenuGroup>
        <ContextMenuItem onClick={() => router.push(`/dashboard/posts/${postID}`)}>
          <ExternalLink /> View Post
          {/* <ContextMenuShortcut>⌘c</ContextMenuShortcut> */}
        </ContextMenuItem>
        <ContextMenuItem onClick={handleCopy}>
          <Copy />
          Copy Post ID
          {/* <ContextMenuShortcut>⌘c</ContextMenuShortcut> */}
        </ContextMenuItem>
        <ContextMenuItem disabled>
          Edit
        </ContextMenuItem>
        <ContextMenuSeparator />
        <ContextMenuSub>
          <ContextMenuSubTrigger>More Tools</ContextMenuSubTrigger>
          <ContextMenuSubContent className="w-44">
            <ContextMenuGroup>
              <ContextMenuItem  ><span className={"text-red-400 flex gap-3"}> <Trash />  Delete</span></ContextMenuItem>
            </ContextMenuGroup>
          </ContextMenuSubContent>
        </ContextMenuSub>
      </ContextMenuGroup>
    </ContextMenuContent>
  )
}















//////////////////////////////////// version 1
// "use client"

// import React from "react"
// import {
//   Card,
//   CardContent,
//   CardFooter,
//   CardHeader,
// } from "./ui/card"
// import { Button } from "./ui/button"
// import { Badge } from "./ui/badge"
// import { ToggleGroup, ToggleGroupItem } from "./ui/toggle-group"
// import { Tooltip, TooltipContent, TooltipTrigger } from "./ui/tooltip"
// import { AspectRatio } from "./ui/aspect-ratio"
// import Image from "next/image"
// import { Dot, MessageCircle, MessageSquareShare } from "lucide-react"

// const REACTION_META = [
//   { key: "like", label: "Like", icon: "👍" },
//   { key: "love", label: "Love", icon: "❤️" },
//   { key: "care", label: "Care", icon: "🤗" },
//   { key: "haha", label: "Haha", icon: "😂" },
//   { key: "wow", label: "Wow", icon: "😮" },
//   { key: "sad", label: "Sad", icon: "😢" },
//   { key: "angry", label: "Angry", icon: "😡" },
// ] as const

// export type ReactionKey = (typeof REACTION_META)[number]["key"]
// export type ReactionCounts = Partial<Record<ReactionKey, number>>

// export interface PostCardProps {
//   postID?: string
//   message?: string
//   imageUrl?: string
//   isPostHidden?: boolean
//   btnLabel?: string
//   btnLable?: string
//   reactions?: ReactionCounts
//   selectedReaction?: string[]
//   positiveComments?: number
//   neutralComments?: number
//   negativeComments?: number
//   totalCommentsCount?: number
//   totalCommetnsCount?: number
//   postShareCount?: number
//   selectedSentiment?: string[]
//   // onActionClick?: () => void
// }

// const toSafeCount = (value?: number): number => {
//   if (typeof value !== "number" || !Number.isFinite(value) || value < 0) {
//     return 0
//   }
//   return value
// }

// export const PostCard = ({
//   postID,
//   message = "",
//   imageUrl,
//   isPostHidden = true,
//   btnLabel,
//   btnLable = "View Post",
//   reactions = { like: 0, love: 0, care: 0, haha: 0, wow: 0, sad: 0, angry: 0 },
//   totalCommentsCount,
//   totalCommetnsCount = 0,
//   postShareCount = 0,
//   selectedReaction,
//   selectedSentiment,
//   positiveComments = 0,
//   neutralComments = 0,
//   negativeComments = 0,
//   // onActionClick

// }: PostCardProps) => {
//   const resolvedButtonLabel = btnLabel ?? btnLable
//   const resolvedCommentsCount = toSafeCount(totalCommentsCount ?? totalCommetnsCount)
//   const resolvedSharesCount = toSafeCount(postShareCount)

//   const formatCount = (count: number) => {
//     const safeCount = toSafeCount(count)
//     return new Intl.NumberFormat("en", {
//       notation: "compact",
//       maximumFractionDigits: 1,
//     }).format(safeCount)
//   }

//   const [imgError, setImgError] = React.useState(false)

//   React.useEffect(() => {
//     setImgError(false)
//   }, [imageUrl])

//   const totalReactions = REACTION_META.reduce(
//     (sum, { key }) => sum + toSafeCount(reactions[key]),
//     0
//   )

//   const safePositive = toSafeCount(positiveComments)
//   const safeNeutral = toSafeCount(neutralComments)
//   const safeNegative = toSafeCount(negativeComments)
//   const sentimentTotal = safePositive + safeNeutral + safeNegative
//   const denominator = sentimentTotal || 1

//   const positivePct = (safePositive / denominator) * 100
//   const neutralPct = (safeNeutral / denominator) * 100
//   const negativePct = (safeNegative / denominator) * 100

//   return (
//     <Card
//       data-post-id={postID}
//       className="mx-auto w-full max-w-sm gap-1 overflow-hidden pt-0 shadow-lg"
//     >
//       <AspectRatio ratio={16 / 9} className="w-full max-w-sm rounded-lg bg-muted">
//         <div className="absolute top-2 right-2 z-10">
//           {isPostHidden ? (
//             <Tooltip>
//               <TooltipTrigger
//                 render={
//                   <Badge variant="default" className="p-3">
//                     <Dot className="scale-500 text-slate-500" />
//                     Hidden
//                   </Badge>
//                 }
//               />
//               <TooltipContent>
//                 This post is not visible to the public
//               </TooltipContent>
//             </Tooltip>
//           ) : (
//             <Tooltip>
//               <TooltipTrigger
//                 render={
//                   <Badge variant="default" className="p-3">
//                     <Dot className="scale-500 text-green-500" />
//                     Public
//                   </Badge>
//                 }
//               />
//               <TooltipContent>
//                 This post is visible to the public
//               </TooltipContent>
//             </Tooltip>
//           )}
//         </div>

//         {imageUrl && !imgError ? (
//           <Image
//             src={imageUrl}
//             alt="Post attachment"
//             fill
//             sizes="(max-width: 640px) 100vw, 384px"
//             unoptimized
//             onError={() => setImgError(true)}
//             className="rounded-lg object-cover dark:brightness-90"
//             loading="eager" // Disables lazy loading
//           />
//         ) : (
//           <div className="flex h-full w-full flex-col items-center justify-center gap-1 px-1 py-2 text-muted-foreground opacity-50">
//             No image available
//           </div>
//         )}
//       </AspectRatio>

//       <CardHeader className="min-h-17 pt-3">
//         <div className="line-clamp-2">{message.trim() || "No message available!"}</div>
//       </CardHeader>

//       <CardContent>

//         <div className="flex w-full items-center justify-between text-xs opacity-45">
//           <div>REACTIONS</div>
//           <div>{formatCount(totalReactions)}</div>
//         </div>
//         <ToggleGroup
//           value={selectedReaction}
//           className="grid w-full grid-cols-7 gap-1 "
//         >
//           {REACTION_META.map((reaction) => {
//             const count = toSafeCount(reactions[reaction.key])
//             return (
//               <div key={reaction.key}>
//                 <Tooltip>
//                   <TooltipTrigger
//                     render={
//                       <ToggleGroupItem
//                       value={reaction.key}
//                       aria-label={`${reaction.label} (${count})`}
//                       className="flex h-auto flex-col items-center text-muted-foreground"
//                       >
//                         <span className="text-base leading-none" aria-hidden="true">
//                           {reaction.icon}
//                         </span>
//                         <span className="text-xs font-medium tabular-nums">
//                           {formatCount(count)}
//                         </span>
//                       </ToggleGroupItem>
//                     }
//                     />
//                   <TooltipContent>
//                     <p>{`${reaction.label} (${count})`}</p>
//                   </TooltipContent>
//                 </Tooltip>
//               </div>
//             )
//           })}
//         </ToggleGroup>


//         <ToggleGroup className="flex w-full items-center justify-between pt-2 text-xs text-muted-foreground">
//           <ToggleGroupItem className="inline-flex items-center gap-1.5 px-2 py-1">
//             <MessageCircle className="size-4" />
//             <span>{formatCount(resolvedCommentsCount)} Comments</span>
//           </ToggleGroupItem>
//           <ToggleGroupItem className="inline-flex items-center gap-1.5 px-2 py-1">
//             <MessageSquareShare className="size-4" />
//             <span>{formatCount(resolvedSharesCount)} Shares</span>
//           </ToggleGroupItem>
//         </ToggleGroup>

//         <section className="space-y-1.5 pt-3">
//           <div className="text-xs opacity-45">COMMENT SENTIMENT</div>

//           <div className="flex h-2.5 w-full gap-1 overflow-hidden rounded-full border bg-muted">
//             {safePositive > 0 && (
//               <Tooltip>
//                 <TooltipTrigger
//                   render={
//                     <div
//                       style={{ width: `${positivePct}%` }}
//                       className="h-full bg-green-500 transition-all duration-300"
//                     />
//                   }
//                 />
//                 <TooltipContent>
//                   {safePositive} positive comments
//                 </TooltipContent>
//               </Tooltip>
//             )}
//             {safeNeutral > 0 && (
//               <Tooltip>
//                 <TooltipTrigger
//                   render={
//                     <div
//                       style={{ width: `${neutralPct}%` }}
//                       className="h-full bg-slate-400 transition-all duration-300"
//                     />
//                   }
//                 />
//                 <TooltipContent>
//                   {safeNeutral} neutral comments
//                 </TooltipContent>
//               </Tooltip>
//             )}
//             {safeNegative > 0 && (
//               <Tooltip>
//                 <TooltipTrigger
//                   render={
//                     <div
//                       style={{ width: `${negativePct}%` }}
//                       className="h-full bg-red-500 transition-all duration-300"
//                     />
//                   }
//                 />
//                 <TooltipContent>
//                   {safeNegative} negative comments
//                 </TooltipContent>
//               </Tooltip>
//             )}
//           </div>

//           <ToggleGroup
//             value={selectedSentiment}
//             className="flex w-full items-center justify-between gap-2 text-muted-foreground"
//             size="sm"
//           >
//             <ToggleGroupItem
//               value="positive"
//               className="flex h-auto flex-1 flex-col items-center gap-0.5 py-1.5"
//             >
//               <div className="flex items-center gap-1">
//                 <span className="size-2 rounded-full bg-green-500" />
//                 <span className="text-xs">Positive</span>
//               </div>
//               <div className="text-sm font-medium text-foreground">
//                 {formatCount(safePositive)}
//               </div>
//               <span className="text-xs">{positivePct.toFixed(2)}%</span>
//             </ToggleGroupItem>

//             <ToggleGroupItem
//               value="neutral"
//               className="flex h-auto flex-1 flex-col items-center gap-0.5 py-1.5"
//             >
//               <div className="flex items-center gap-1">
//                 <span className="size-2 rounded-full bg-slate-400" />
//                 <span className="text-xs">Neutral</span>
//               </div>
//               <div className="text-sm font-medium text-foreground">
//                 {formatCount(safeNeutral)}
//               </div>
//               <span className="text-xs">{neutralPct.toFixed(2)}%</span>
//             </ToggleGroupItem>

//             <ToggleGroupItem
//               value="negative"
//               className="flex h-auto flex-1 flex-col items-center gap-0.5 py-1.5"
//             >
//               <div className="flex items-center gap-1">
//                 <span className="size-2 rounded-full bg-red-500" />
//                 <span className="text-xs">Negative</span>
//               </div>
//               <div className="text-sm font-medium text-foreground">
//                 {formatCount(safeNegative)}
//               </div>
//               <span className="text-xs">{negativePct.toFixed(2)}%</span>
//             </ToggleGroupItem>
//           </ToggleGroup>
//         </section>
//       </CardContent>

//       <CardFooter>
//         <Button type="button" className="w-full" onClick={()=>{console.log(postID)}}>
//           {resolvedButtonLabel}
//         </Button>
//       </CardFooter>
//     </Card>
//   )
// }