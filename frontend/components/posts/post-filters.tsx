"use client"

import * as React from "react"
import { usePathname, useRouter } from "next/navigation"
import { format, isValid, parse } from "date-fns"
import {
  CalendarChevronsLeftIcon,
  CalendarChevronsRightIcon,
  ListFilterIcon,
  PlusIcon,
  XIcon,
} from "lucide-react"
import { cn } from "cn"

import type { PostFilterParams } from "@/app/features/posts/schemas"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { ButtonGroup } from "@/components/ui/button-group"
import { Calendar } from "@/components/ui/calendar"
import {
  Command,
  CommandEmpty,
  CommandGroup,
  CommandInput,
  CommandItem,
  CommandList,
} from "@/components/ui/command"
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@/components/ui/popover"
import { Separator } from "@/components/ui/separator"

/**
 * Shape of all filter values returned to the parent page.
 * Expand this type (e.g. `PostFilterParams & { sentiment?: string }`) as you add new filter options.
 */
export type PostFilterValues = PostFilterParams

export type FilterKey = keyof PostFilterValues

export interface FilterControlProps<TValue> {
  value: TValue | undefined
  onChange: (value: TValue | undefined) => void
  allValues: PostFilterValues
  close: () => void
}

export interface FilterDefinition<K extends FilterKey = FilterKey> {
  id: K
  label: string
  icon: React.ComponentType<{ className?: string }>
  /** Format the stored value for display inside the filter pill badge. */
  formatValue?: (value: NonNullable<PostFilterValues[K]>) => string
  /** Optional custom width/padding classes for the filter's PopoverContent. */
  popoverClassName?: string
  /** Render the interactive filter UI inside the filter chip's Popover. */
  render: (props: FilterControlProps<PostFilterValues[K]>) => React.ReactNode
}

type StoredFilterDefinition = {
  id: FilterKey
  label: string
  icon: React.ComponentType<{ className?: string }>
  formatValue?: (value: never) => string
  popoverClassName?: string
  render: (props: FilterControlProps<never>) => React.ReactNode
}

function defineFilter<K extends FilterKey>(
  definition: FilterDefinition<K>
): StoredFilterDefinition {
  return definition as unknown as StoredFilterDefinition
}

// Date helpers ("YYYY-MM-DD" <-> local Date without UTC day-shift)

const API_DATE_FORMAT = "yyyy-MM-dd"

