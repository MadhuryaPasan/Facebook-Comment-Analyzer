export interface MetaPostResponse {
    id: string
    message?: string
    created_time?: string
    full_picture?: string
    is_hidden?: boolean

    shares?: {
        count?: number
    }

    comments?: {
        summary?: {
            total_count?: number
        }
    }

    like?: {
        summary?: {
            total_count?: number
        }
    }

    love?: {
        summary?: {
            total_count?: number
        }
    }

    care?: {
        summary?: {
            total_count?: number
        }
    }

    haha?: {
        summary?: {
            total_count?: number
        }
    }

    wow?: {
        summary?: {
            total_count?: number
        }
    }

    sad?: {
        summary?: {
            total_count?: number
        }
    }

    angry?: {
        summary?: {
            total_count?: number
        }
    }

    attachments?: {
        data?: Array<{
            url?: string
            media_type?: string
            media?: {
                image?: {
                    src?: string
                }
            }
        }>
    }
}

export interface MetaPostsResponse {
    data: MetaPostResponse[]

    paging?: {
        next?: string
        cursors?: {
            before?: string
            after?: string
        }
    }
}