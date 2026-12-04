export type ApiErrorCode =
  | "NETWORK_ERROR"
  | "TIMEOUT"
  | "INVALID_RESPONSE"
  | "VALIDATION_ERROR"
  | "POST_NOT_FOUND"
  | "BAD_REQUEST"
  | "SERVICE_UNAVAILABLE"
  | "UNKNOWN_ERROR"
  | (string & {})

export class ApiError extends Error {
  readonly status: number
  readonly code: ApiErrorCode
  readonly details?: unknown

  constructor({
    message,
    status,
    code,
    details,
  }: {
    message: string
    status: number
    code: ApiErrorCode
    details?: unknown
  }) {
    super(message)
    this.name = "ApiError"
    this.status = status
    this.code = code
    this.details = details
  }
}

interface FastApiAppErrorBody {
  error?: {
    code?: string
    message?: string
  }
}
interface FastApiValidationBody {
  detail?: Array<{ loc?: Array<string | number>; msg?: string }> | string
}

export async function parseApiError(res: Response): Promise<ApiError> {
  let rawBody: unknown = null

  try {
    rawBody = await res.json()
  } catch {
    return new ApiError({
      status: res.status,
      code: "UNKNOWN_ERROR",
      message: res.statusText || `Request failed with status ${res.status}`,
    })
  }

  if (typeof rawBody === "object" && rawBody !== null) {
    // Matches backend AppException / ErrorResponseDTO
    const appErr = (rawBody as FastApiAppErrorBody).error
    if (appErr && typeof appErr.message === "string") {
      return new ApiError({
        status: res.status,
        code: appErr.code ?? "UNKNOWN_ERROR",
        message: appErr.message,
      })
    }

    // Matches FastApi / Pydantic 422 validation error
    const detail = (rawBody as FastApiValidationBody).detail
    if (Array.isArray(detail) && detail.length > 0) {
      const firstMsg = detail[0]?.msg ?? "Invalid request parameters"
      return new ApiError({
        status: res.status,
        code: "VALIDATION_ERROR",
        message: firstMsg,
        details: detail,
      })
    }

    if (typeof detail === "string") {
      return new ApiError({
        status: res.status,
        code: "UNKNOWN_ERROR",
        message: detail,
      })
    }
  }

  return new ApiError({
    status: res.status,
    code: "UNKNOWN_ERROR",
    message: `Unexpected errpr (${res.status})`,
    details: rawBody,
  })
}
