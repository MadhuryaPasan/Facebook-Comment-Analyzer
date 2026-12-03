
"use client"

import React from "react"
import { Avatar, AvatarFallback, AvatarImage } from "../ui/avatar"
import {
    Card,
    CardAction,
    CardContent,
    CardHeader,
    CardTitle,
} from "../ui/card"
import { Badge } from "../ui/badge"
import {
    Copy,
    MessageSquareReply,
    SmilePlus,
    Trash,
} from "lucide-react"
import ReactionsCard from "../reactions"
import {
    HoverCard,
    HoverCardContent,
    HoverCardTrigger,
} from "../ui/hover-card"
import { toast } from "../ui/toast"
import {
    ContextMenu,
    ContextMenuContent,
    ContextMenuGroup,
    ContextMenuItem,
    ContextMenuSeparator,
    ContextMenuSub,
    ContextMenuSubContent,
    ContextMenuSubTrigger,
    ContextMenuTrigger,
} from "../ui/context-menu"


const CUSTOM_REACTIONS = [
    { key: "like", label: "Like", icon: "👍" },
    { key: "love", label: "Love", icon: "❤️" },
    { key: "care", label: "Care", icon: "🤗" },
    { key: "haha", label: "Haha", icon: "😂" },
    { key: "wow", label: "Wow", icon: "😮" },
    { key: "sad", label: "Sad", icon: "😢" },
    { key: "angry", label: "Angry", icon: "😡" },
    { key: "dislike", label: "Dislike", icon: "👎" },
] as const


export type ReactionKey = (typeof CUSTOM_REACTIONS)[number]["key"]
export type ReactionCounts = Partial<Record<ReactionKey, number>>


const toSafeCount = (value?: number): number => {
    if (typeof value !== "number" || !Number.isFinite(value) || value < 0) {
        return 0
    }
    return value
}


interface CommentProps {
    id: string
    userName?: string
    message?: string
    sentiment?: string
    reactions?: ReactionCounts
    replyCount?: number
    replies?: CommentProps[]
}


const CommentReplyCard = ({
    id,
    userName = "N/A",
    message = "N/A",
    sentiment = "N/A",
    reactions = {
        like: 0,
        love: 0,
        care: 0,
        haha: 0,
        wow: 0,
        sad: 0,
        angry: 0,
        dislike: 0,
    },
    replyCount,
}: CommentProps) => {

    const totalReactions = CUSTOM_REACTIONS.reduce(
        (sum, { key }) => sum + toSafeCount(reactions[key]),
        0
    )

    const sentimentColor =
        sentiment?.toLowerCase() === "positive"
            ? "bg-green-500"
            : sentiment?.toLowerCase() === "neutral"
                ? "bg-slate-400"
                : sentiment?.toLowerCase() === "negative"
                    ? "bg-red-500"
                    : "bg-accent"

    return (
        <ContextMenu>
            <ContextMenuTrigger>
                <Card className="
                    w-full
                    bg-transparent
                    ring-0
                    border-transparent
                    p-0
                    py-2
                    transition-colors
                    duration-200
                    hover:bg-muted/60
                ">
                    <div className="grid grid-cols-[auto_minmax(0,1fr)] gap-2">

                        {/* Avatar */}
                        <div className="pl-2 pt-1">
                            <Avatar className="size-9">
                                <AvatarImage src="https://github.com/shadcn.png" />
                                <AvatarFallback>CN</AvatarFallback>
                            </Avatar>
                        </div>

                        {/* Comment Content */}
                        <div className="min-w-0">

                            <CardHeader className="flex-row items-center justify-between gap-2 px-3 py-1">

                                <CardTitle className="min-w-0">
                                    <div className="flex flex-wrap items-baseline gap-x-2 gap-y-0.5">
                                        <span className="font-semibold text-sm opacity-90">
                                            {userName}
                                        </span>

                                        <span className="text-xs text-muted-foreground font-light">
                                            {"2h ago"}
                                        </span>
                                    </div>
                                </CardTitle>

                                <CardAction className="shrink-0">
                                    <Badge
                                        variant="secondary"
                                        className="h-6 gap-1.5 px-2 text-xs font-normal"
                                    >
                                        <span
                                            className={`size-2 rounded-full ${sentimentColor}`}
                                            aria-hidden="true"
                                        />
                                        {sentiment}
                                    </Badge>
                                </CardAction>

                            </CardHeader>

                            <CardContent className="px-3 pt-1 pb-2">

                                {/* Message */}
                                <div className="
                                    text-sm
                                    leading-relaxed
                                    whitespace-pre-wrap
                                    break-words
                                ">
                                    {message}
                                </div>

                                {/* Engagement Information */}
                                <div className="flex items-center gap-5 mt-2">

                                    {/* Reactions */}
                                    <HoverCard>
                                        <HoverCardTrigger
                                            delay={10}
                                            closeDelay={100}
                                            render={
                                                <div className="
                                                    flex
                                                    items-center
                                                    gap-1.5
                                                    text-xs
                                                    text-muted-foreground
                                                    cursor-default
                                                    hover:text-foreground
                                                    transition-colors
                                                ">
                                                    <SmilePlus className="size-3.5" />
                                                    <span>{totalReactions}</span>
                                                </div>
                                            }
                                        />

                                        <HoverCardContent className="flex w-64 flex-col gap-0.5 p-0">
                                            <ReactionsCard
                                                reactionMeta={CUSTOM_REACTIONS}
                                                reactions={reactions}
                                            />
                                        </HoverCardContent>
                                    </HoverCard>

                                    {/* Replies */}
                                    <div className="
                                        flex
                                        items-center
                                        gap-1.5
                                        text-xs
                                        text-muted-foreground
                                    ">
                                        <MessageSquareReply className="size-3.5" />
                                        <span>
                                            {toSafeCount(replyCount)} Replies
                                        </span>
                                    </div>

                                </div>

                            </CardContent>
                        </div>
                    </div>
                </Card>
            </ContextMenuTrigger>

            <CommentContextMenueLogic commentID={id} />

        </ContextMenu>
    )
}

