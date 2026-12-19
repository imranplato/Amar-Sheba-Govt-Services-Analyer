// Backend chat: POST /api/ask, with the local reply engine as the safety net.
// Pure (everything is injected), so it is tested without a browser or network.
//
// Request:  { question, service_hint? }   service_hint = the service page the
//           person is on, sent only when it is one of the known ids.
// CSRF:     not sent for this endpoint (csrf: false).
// Fallback: any failure of the call -- 429, 503, a 70 s timeout, a network
//           error, but also any other error status or an unusable reply --
//           is answered by the local engine instead, so the chat never hangs.
import { mapRagAnswer } from "./ragAnswer.js";

export const ASK_TIMEOUT_MS = 70000;

export function createAskAssistant({ source = "local", request, askLocal, serviceIds = [], onFallback }) {
  return async function askAssistant(question, context, memo) {
    if (source !== "backend") return askLocal(question, context, memo);
    const sid = context && context.sid;
    const body = { question };
    if (sid && serviceIds.includes(sid)) body.service_hint = sid;
    try {
      const reply = mapRagAnswer(await request("/api/ask", { method: "POST", body, csrf: false, timeoutMs: ASK_TIMEOUT_MS }));
      if (!reply) throw new Error("empty reply");
      return reply;
    } catch (err) {
      if (onFallback) onFallback(err);
      return askLocal(question, context, memo);
    }
  };
}
