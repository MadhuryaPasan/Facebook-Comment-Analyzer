import React from 'react'
import CommentReplyCard from './comment-card'

const CommentList = () => {

  const comments = [
    {
      "id": "1",
      "userName": "Test User Name",
      "message": "this is a test comment 1",
      "sentiment": "Positive",
      "reactions": { like: 44, love: 88, care: 120, haha: 310, wow: 54, sad: 12, angry: 5, dislike: 9 },
      "replyCount": 50,
      "replies": [
        {
          "id": "1_1",
          "userName": "Test User Name",
          "message": "this is a test reply 1",
          "sentiment": "Positive",
          "reactions": { like: 44, love: 88, care: 120, haha: 310, wow: 54, sad: 12, angry: 5, dislike: 9 },
          "replyCount": 50,
          "replies": [
            {
              "id": "1_1_1",
              "userName": "Test User Name",
              "message": "this is a test reply reply 1",
              "sentiment": "Positive",
              "reactions": { like: 44, love: 88, care: 120, haha: 310, wow: 54, sad: 12, angry: 5, dislike: 9 },
              "replyCount": 50,
              "replies": [

              ]
            }
          ]
        },
        {
          "id": "1_2",
          "userName": "Test User Name",
          "message": "this is a test reply 2",
          "sentiment": "Neutral",
          "reactions": { like: 44, love: 88, care: 120, haha: 310, wow: 54, sad: 12, angry: 5, dislike: 9 },
          "replyCount": 50,
          "replies": []
        }
      ]
    },
    {
      "id": "2",
      "userName": "Test User Name",
      "message": "this is a test comment 1",
      "sentiment": "Negative",
      "reactions": { like: 44, love: 88, care: 120, haha: 310, wow: 54, sad: 12, angry: 5, dislike: 9 },
      "replyCount": 50,
      "replies": []
    }
  ]

  return (
    <div className="w-full flex-1">
      <div className='gap-2  flex items-baseline'>
        <span className='font-bold text-lg'>Comments</span>
        <span className='text-muted-foreground text-sm'>Showing {6} of {'2.3k'}</span>
      </div>
      <div className="w-full">
        {/* <CommentReplyCard />
        <br /> */}

        {comments.map((comment) => (
          <CommentItem key={comment.id} comment={comment} />
        ))}
      </div>
    </div>
  )
}

export default CommentList



const CommentItem = ({ comment }: { comment?: any }) => {
  return (
    <div>
      {/* Current comment */}
      <CommentReplyCard
        id={comment.id}
        message={comment.message}
        reactions={comment.reactions}
        replyCount={comment.replyCount}
        sentiment={comment.sentiment}
        userName={comment.userName}

      />

      {/* Nested replies */}
      {comment.replies.length > 0 && (
        <div className="ml-8 border-l ">
          {comment.replies.map((reply:any) => (
            <CommentItem key={reply.id} comment={reply} />
          ))}
        </div>
      )}
    </div>
  )
}




// interface Reactions {
//   like?: number
//   love?: number
//   care?: number
//   haha?: number
//   wow?: number
//   sad?: number
//   angry?: number
//   dislike?: number
// }



// interface Comment {
//   id: string
//   userName?: string
//   message?: string
//   sentiment?: string
//   reactions?: Reactions
//   replyCount?: number
//   replies: Comment[]
// }

// interface CommentItemProps {
//   comment: Comment
// }
// }