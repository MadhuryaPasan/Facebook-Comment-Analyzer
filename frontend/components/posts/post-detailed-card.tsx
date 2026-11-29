import React from 'react'
import { AspectRatio } from '../ui/aspect-ratio'
import Image from 'next/image'

const PostDetailedCard = () => {
    return (
        <div>
            <div>
                <AspectRatio ratio={16 / 9} className="w-full max-w-sm rounded-lg bg-muted">
                    <Image
                        src="https://avatar.vercel.sh/shadcn1"
                        alt="Photo"
                        fill
                        className="rounded-lg object-cover grayscale dark:brightness-20"
                    />
                </AspectRatio>
            </div>

        </div>
    )
}

export default PostDetailedCard