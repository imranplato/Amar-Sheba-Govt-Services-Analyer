import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { createVoiceInput, isVoiceSupported, mergeTranscript, VOICE_STATES } from "../utils/voiceInput.js";

// Connects the voice module to a text box. The transcript is written into the
// box (after whatever was already typed) and is never submitted from here: the
// person edits it and presses send themselves.
//
//   supported   false -> render no voice controls at all
//   status      a VOICE_STATES value
//   listening   status === "listening"
//   vlang       "bn" | "en": the speaking language. It follows the site's
//               language until the person picks one with chooseLang
//   toggle()    start listening, or stop (keeping what was heard)
//   cancel(silent)  stop and discard anything still in flight; silent also
//                   clears the status message
export default function useVoiceInput({ lang, input, setInput }) {
  const supported = useMemo(() => isVoiceSupported(), []);
  const [override, setOverride] = useState(null);
  const vlang = override || lang;
  const [status, setStatus] = useState(VOICE_STATES.idle);
  const engine = useRef(null);
  const base = useRef("");
  const latest = useRef({ input, vlang });
  latest.current = { input, vlang };

  // The site language changing resets the speaking language to follow it.
  useEffect(() => setOverride(null), [lang]);

  const get = useCallback(() => {
    if (!engine.current) {
      engine.current = createVoiceInput({
        lang: latest.current.vlang,
        onState: setStatus,
        onTranscript: ({ text }) => setInput(mergeTranscript(base.current, text)),
      });
    }
    return engine.current;
  }, [setInput]);

  useEffect(
    () => () => {
      if (engine.current) engine.current.destroy();
      engine.current = null;
    },
    []
  );

  const listening = status === VOICE_STATES.listening;

  const toggle = useCallback(() => {
    if (!supported) return;
    const e = get();
    if (listening) return e.stop();
    base.current = latest.current.input;
    e.setLang(latest.current.vlang);
    e.start();
  }, [supported, get, listening]);

  const chooseLang = useCallback(
    (l) => {
      setOverride(l);
      if (!engine.current) return;
      engine.current.setLang(l);
      // The engine's language is fixed per session: end this one, keep what was heard.
      if (listening) engine.current.stop();
    },
    [listening]
  );

  const cancel = useCallback((silent = false) => {
    if (engine.current) engine.current.cancel();
    if (silent) setStatus(VOICE_STATES.idle);
  }, []);

  return { supported, status, listening, vlang, toggle, chooseLang, cancel };
}
