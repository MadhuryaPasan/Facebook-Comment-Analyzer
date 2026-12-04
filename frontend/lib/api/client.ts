import "server-only"
import { type ZodType } from "zod"
import { ApiError, parseApiError } from "./errors"

export type Result<T> = { ok: true; data: T } | { ok: false; error: ApiError }

export interface ApiFetchOptions<T> {
  schema: ZodType<T>
  query?: Record<string, string | number | boolean | undefined | null>
  timeoutMs?: number
  cache?: RequestCache
  next?: NextFetchRequestConfig
  headers?: HeadersInit
}

function getBaseUrl(): string {
  const url = process.env.API_BASE_URL ?? "http://localhost:8000/api/v1"
  return url.replace(/\/+$/, "")
}

function buildUrl(
  path: string,
  query?: ApiFetchOptions<unknown>["query"]
): string {
  const normalizedPath = path.startsWith("/") ? path : `/${path}`
  const url = new URL(`${getBaseUrl()}${normalizedPath}`)

  if (query) {
    for (const [key, value] of Object.entries(query)) {
      if (value !== undefined && value !== null && value !== "") {
        url.searchParams.set(key, String(value))
      }
    }
  }
  return url.toString()
}

export async function apiFetch<T>(
  path: string,
  options: ApiFetchOptions<T>
): Promise<Result<T>> {
  const {
    schema,
    query,
    timeoutMs = 10_000,
    cache = "no-store",
    next,
    headers,
  } = options

  const url = buildUrl(path, query)
  let response: Response
  try {
    response = await fetch(url, {
      method: "GET",
      headers: {
        Accept: "application/json",
        ...headers,
      },
      cache: next ? undefined : cache,
      next,
      signal: AbortSignal.timeout(timeoutMs),
    })
  } catch (err) {
    if (err instanceof DOMException && err.name === "TimeoutError") {
      return {
        ok: false,
        error: new ApiError({
          status: 504,
          code: "TIMEOUT",
          message: "The backend server took too long to respond.",
        }),
      }
    }
    return {
      ok: false,
      error: new ApiError({
        status: 503,
        code: "NETWORK_ERROR",
        message:
          "Unable to reach the backend API. Ensure FastAPI is running on port 8000.",
        details: err,
      }),
    }
  }
  if (!response.ok) {
    const apiError = await parseApiError(response)
    return { ok: false, error: apiError }
  }

  let json: unknown
  try {
    json = await response.json()
  } catch (err) {
    return {
      ok: false,
      error: new ApiError({
        status: response.status,
        code: "INVALID_RESPONSE",
        message: "Backend returned malformed JSON.",
        details: err,
      }),
    }
  }
  const parsed = schema.safeParse(json)
  if (!parsed.success) {
    return {
      ok: false,
      error: new ApiError({
        status: 502,
        code: "INVALID_RESPONSE",
        message: "Backend response did not match the expected schema.",
        details: parsed.error.flatten(),
      }),
    }
  }
  return { ok: true, data: parsed.data }
}