export default CommentReplyCard



function CommentContextMenueLogic({
    commentID,
}: {
    commentID?: string
}) {

    const handleCopy = async () => {
        if (!commentID) return

        try {
            await navigator.clipboard.writeText(commentID)

            toast.add({
                type: "success",
                description: "Copied to clipboard",
            })

        } catch (err) {
            console.error("Failed to copy:", err)

            toast.add({
                type: "error",
                description: "Could not copy the Comment ID to your clipboard.",
            })
        }
    }

    return (
        <ContextMenuContent className="w-48">

            <ContextMenuGroup>

                <ContextMenuItem onClick={handleCopy}>
                    <Copy className="size-4" />
                    Copy Comment ID
                </ContextMenuItem>

                <ContextMenuItem disabled>
                    Edit
                </ContextMenuItem>

                <ContextMenuSeparator />

                <ContextMenuSub>
                    <ContextMenuSubTrigger>
                        More Tools
                    </ContextMenuSubTrigger>

                    <ContextMenuSubContent className="w-44">

                        <ContextMenuGroup>
                            <ContextMenuItem
                                className="text-destructive focus:text-destructive focus:bg-destructive/10"
                            >
                                <Trash className="size-4 text-destructive!" />
                                Delete
                            </ContextMenuItem>
                        </ContextMenuGroup>

                    </ContextMenuSubContent>
                </ContextMenuSub>

            </ContextMenuGroup>

        </ContextMenuContent>
    )
}



























//// version 1

// "use client"
// import React from 'react'
// import { Avatar, AvatarFallback, AvatarImage } from '../ui/avatar'
// import { Card, CardAction, CardContent, CardFooter, CardHeader, CardTitle } from '../ui/card'
// import { Badge } from '../ui/badge'
// import { Copy, Icon, MessageCircleReply, MessageCircleReplyIcon, MessageSquareReply, Reply, SmilePlus, ThumbsUp, Trash } from 'lucide-react'
// import ReactionsCard from '../reactions'
// import { HoverCard, HoverCardContent, HoverCardTrigger } from '../ui/hover-card'
// import { Button } from '../ui/button'
// import { toast } from '../ui/toast'
// import { ContextMenu, ContextMenuContent, ContextMenuGroup, ContextMenuItem, ContextMenuSeparator, ContextMenuShortcut, ContextMenuSub, ContextMenuSubContent, ContextMenuSubTrigger, ContextMenuTrigger } from "../ui/context-menu"
// import { Separator } from '../ui/separator'



// const CUSTOM_REACTIONS = [
//     { key: "like", label: "Like", icon: "👍" },
//     { key: "love", label: "Love", icon: "❤️" },
//     { key: "care", label: "Care", icon: "🤗" },
//     { key: "haha", label: "Haha", icon: "😂" },
//     { key: "wow", label: "Wow", icon: "😮" },
//     { key: "sad", label: "Sad", icon: "😢" },
//     { key: "angry", label: "Angry", icon: "😡" },
//     { key: "dislike", label: "Dislike", icon: "👎" },
// ] as const


// export type ReactionKey = (typeof CUSTOM_REACTIONS)[number]["key"]
// export type ReactionCounts = Partial<Record<ReactionKey, number>>


// const toSafeCount = (value?: number): number => {
//     if (typeof value !== "number" || !Number.isFinite(value) || value < 0) {
//         return 0
//     }
//     return value
// }

