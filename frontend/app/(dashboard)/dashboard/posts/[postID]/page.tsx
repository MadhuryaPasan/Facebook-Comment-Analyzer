import CommentList from '@/components/comments/comment-list'
import PostDetailedCard from '@/components/posts/post-detailed-card'
import { ResizableHandle, ResizablePanel, ResizablePanelGroup } from '@/components/ui/resizable'
import React from 'react'

const page = async ({ params, }: { params: Promise<{ postID: string }> }) => {

    const { postID } = await params
    return (
        <div className="h-screen w-full">
            <ResizablePanelGroup
                orientation="horizontal"
                className="h-full rounded-lg "
            >
                <ResizablePanel defaultSize={40}>
                    <div className="flex h-full flex-col p-2">
                        {/* <span className="font-semibold">Post ID: {postID}</span> */}
                        <PostDetailedCard id={postID} />
                    </div>
                </ResizablePanel>

                <ResizableHandle withHandle />

                <ResizablePanel defaultSize={60}>
                    <div className="flex h-full w-full overflow-y-auto p-2">
                        <CommentList />
                    </div>
                </ResizablePanel>
            </ResizablePanelGroup>
        </div>
    )
}

export default page