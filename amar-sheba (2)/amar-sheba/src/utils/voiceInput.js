// Voice input for the chat, behind one small interface so a server-based
// transcriber can replace it later without touching the UI.
//
// Contract (what a replacement must provide):
//
//   isVoiceSupported(win?)            -> boolean
//   createVoiceInput({ lang, onTranscript, onState, win? }) -> {
//     start()         begin listening (no-op if already listening)
//     stop()          stop listening; a last result may still arrive
//     cancel()        stop listening and drop anything still in flight
//     setLang(lang)   "bn" | "en"; takes effect on the next start()
//     destroy()       cancel and release everything; the object is dead after
//   }
//
//   onTranscript({ text, final })   text is the WHOLE transcript of this
//                                   listening session so far (not a delta);
//                                   final is true once the engine has settled it
//   onState(state)                  one of VOICE_STATES
//
// This implementation uses the browser's SpeechRecognition. It never stores or
// logs audio or transcripts: the text only travels through onTranscript.
// (Note: Chromium-based browsers send the audio to the browser vendor's speech
// service to transcribe it; this module has no control over that.)

export const VOICE_STATES = {
  idle: "idle",
  listening: "listening",
  stopped: "stopped",
  denied: "denied", // microphone permission refused / blocked
  noSpeech: "noSpeech", // listened, heard nothing
  error: "error", // anything else
};

const LANGS = { bn: "bn-BD", en: "en-US" };

// "bn" -> "bn-BD"; anything else -> "en-US".
export function recognitionLang(lang) {
  return lang === "bn" ? LANGS.bn : LANGS.en;
}

// The browser's constructor, standard name first, then the WebKit-prefixed one.
function getCtor(win) {
  if (!win) return null;
  return win.SpeechRecognition || win.webkitSpeechRecognition || null;
}

export function isVoiceSupported(win = typeof window === "undefined" ? undefined : window) {
  return typeof getCtor(win) === "function";
}

// SpeechRecognition error code -> our state. "aborted" is not a failure (we
// asked for it), so it maps to null.
export function stateForError(code) {
  switch (code) {
    case "not-allowed":
    case "service-not-allowed":
      return VOICE_STATES.denied;
    case "no-speech":
      return VOICE_STATES.noSpeech;
    case "aborted":
      return null;
    default:
      return VOICE_STATES.error; // audio-capture, network, language-not-supported, ...
  }
}

// Puts the spoken text after what was already in the box, with one space
// between them. An empty transcript leaves the base as it was.
export function mergeTranscript(base, text) {
  const t = (text || "").trim();
  const b = base || "";
  if (!t) return b;
  if (!b || /\s$/.test(b)) return b + t;
  return b + " " + t;
}

export function createVoiceInput({ lang = "en", onTranscript, onState, win = typeof window === "undefined" ? undefined : window } = {}) {
  const Ctor = getCtor(win);
  let current = lang;
  let rec = null; // the active SpeechRecognition, or null
  let state = VOICE_STATES.idle;
  let gotResult = false;
  let stopRequested = false;
  let dead = false;

  const setState = (s) => {
    if (s === state) return;
    state = s;
    if (onState) onState(s);
  };

  // Detach every handler so late events from a finished or cancelled session
  // can never reach the UI.
  const release = () => {
    if (!rec) return;
    rec.onstart = rec.onresult = rec.onerror = rec.onend = null;
    rec = null;
  };

  function start() {
    if (dead || rec) return;
    if (typeof Ctor !== "function") return setState(VOICE_STATES.error);
    gotResult = false;
    stopRequested = false;
    let r;
    try {
      r = new Ctor();
      r.lang = recognitionLang(current);
      r.interimResults = true;
      r.continuous = false;
      r.maxAlternatives = 1;
    } catch {
      return setState(VOICE_STATES.error);
    }
    rec = r;
    r.onstart = () => setState(VOICE_STATES.listening);
    r.onresult = (e) => {
      gotResult = true;
      let text = "";
      let final = true;
      for (let i = 0; i < e.results.length; i++) {
        const res = e.results[i];
        text += (res[0] && res[0].transcript) || "";
        if (!res.isFinal) final = false;
      }
      if (onTranscript) onTranscript({ text: text.trim(), final });
    };
    r.onerror = (e) => {
      const s = stateForError(e && e.error);
      if (s) setState(s);
    };
    r.onend = () => {
      release();
      if (state === VOICE_STATES.listening) {
        // It ended by itself. Silence with nothing heard is "no speech";
        // otherwise it simply stopped.
        setState(!gotResult && !stopRequested ? VOICE_STATES.noSpeech : VOICE_STATES.stopped);
      }
    };
    // Show "listening" straight away; some browsers fire onstart late, and a
    // refusal arrives as an error event that replaces this.
    setState(VOICE_STATES.listening);
    try {
      r.start();
    } catch {
      release();
      setState(VOICE_STATES.error);
    }
  }

  function stop() {
    if (!rec) return;
    stopRequested = true;
    try {
      rec.stop();
    } catch {
      release();
      setState(VOICE_STATES.stopped);
    }
  }

  function cancel() {
    if (!rec) return;
    const r = rec;
    release();
    try {
      r.abort();
    } catch {
      /* already over */
    }
    if (state === VOICE_STATES.listening) setState(VOICE_STATES.stopped);
  }

  function destroy() {
    dead = true;
    onTranscript = onState = null; // nothing reaches the UI after this
    cancel();
  }

  return {
    start,
    stop,
    cancel,
    destroy,
    setLang(l) {
      current = l === "bn" ? "bn" : "en";
    },
  };
}
