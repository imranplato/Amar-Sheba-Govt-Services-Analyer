// This is the one function ChatBot.jsx calls to get an answer. Right now it
// runs the local demo engine (utils/chatEngine.js), which just matches
// keywords against this site's own guide content -- no real backend, no RAG.
//
// When your Go + RAG backend is ready, replace the body of this function
// with a real request, e.g.:
//
//   const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "";
//
//   export async function askAssistant(question, context, memo) {
//     const res = await fetch(`${BASE_URL}/api/chat`, {
//       method: "POST",
//       headers: { "Content-Type": "application/json" },
//       body: JSON.stringify({
//         question,
//         service: context.sid,   // service the person is currently viewing, or null
//         guide: context.gid,     // guide within that service, or null
//         memo,                   // whatever your backend returned last turn
//       }),
//     });
//     if (!res.ok) throw new Error(`chat request failed: ${res.status}`);
//     return res.json();
//   }
//
// Whatever you return must match the shape utils/chatEngine.js's `answer()`
// produces, since that's what BotMessage.jsx renders:
//   {
//     lang,                 // "bn" | "en" -- which language the reply is in
//     text,                 // main reply text
//     list?,                // optional bullet/numbered list of strings
//     ordered?,             // true -> numbered list, false/omitted -> bullets
//     table?,               // optional { head: [[bn,en],...], rows: [[[bn,en],...],...] }
//     after?,               // optional short follow-up line under the main text
//     sources?,             // optional [{ label, route }] shown as link chips
//     suggestions?,         // optional string[] shown as follow-up chips
//     services?,            // true -> also show the 7-service chip picker
//     memo,                 // your own state, handed back on the next call
//   }
// Keeping that contract means ChatBot.jsx and BotMessage.jsx need no changes
// when you swap this out -- only this file does.
//
// Dev-only RAG test hook: with VITE_USE_RAG=true in .env.local, `npm run dev`
// sends each question to the RAG's POST VITE_RAG_PATH (default /ask) through
// the Vite proxy at /__rag (vite.config.js forwards it to VITE_RAG_API_URL).
// Production builds never take this path (import.meta.env.DEV is false), and
// any RAG failure falls back to the local engine below.
import { answer } from "../utils/chatEngine.js";
import { mapRagResponse } from "../utils/ragAnswer.js";

const USE_RAG = import.meta.env.DEV && import.meta.env.VITE_USE_RAG === "true";
const RAG_PATH = import.meta.env.VITE_RAG_PATH || "/ask";

async function askRag(question, memo) {
  const res = await fetch(`/__rag${RAG_PATH}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
    signal: AbortSignal.timeout(30000),
  });
  if (!res.ok) throw new Error(`RAG request failed: ${res.status}`);
  const reply = mapRagResponse(await res.json(), memo);
  if (!reply) throw new Error("RAG response had no answer");
  return reply;
}

export async function askAssistant(question, context, memo) {
  if (USE_RAG) {
    try {
      return await askRag(question, memo);
    } catch (err) {
      console.warn("[chat] RAG unavailable, using local reply:", err);
      return answer(question, context, memo);
    }
  }
  const delay = 650 + Math.min(question.length * 12, 700);
  return new Promise((resolve) => {
    setTimeout(() => resolve(answer(question, context, memo)), delay);
  });
}
