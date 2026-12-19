// The one place that talks HTTP to the real backend. Every real API call goes
// through `request()`; nothing else in the app calls fetch() for /api.
//
//  - credentials: "include" (the session cookie is httpOnly; we never see it).
//  - JSON bodies, or FormData as-is (the browser sets the multipart header).
//  - Every non-GET request sends X-CSRF-Token, copied from the JS-readable
//    csrf_token cookie. POST /api/ask is the exception: pass { csrf: false }.
//  - Failures become ApiError, never a bare Error:
//      { error: { code, message, fields } }  ->  ApiError(code, message, status, { fields })
//    A reply without that body falls back to a code derived from the status.
//    Network failure -> NETWORK, timeout -> TIMEOUT.
//
// The factory takes its dependencies so tests run it without a browser.
import { ApiError } from "./errors.js";

export const CSRF_COOKIE = "csrf_token";
export const CSRF_HEADER = "X-CSRF-Token";
export const DEFAULT_TIMEOUT_MS = 30000;

// Used only when the body has no { error: { code } }.
const STATUS_CODES = {
  400: "BAD_REQUEST",
  401: "UNAUTHENTICATED",
  403: "FORBIDDEN",
  404: "NOT_FOUND",
  409: "CONFLICT",
  413: "PAYLOAD_TOO_LARGE",
  415: "UNSUPPORTED_MEDIA",
  422: "VALIDATION",
  429: "RATE_LIMITED",
  501: "NOT_IMPLEMENTED",
  503: "SERVICE_UNAVAILABLE",
  504: "TIMEOUT",
};

// Value of the csrf_token cookie in a `document.cookie` style string, or "".
export function readCsrfToken(cookieString) {
  for (const part of String(cookieString || "").split(";")) {
    const i = part.indexOf("=");
    if (i < 0 || part.slice(0, i).trim() !== CSRF_COOKIE) continue;
    const raw = part.slice(i + 1).trim();
    try {
      return decodeURIComponent(raw);
    } catch {
      return raw;
    }
  }
  return "";
}

// Turns a non-2xx response (status + parsed body, or null) into an ApiError.
export function toApiError(status, body) {
  const e = body && typeof body === "object" ? body.error : null;
  if (e && typeof e === "object" && typeof e.code === "string" && e.code) {
    const fields = e.fields && typeof e.fields === "object" ? e.fields : null;
    return new ApiError(e.code, typeof e.message === "string" ? e.message : e.code, status, fields ? { fields } : null);
  }
  const code = STATUS_CODES[status] || (status >= 500 ? "SERVER_ERROR" : "HTTP_ERROR");
  return new ApiError(code, "Request failed (" + status + ")", status);
}

async function readBody(res) {
  if (res.status === 204) return null;
  try {
    const text = await res.text();
    return text ? JSON.parse(text) : null;
  } catch {
    return null; // an empty or non-JSON body
  }
}

export function createRequest({ fetchImpl, getCookie = () => "", baseUrl = "", timeoutMs = DEFAULT_TIMEOUT_MS } = {}) {
  // options: { method = "GET", body (object -> JSON, FormData as-is), csrf = true, timeoutMs, signal }
  return async function request(path, options = {}) {
    const { method = "GET", body, csrf = true, timeoutMs: ms = timeoutMs, signal } = options;
    const verb = String(method).toUpperCase();
    const headers = { Accept: "application/json" };
    const isForm = typeof FormData !== "undefined" && body instanceof FormData;
    let payload;
    if (body !== undefined && body !== null) {
      if (isForm) payload = body;
      else {
        headers["Content-Type"] = "application/json";
        payload = JSON.stringify(body);
      }
    }
    if (verb !== "GET" && csrf) {
      const token = readCsrfToken(getCookie());
      if (token) headers[CSRF_HEADER] = token;
    }

    const ctrl = new AbortController();
    let timedOut = false;
    const timer = setTimeout(() => {
      timedOut = true;
      ctrl.abort();
    }, ms);
    const onCallerAbort = () => ctrl.abort();
    if (signal) {
      if (signal.aborted) ctrl.abort();
      else signal.addEventListener("abort", onCallerAbort, { once: true });
    }

    try {
      let res;
      try {
        res = await fetchImpl(baseUrl + path, { method: verb, headers, body: payload, credentials: "include", signal: ctrl.signal });
        if (!res.ok) throw toApiError(res.status, await readBody(res));
        return await readBody(res);
      } catch (err) {
        if (err instanceof ApiError) throw err;
        if (timedOut) throw new ApiError("TIMEOUT", "The request timed out", 0);
        if (err && err.name === "AbortError") throw new ApiError("ABORTED", "The request was cancelled", 0);
        throw new ApiError("NETWORK", "Could not reach the server", 0);
      }
    } finally {
      clearTimeout(timer);
      if (signal) signal.removeEventListener("abort", onCallerAbort);
    }
  };
}

// The app-wide helper. The globals are read at call time so importing this
// file is safe anywhere.
export const request = (path, options) =>
  createRequest({
    fetchImpl: (...a) => globalThis.fetch(...a),
    getCookie: () => (typeof document !== "undefined" ? document.cookie : ""),
  })(path, options);