// interface CommentProps {
//     id: string
//     userName?: string
//     message?: string
//     sentiment?: string
//     reactions?: ReactionCounts
//     replyCount?: number
//     replies?: CommentProps[]
// }
// const CommentReplyCard = ({
//     id,
//     userName = "N/A",
//     message = "N/A",
//     sentiment = "N/A",
//     reactions = { like: 0, love: 0, care: 0, haha: 0, wow: 0, sad: 0, angry: 0, dislike: 0 },
//     replyCount
// }: CommentProps) => {
//     const totalReactions = CUSTOM_REACTIONS.reduce(
//         (sum, { key }) => sum + toSafeCount(reactions[key]),
//         0
//     )
//     return (
//         <ContextMenu >
//             <ContextMenuTrigger >
//                 <Card className='ring-0 p-0 bg-transparent py-2 w-full hover:bg-muted-foreground/15 hover:outline-1 transition-colors duration-400 ease-in-out' >
//                     <div className='grid grid-cols-[auto_1fr]'>
//                         <div>
//                             <Avatar className={"ml-2"}>
//                                 <AvatarImage src="https://github.com/shadcn.png" />
//                                 <AvatarFallback>CN</AvatarFallback>
//                             </Avatar>
//                         </div>
//                         <div>
//                             <CardHeader>
//                                 <CardTitle>
//                                     <div className='flex items-baseline gap-2'>
//                                         <span className='font-semibold opacity-90'>{userName}</span>
//                                         <span className='text-xs text-muted-foreground font-light'>{"2h ago"}</span>
//                                     </div>
//                                 </CardTitle>
//                                 <CardAction>
//                                     <Badge
//                                         variant="secondary"
//                                         className="h-7 gap-1.5  px-2.5 text-foreground"
//                                     > <span
//                                             className={
//                                                 `size-2 rounded-full
//                                                 ${sentiment?.toLowerCase() === "positive" ? "bg-green-500"
//                                                     : sentiment?.toLowerCase() === "neutral" ? "bg-slate-400"
//                                                         : sentiment?.toLowerCase() === "negative" ? "bg-red-500"
//                                                             : "bg-accent"
//                                                 }
//                                                 `}
//                                             aria-hidden="true"
//                                         />
//                                         {sentiment}</Badge>
//                                 </CardAction>
//                             </CardHeader>
//                             <CardContent>
//                                 <div>

//                                     {message}
//                                 </div>
//                                 <div className='flex gap-4'>

//                                     <div >

//                                         <HoverCard>
//                                             <HoverCardTrigger delay={10} closeDelay={100}
//                                                 render={
//                                                     <div className='pt-2 text-xs text-muted-foreground grid grid-cols-[auto_1fr] gap-1'>
//                                                         <SmilePlus className='size-3.5' />
//                                                         <span>{totalReactions}</span>
//                                                     </div>}
//                                             />
//                                             <HoverCardContent className="flex w-64 flex-col gap-0.5 p-0">

//                                                 <ReactionsCard reactionMeta={CUSTOM_REACTIONS} reactions={reactions} />
//                                             </HoverCardContent>
//                                         </HoverCard>
//                                     </div>
//                                     <div className='pt-2 text-xs text-muted-foreground grid grid-cols-[auto_1fr] gap-1'>
//                                         <MessageSquareReply className='size-3.5' />
//                                         <span>{toSafeCount(replyCount)} Replies</span>
//                                     </div>

//                                 </div>
//                             </CardContent>
//                         </div>
//                     </div>

//                 </Card>
//             </ContextMenuTrigger>
//             <CommentContextMenueLogic commentID={id} />
//         </ContextMenu>
//     )
// }

// export default CommentReplyCard



// function CommentContextMenueLogic({ commentID }: { commentID?: string }) {
//     const handleCopy = async () => {
//         if (!commentID) return

//         try {
//             await navigator.clipboard.writeText(commentID)
//             toast.add({
//                 type: "success",
//                 description: `Copied to clipboard`,
//             })
//         } catch (err) {
//             console.error("Failed to copy:", err)
//             toast.add({
//                 type: "error",
//                 description: "Could not copy the Comment ID to your clipboard.",
//             })
//         }
//     }
//     return (
//         <ContextMenuContent className="w-fit">
//             <ContextMenuGroup>
//                 <ContextMenuItem onClick={handleCopy}>
//                     <Copy />
//                     Copy Comment ID
//                 </ContextMenuItem>
//                 <ContextMenuItem disabled>
//                     Edit
//                 </ContextMenuItem>
//                 <ContextMenuSeparator />
//                 <ContextMenuSub>
//                     <ContextMenuSubTrigger>More Tools</ContextMenuSubTrigger>
//                     <ContextMenuSubContent className="w-44">
//                         <ContextMenuGroup>
//                             <ContextMenuItem  ><span className={"text-red-400 flex gap-3"}> <Trash />  Delete</span></ContextMenuItem>
//                         </ContextMenuGroup>
//                     </ContextMenuSubContent>
//                 </ContextMenuSub>
//             </ContextMenuGroup>
//         </ContextMenuContent>

//     )

// }