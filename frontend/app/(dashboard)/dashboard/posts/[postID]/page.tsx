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
                <ResizablePanel defaultSize={30}>
                    <div className="flex h-full flex-col p-6">
                        {/* <span className="font-semibold">Post ID: {postID}</span> */}
                        <PostDetailedCard/>
                    </div>
                </ResizablePanel>

                <ResizableHandle withHandle />

                <ResizablePanel defaultSize={70}>
                    <div className="flex h-full  p-6">
                        <span className="font-semibold">One</span>
                    </div>
                </ResizablePanel>
            </ResizablePanelGroup>
        </div>
    )
}

export default page