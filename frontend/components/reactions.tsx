import React from 'react'
import { ToggleGroup, ToggleGroupItem } from './ui/toggle-group'
import { Tooltip, TooltipContent, TooltipTrigger } from './ui/tooltip'


export interface ReactionMetaItem {
    key: string
    label: string
    icon: string
}

const DEFAULT_REACTION_META = [
    { key: "like", label: "Like", icon: "👍" },
    { key: "love", label: "Love", icon: "❤️" },
    { key: "care", label: "Care", icon: "🤗" },
    { key: "haha", label: "Haha", icon: "😂" },
    { key: "wow", label: "Wow", icon: "😮" },
    { key: "sad", label: "Sad", icon: "😢" },
    { key: "angry", label: "Angry", icon: "😡" },
] as const

export type ReactionKey = (typeof DEFAULT_REACTION_META)[number]["key"] | (string & {})
export type ReactionCounts = Partial<Record<ReactionKey, number>>

interface ReactionsCardProps {
    reactionMeta?: readonly ReactionMetaItem[]
    reactions?: ReactionCounts
}

const ReactionsCard = ({
    reactionMeta = DEFAULT_REACTION_META,
    reactions = { like: 0, love: 0, care: 0, haha: 0, wow: 0, sad: 0, angry: 0 },
}: ReactionsCardProps) => {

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
    return (
        <ToggleGroup
            aria-label="Reactions"
            style={{ gridTemplateColumns: `repeat(${reactionMeta.length}, minmax(0, 1fr))` }}
            className="grid w-full gap-1 rounded-xl bg-muted/40 p-1"
        >
            {reactionMeta.map((reaction) => {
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
        </ToggleGroup>
    )
}

export default ReactionsCard