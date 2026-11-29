import React from 'react'
import { Avatar, AvatarFallback, AvatarImage } from '../ui/avatar'
import { Card, CardAction, CardContent, CardFooter, CardHeader, CardTitle } from '../ui/card'
import { Badge } from '../ui/badge'
import { MessageCircleReply, MessageCircleReplyIcon, MessageSquareReply, Reply, ThumbsUp } from 'lucide-react'

const CommentCard = () => {
    return (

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

                            <div className='pt-2 text-xs text-muted-foreground grid grid-cols-[auto_1fr] gap-1'>
                                <ThumbsUp className='size-3' />
                                <span>{128}</span>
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
        // <div className='grid grid-cols-[auto_1fr] gap-2 p-2 '>
        //     <div>
        //         <Avatar>
        //             <AvatarImage src="https://github.com/shadcn.png" />
        //             <AvatarFallback>CN</AvatarFallback>
        //         </Avatar>
        //     </div>
        //     <div>
        //         {/* user name and time */}
        //         <div className='flex items-baseline gap-2'>
        //             <span className='font-semibold opacity-90'>{"User Name"}</span>
        //             <span className='text-xs text-muted-foreground font-light'>{"2h ago"}</span>
        //         </div>
        //         {/* comment */}
        //         <div className='opacity-80'>
        //             {"Really useful session. The part about component APIs finally made the naming conventions click for our team."}
        //         </div>
        //     </div>
        // </div>
    )
}

export default CommentCard