function parseDateParam(value?: string): Date | undefined {
  if (!value || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return undefined
  const parsed = parse(value, API_DATE_FORMAT, new Date())
  return isValid(parsed) ? parsed : undefined
}

function formatDateParam(date: Date): string {
  return format(date, API_DATE_FORMAT)
}

function formatDisplayDate(value: string): string {
  const parsed = parseDateParam(value)
  return parsed ? format(parsed, "MMM d, yyyy") : value
}

// Register all available filters in one place

const FILTER_CONFIG = [
  defineFilter({
    id: "from",
    label: "Start Date",
    icon: CalendarChevronsRightIcon,
    formatValue: formatDisplayDate,
    popoverClassName: "w-auto p-0",
    render: (props) => <StartDate {...props} />,
  }),
  defineFilter({
    id: "to",
    label: "End Date",
    icon: CalendarChevronsLeftIcon,
    formatValue: formatDisplayDate,
    popoverClassName: "w-auto p-0",
    render: (props) => <EndDate {...props} />,
  }),
  // Add future filters here easily (dates, selects, inputs, toggles, etc.)
] satisfies StoredFilterDefinition[]

// Main PostFilters component

export interface PostFiltersProps {
  /** Controlled filter values. */
  value?: PostFilterValues
  /** Initial filter values for uncontrolled usage (e.g. from Server Component searchParams). */
  defaultValue?: PostFilterValues
  /** Called whenever any filter value is added, updated, or cleared. */
  onChange?: (filters: PostFilterValues) => void
  /**
   * Sync filter values to URL query params (useful when rendered inside a
   * Next.js Server Component page that reads `searchParams`).
   */
  syncSearchParams?: boolean
  className?: string
}

function cleanFilterValues(values: PostFilterValues): PostFilterValues {
  const next: Record<string, unknown> = {}
  for (const [key, val] of Object.entries(values)) {
    if (val !== undefined && val !== null && val !== "") {
      next[key] = val
    }
  }
  return next as PostFilterValues
}

function getKeysWithValues(values: PostFilterValues): FilterKey[] {
  return FILTER_CONFIG.filter((item) => {
    const val = values[item.id]
    return val !== undefined && val !== null && val !== ""
  }).map((item) => item.id)
}

export function PostFilters({
  value,
  defaultValue,
  onChange,
  syncSearchParams = false,
  className,
}: PostFiltersProps) {
  const router = useRouter()
  const pathname = usePathname()

  const isControlled = value !== undefined
  const [internalValues, setInternalValues] = React.useState<PostFilterValues>(
    () => cleanFilterValues(defaultValue ?? {})
  )
  const currentValues = React.useMemo(
    () => cleanFilterValues(isControlled ? value : internalValues),
    [isControlled, value, internalValues]
  )

  // Track manually added filters (including ones opened before a value is chosen)
  const [pinnedFilterIds, setPinnedFilterIds] = React.useState<FilterKey[]>(
    () => getKeysWithValues(cleanFilterValues(value ?? defaultValue ?? {}))
  )

  // Keep any filter with an active value visible in the bar
  const activeFilterIds = React.useMemo(() => {
    const withValues = getKeysWithValues(currentValues)
    const combined = new Set<FilterKey>([...pinnedFilterIds, ...withValues])
    return FILTER_CONFIG.map((f) => f.id).filter((id) => combined.has(id))
  }, [pinnedFilterIds, currentValues])

  const [addMenuOpen, setAddMenuOpen] = React.useState(false)
  const [openFilterId, setOpenFilterId] = React.useState<FilterKey | null>(null)

  const commitValues = React.useCallback(
    (nextRaw: PostFilterValues) => {
      const next = cleanFilterValues(nextRaw)
      if (!isControlled) {
        setInternalValues(next)
      }
      onChange?.(next)

      if (syncSearchParams && typeof window !== "undefined") {
        const params = new URLSearchParams(window.location.search)
        for (const filter of FILTER_CONFIG) {
          const val = next[filter.id]
          if (val !== undefined && val !== null && String(val) !== "") {
            params.set(filter.id, String(val))
          } else {
            params.delete(filter.id)
          }
        }
        const queryString = params.toString()
        router.replace(queryString ? `${pathname}?${queryString}` : pathname, {
          scroll: false,
        })
      }
    },
    [isControlled, onChange, syncSearchParams, router, pathname]
  )

  const handleFilterChange = React.useCallback(
    <K extends FilterKey>(id: K, nextVal: PostFilterValues[K] | undefined) => {
      const next = { ...currentValues }
      if (nextVal === undefined || nextVal === null || String(nextVal) === "") {
        delete next[id]
      } else {
        next[id] = nextVal
      }
      commitValues(next)
    },
    [currentValues, commitValues]
  )

  const handleAddFilter = (id: FilterKey) => {
    setPinnedFilterIds((prev) => (prev.includes(id) ? prev : [...prev, id]))
    setAddMenuOpen(false)
    setOpenFilterId(id)
  }

  const handleRemoveFilter = (id: FilterKey) => {
    setPinnedFilterIds((prev) => prev.filter((item) => item !== id))
    if (openFilterId === id) {
      setOpenFilterId(null)
    }
    if (currentValues[id] !== undefined) {
      handleFilterChange(id, undefined)
    }
  }

  const handleClearAll = () => {
    setPinnedFilterIds([])
    setOpenFilterId(null)
    commitValues({})
  }

  return (
    <div className={cn("flex flex-wrap items-center gap-2 py-4", className)}>
      {activeFilterIds.map((id) => {
        const filter = FILTER_CONFIG.find((item) => item.id === id)
        if (!filter) return null

        const Icon = filter.icon
        const filterValue = currentValues[filter.id] as never
        const displayValue =
          filterValue !== undefined
            ? filter.formatValue
              ? filter.formatValue(filterValue)
              : String(filterValue)
            : undefined

        return (
          <ButtonGroup key={filter.id}>
            <Popover
              open={openFilterId === filter.id}
              onOpenChange={(isOpen) =>
                setOpenFilterId(isOpen ? filter.id : null)
              }
            >
              <PopoverTrigger
                render={
                  <Button
                    variant="outline"
                    size="sm"
                    className="gap-1.5 font-normal"
                  />
                }
              >
                <Icon className="size-3.5 text-muted-foreground" />
                <span className="font-medium">{filter.label}</span>
                {displayValue ? (
                  <>
                    <Separator
                      orientation="vertical"
                      className="mx-0.5 data-vertical:h-3.5 data-vertical:self-auto"
                    />
                    <Badge
                      variant="secondary"
                      className="h-5 rounded-md px-1.5 font-normal"
                    >
                      {displayValue}
                    </Badge>
                  </>
                ) : (
                  <span className="text-muted-foreground">Select...</span>
                )}
              </PopoverTrigger>
              <PopoverContent
                align="start"
                className={cn("w-72 p-3", filter.popoverClassName)}
              >
                {filter.render({
                  value: filterValue,
                  onChange: (nextVal) => handleFilterChange(filter.id, nextVal),
                  allValues: currentValues,
                  close: () => setOpenFilterId(null),
                })}
              </PopoverContent>
            </Popover>

            <Button
              variant="outline"
              size="icon-sm"
              onClick={() => handleRemoveFilter(filter.id)}
              aria-label={`Remove ${filter.label} filter`}
            >
              <XIcon />
            </Button>
          </ButtonGroup>
        )
      })}

      <Popover open={addMenuOpen} onOpenChange={setAddMenuOpen}>
        <PopoverTrigger
          render={
            <Button
              variant="outline"
              size="sm"
              className="gap-1.5 border-dashed"
            />
          }
        >
          {activeFilterIds.length === 0 ? (
            <>
              <ListFilterIcon className="size-3.5" />
              Filter
            </>
          ) : (
            <>
              <PlusIcon className="size-3.5" />
              Add filter
            </>
          )}
        </PopoverTrigger>
        <PopoverContent align="start" className="w-56 p-0">
          <Command>
            <CommandInput placeholder="Search filters..." />
            <CommandList>
              <CommandEmpty>No filters found.</CommandEmpty>
              <CommandGroup heading="Available filters">
                {FILTER_CONFIG.map((filter) => {
                  const Icon = filter.icon
                  const isActive = activeFilterIds.includes(filter.id)

                  return (
                    <CommandItem
                      key={filter.id}
                      value={filter.label}
                      data-checked={isActive}
                      onSelect={() => handleAddFilter(filter.id)}
                    >
                      <Icon className="size-4 text-muted-foreground" />
                      <span>{filter.label}</span>
                    </CommandItem>
                  )
                })}
              </CommandGroup>
            </CommandList>
          </Command>
        </PopoverContent>
      </Popover>

      {activeFilterIds.length > 0 && (
        <Button variant="destructive" size="sm" onClick={handleClearAll}>
          <XIcon />
          Clear all
        </Button>
      )}
    </div>
  )
}

export default PostFilters

// Individual filter option components

function DateFilterCalendar({
  label,
  value,
  onChange,
  close,
  minDate,
  maxDate,
}: {
  label: string
  value: string | undefined
  onChange: (value: string | undefined) => void
  close: () => void
  minDate?: Date
  maxDate?: Date
}) {
  const selectedDate = parseDateParam(value)

  const disabledMatchers = [
    ...(minDate ? [{ before: minDate }] : []),
    ...(maxDate ? [{ after: maxDate }] : []),
  ]

  return (
    <div className="flex flex-col">
      <div className="flex items-center justify-between border-b px-3 py-2">
        <span className="text-xs font-medium text-muted-foreground">
          {label}
        </span>
        {selectedDate && (
          <Button
            type="button"
            variant="ghost"
            size="xs"
            onClick={() => {
              onChange(undefined)
              close()
            }}
            className="text-muted-foreground hover:text-foreground"
          >
            Reset
          </Button>
        )}
      </div>
      <Calendar
        mode="single"
        selected={selectedDate}
        defaultMonth={selectedDate ?? minDate ?? maxDate}
        captionLayout="dropdown"
        disabled={disabledMatchers.length > 0 ? disabledMatchers : undefined}
        onSelect={(picked) => {
          onChange(picked ? formatDateParam(picked) : undefined)
          close()
        }}
      />
    </div>
  )
}

function StartDate({
  value,
  onChange,
  allValues,
  close,
}: FilterControlProps<string>) {
  return (
    <DateFilterCalendar
      label="Start Date (from)"
      value={value}
      onChange={onChange}
      close={close}
      maxDate={parseDateParam(allValues.to)}
    />
  )
}

function EndDate({
  value,
  onChange,
  allValues,
  close,
}: FilterControlProps<string>) {
  return (
    <DateFilterCalendar
      label="End Date (to)"
      value={value}
      onChange={onChange}
      close={close}
      minDate={parseDateParam(allValues.from)}
    />
  )
}
