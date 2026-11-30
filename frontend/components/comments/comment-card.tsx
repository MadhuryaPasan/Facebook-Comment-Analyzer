"use client"
import React from 'react'
import { Avatar, AvatarFallback, AvatarImage } from '../ui/avatar'
import { Card, CardAction, CardContent, CardFooter, CardHeader, CardTitle } from '../ui/card'
import { Badge } from '../ui/badge'
import { Copy, Icon, MessageCircleReply, MessageCircleReplyIcon, MessageSquareReply, Reply, SmilePlus, ThumbsUp, Trash } from 'lucide-react'
import ReactionsCard from '../reactions'
import { HoverCard, HoverCardContent, HoverCardTrigger } from '../ui/hover-card'
import { Button } from '../ui/button'
import { toast } from '../ui/toast'
import { ContextMenu, ContextMenuContent, ContextMenuGroup, ContextMenuItem, ContextMenuSeparator, ContextMenuShortcut, ContextMenuSub, ContextMenuSubContent, ContextMenuSubTrigger, ContextMenuTrigger } from "../ui/context-menu"


const CommentCard = () => {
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
    return (
        <ContextMenu>
            <ContextMenuTrigger>
                <Card className='ring-0'>
                    <div className='grid grid-cols-[auto_1fr]'>
                        <div>
                            <Avatar className={"ml-2"}>
                                <AvatarImage src="https://github.com/shadcn.png" />
                                <AvatarFallback>CN</AvatarFallback>
                            </Avatar>
                        </div>
                        <div>
                            <CardHeader>
                                <CardTitle>
                                    <div className='flex items-baseline gap-2'>
                                        <span className='font-semibold opacity-90'>{"User Name"}</span>
                                        <span className='text-xs text-muted-foreground font-light'>{"2h ago"}</span>
                                    </div>
                                </CardTitle>
                                <CardAction>
                                    <Badge
                                        variant="secondary"
                                        className="h-7 gap-1.5  px-2.5 text-foreground "
                                    > <span
                                            className={`size-2 rounded-full bg-green-500`}
                                            aria-hidden="true"
                                        />
                                        {"Positive"}</Badge>
                                </CardAction>
                            </CardHeader>
                            <CardContent>
                                <div>

                                    {"Really useful session. The part about component APIs finally made the naming conventions click for our team."}
                                </div>
                                <div className='flex gap-4'>

                                    <div >

                                        <HoverCard>
                                            <HoverCardTrigger delay={10} closeDelay={100}
                                                render={
                                                    <div className='pt-2 text-xs text-muted-foreground grid grid-cols-[auto_1fr] gap-1'>
                                                        <SmilePlus className='size-3.5' />
                                                        <span>{128}</span>
                                                    </div>}
                                            />
                                            <HoverCardContent className="flex w-64 flex-col gap-0.5">

                                                <ReactionsCard reactionMeta={CUSTOM_REACTIONS} reactions={{ like: 44, love: 88, care: 120, haha: 310, wow: 54, sad: 12, angry: 5, dislike: 9 }} />
                                            </HoverCardContent>
                                        </HoverCard>
                                    </div>
                                    <div className='pt-2 text-xs text-muted-foreground grid grid-cols-[auto_1fr] gap-1'>
                                        <MessageSquareReply className='size-3.5' />
                                        <span>{18} Replies</span>
                                    </div>

                                </div>
                            </CardContent>
                        </div>
                    </div>
                </Card>
            </ContextMenuTrigger>
            <CommentContextMenueLogic commentID={"342342"} />
        </ContextMenu>
    )
}

export default CommentCard



function CommentContextMenueLogic({ commentID }: { commentID?: string }) {
    const handleCopy = async () => {
        if (!commentID) return

        try {
            await navigator.clipboard.writeText(commentID)
            toast.add({
                type: "success",
                description: `Copied to clipboard`,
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
                    <Copy />
                    Copy Comment ID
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