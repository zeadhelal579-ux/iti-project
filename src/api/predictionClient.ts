import type { LocationsResponse, PredictionRequest, PredictionResponse } from "../types/prediction";

// Empty = same origin (Vite proxy in dev, one domain in production).
const BASE_URL: string = import.meta.env.VITE_API_BASE_URL ?? "";

export class ApiError extends Error {
  status: number;
  constructor(message: string, status = 0) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

/** FastAPI error bodies: {"detail": "text"} or {"detail": [{"loc": [...], "msg": "..."}]}. */
export function extractMessage(body: unknown, status: number): string {
  if (body && typeof body === "object" && "detail" in body) {
    const detail = (body as { detail: unknown }).detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail) && detail.length > 0) {
      const first = detail[0] as { loc?: unknown; msg?: unknown };
      const field = Array.isArray(first.loc) && first.loc.length > 0 ? String(first.loc[first.loc.length - 1]) : "";
      const msg = typeof first.msg === "string" ? first.msg : "invalid value";
      return field ? `${field}: ${msg}` : msg;
    }
  }
  return `Request failed (HTTP ${status})`;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(BASE_URL + path, init);
  } catch {
    throw new ApiError("Can't reach the server. Check your connection and try again.");
  }
  if (!response.ok) {
    let body: unknown = null;
    try {
      body = await response.json();
    } catch {
      /* non-JSON error body */
    }
    throw new ApiError(extractMessage(body, response.status), response.status);
  }
  return (await response.json()) as T;
}

export function predictPrice(data: PredictionRequest): Promise<PredictionResponse> {  // API-03
  return request<PredictionResponse>("/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

export async function fetchLocations(): Promise<string[]> {  // API-02
  const body = await request<LocationsResponse>("/locations");
  return body.locations;
}
