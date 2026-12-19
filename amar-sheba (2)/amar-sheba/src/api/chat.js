// This is the one function ChatBot.jsx calls to get an answer.
//
// VITE_CHAT_SOURCE=local (default): the local demo engine (utils/chatEngine.js)
// answers by matching keywords against this site's own guide content. No
// request is made to the backend.
//
// VITE_CHAT_SOURCE=backend: POST /api/ask (see askBackend.js); the reply is
// mapped by ragAnswer.js. If the call fails (429, 503, 70 s timeout, network
// error, ...) the local engine answers instead.
//
// Either way the result has the shape utils/chatEngine.js's `answer()` returns,
// which is what BotMessage.jsx renders:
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
//     memo,                 // state handed back on the next call
//   }
import { answer } from "../utils/chatEngine.js";
import { SERVICES } from "../data/services.js";
import { request } from "./http.js";
import { createAskAssistant } from "./askBackend.js";

// Local demo engine, with a small simulated typing delay.
function askLocal(question, context, memo) {
  const delay = 650 + Math.min(question.length * 12, 700);
  return new Promise((resolve) => {
    setTimeout(() => resolve(answer(question, context, memo)), delay);
  });
}

export const CHAT_SOURCE = import.meta.env.VITE_CHAT_SOURCE === "backend" ? "backend" : "local";

export const askAssistant = createAskAssistant({
  source: CHAT_SOURCE,
  request,
  askLocal,
  serviceIds: SERVICES.map((s) => s.id),
});
