import React from 'react'
import CommentCard from './comment-card'

const CommentList = () => {
  return (
    <div>
        <div className='gap-2  flex items-baseline'>
            <span className='font-bold text-lg'>Comments</span>
            <span className='text-muted-foreground text-sm'>Showing {6} of {'2.3k'}</span>
        </div>
        <CommentCard/>
    </div>
  )
}

export default CommentList