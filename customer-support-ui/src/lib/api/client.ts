export interface FieldError {
  field: string;
  message: string;
}

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number,
    readonly fieldErrors: FieldError[] = [],
  ) {
    super(message);
    this.name = "ApiError";
  }

  get isNotFound() {
    return this.status === 404;
  }
}

interface FastApiValidationItem {
  loc: (string | number)[];
  msg: string;
}

/** Turns FastAPI's `{detail: string}` or 422 `{detail: [{loc, msg}]}` into an ApiError. */
export function toApiError(status: number, body: unknown): ApiError {
  const detail = (body as { detail?: unknown } | null)?.detail;
  if (typeof detail === "string") return new ApiError(detail, status);
  if (Array.isArray(detail)) {
    const fieldErrors = (detail as FastApiValidationItem[]).map((item) => ({
      field: String(item.loc[item.loc.length - 1] ?? ""),
      message: item.msg,
    }));
    return new ApiError(
      fieldErrors[0]?.message ?? "Validation failed",
      status,
      fieldErrors,
    );
  }
  return new ApiError(`Request failed (${status})`, status);
}

const API_BASE = "/api";

export async function apiFetch<T>(
  path: string,
  init?: RequestInit,
): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      ...init,
      headers: { "Content-Type": "application/json", ...init?.headers },
    });
  } catch {
    throw new ApiError("Cannot reach the server. Is the backend running?", 0);
  }
  const body: unknown = await response.json().catch(() => null);
  if (!response.ok) throw toApiError(response.status, body);
  return body as T;
}
