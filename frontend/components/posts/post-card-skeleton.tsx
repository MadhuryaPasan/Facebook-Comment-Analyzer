import { Card, CardContent, CardFooter, CardHeader } from "../ui/card"
import { Skeleton } from "../ui/skeleton"

export function PostCardSkeleton() {
  return (
    <Card
      aria-hidden="true"
      className="mx-auto w-full max-w-sm gap-0 overflow-hidden pt-0 shadow-lg not-dark:bg-gray-300/80"
    >
      <Skeleton className="aspect-video w-full rounded-none" />

      <CardHeader className="px-5 pt-4 pb-0">
        <div className="flex min-h-[2lh] flex-col justify-center gap-2">
          <Skeleton className="h-4 w-full" />
          <Skeleton className="h-4 w-4/5" />
        </div>
      </CardHeader>

      <CardContent className="flex flex-col gap-5 px-5 pt-4">
        <section className="flex flex-col gap-2">
          <div className="flex items-center justify-between">
            <Skeleton className="h-3 w-20" />
            <Skeleton className="h-3 w-8" />
          </div>
          <div className="grid w-full grid-cols-7 gap-1 rounded-xl bg-muted/40 p-1">
            {Array.from({ length: 7 }).map((_, i) => (
              <div
                key={i}
                className="flex min-w-0 flex-col items-center gap-1 rounded-lg px-0 py-2"
              >
                <Skeleton className="size-[1.125rem] rounded-full" />
                <Skeleton className="h-3 w-5" />
              </div>
            ))}
          </div>
        </section>

        <div className="flex w-full gap-3">
          <div className="flex flex-1 items-center gap-3 rounded-xl border bg-muted/30 px-3.5 py-2.5">
            <Skeleton className="size-5 shrink-0 rounded-full" />
            <div className="flex flex-col gap-1.5">
              <Skeleton className="h-5 w-10" />
              <Skeleton className="h-3 w-14" />
            </div>
          </div>
          <div className="flex flex-1 items-center gap-3 rounded-xl border bg-muted/30 px-3.5 py-2.5">
            <Skeleton className="size-5 shrink-0 rounded-full" />
            <div className="flex flex-col gap-1.5">
              <Skeleton className="h-5 w-10" />
              <Skeleton className="h-3 w-12" />
            </div>
          </div>
        </div>

        <section className="flex flex-col gap-3">
          <Skeleton className="h-3 w-32" />
          <Skeleton className="h-2.5 w-full rounded-full" />

          <div className="flex w-full items-stretch justify-between gap-1">
            {Array.from({ length: 3 }).map((_, i) => (
              <div
                key={i}
                className="flex min-w-0 flex-1 flex-col items-start gap-1.5 px-2 py-2"
              >
                <div className="flex items-center gap-1.5">
                  <Skeleton className="size-2 rounded-full" />
                  <Skeleton className="h-3 w-12" />
                </div>
                <Skeleton className="h-4 w-9" />
                <Skeleton className="h-3 w-8" />
              </div>
            ))}
          </div>
        </section>
      </CardContent>

      <CardFooter className="px-5 pt-5 pb-5">
        <Skeleton className="h-11 w-full rounded-md" />
      </CardFooter>
    </Card>
  )
}
