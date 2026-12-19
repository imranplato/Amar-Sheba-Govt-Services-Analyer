import { useEffect, useMemo, useState } from "react";
import Icon from "./Icon.jsx";
import Dialog from "./Dialog.jsx";
import ShotImage from "./shot/ShotImage.jsx";
import StepScene, { SceneNote } from "./shot/StepScene.jsx";
import { UI } from "../i18n/strings.js";
import { pick, bnNum, formatDate } from "../utils/lang.js";
import { AUTOPLAY_MS, autoplayState, isRunning, nextIndex, wrapIndex } from "../utils/guideAutoplay.js";
import { stepExtra, stageRatio, fillDate } from "../utils/shotGeometry.js";
import { SCENE_RATIO, stepScene } from "../utils/sceneGeometry.js";

const REDUCED = "(prefers-reduced-motion: reduce)";
const KIND_STRING = { click: "markClick", type: "markType", select: "markSelect", upload: "markUpload", read: "markRead", wait: "markWait" };

// Live "reduce motion" preference: it is read on load AND followed while the page is open.
function useReducedMotion() {
  const [reduced, setReduced] = useState(() => typeof window !== "undefined" && !!window.matchMedia && window.matchMedia(REDUCED).matches);
  useEffect(() => {
    if (!window.matchMedia) return undefined;
    const mq = window.matchMedia(REDUCED);
    const on = () => setReduced(mq.matches);
    on();
    mq.addEventListener("change", on);
    return () => mq.removeEventListener("change", on);
  }, []);
  return reduced;
}

// The numbered instructions for a screenshot that carries its own numbered circles. The circles in the
// picture are part of the image (and stay English); this list says the same in the reader's language.
function Points({ points, lang, lead }) {
  return (
    <div className="ds-gd-points">
      {lead && <p className="ds-gd-points-lead">{lead}</p>}
      <ol className="ds-gd-points-list">
        {points.map((p, i) => (
          <li key={i} className="ds-gd-point">
            <span className={"ds-gd-pt ds-gd-pt--" + p.tone} aria-hidden="true">
              {bnNum(i + 1, lang)}
            </span>
            <span className="ds-gd-pt-text">{pick(p.text, lang)}</span>
          </li>
        ))}
      </ol>
    </div>
  );
}

// "Screenshot from the official portal, captured 5 October 2026. The portal may have changed; ..."
const captureNote = (ex, lang) => fillDate(pick(UI.shotCaption, lang), formatDate(ex.shot.capturedAt, lang));

// Phase 5: the guide walkthrough (it replaces the old slideshow; same stage, same
// controls). The step shown is owned by GuidePage (`index` / `setIndex`) so the
// Steps timeline can follow it.
//
// Autoplay rules (approved; the decisions live in utils/guideAutoplay.js and are tested):
//   - it autoplays on load;
//   - it pauses while the pointer is over the walkthrough or focus is inside it, and while the
//     enlarged screenshot is open;
//   - it stops PERMANENTLY after the first click on an arrow or a dot
//     (`stopped` / `onUserStop`, owned by GuidePage so the "Start with step 1" button can use it too);
//   - it never autoplays while prefers-reduced-motion: reduce is active (checked live).
// The interval is AUTOPLAY_MS, one setInterval.
//
// Each step may carry a real screenshot of the official portal page with the place to act
// highlighted (see docs/GUIDE_SCREENSHOTS_SCHEMA.md). A real screenshot always has priority.
// Without one (or when it fails to load) a step that has a `scene` shows a generated
// illustration of what to do (docs/GUIDE_ILLUSTRATIONS_SCHEMA.md), permanently labelled as an
// illustration; a step with neither shows an honest "Screenshot not added yet" panel with the
// step text. The frame keeps one height for the whole guide and the caption block is as tall as
// the longest caption, so the page below never moves when the walkthrough advances.
// While it is advancing by itself its live region is off (a screen reader is not interrupted
// every few seconds); once it is paused or stopped, step changes are announced politely.
export default function GuideSlideshow({ s, g, lang, index, setIndex, stopped, onUserStop }) {
  const T = (k) => pick(UI[k], lang);
  const slides = g.steps;
  const total = slides.length;
  const [hover, setHover] = useState(false); // pointer over the walkthrough
  const [focused, setFocused] = useState(false); // focus inside it
  const [zoom, setZoom] = useState(false); // the enlarged screenshot is open
  const [failed, setFailed] = useState({}); // "<guide>:<step>" -> the image did not load
  const reduced = useReducedMotion();
  const state = autoplayState({ reduced, stopped, hold: hover || focused || zoom, total });
  const running = isRunning(state);

  const extras = useMemo(() => slides.map(stepExtra), [slides]);
  const scenes = useMemo(() => slides.map(stepScene), [slides]);
  const anyScene = scenes.some(Boolean);
  // 16:10 for a guide whose pictures are all illustrations; otherwise the ratio of its screenshots
  const ratio = useMemo(() => stageRatio(extras.filter(Boolean).map((x) => x.shot)) ?? (anyScene ? SCENE_RATIO : null), [extras, anyScene]);

  useEffect(() => {
    if (!running) return undefined;
    const id = setInterval(() => setIndex((x) => nextIndex(x, total)), AUTOPLAY_MS);
    return () => clearInterval(id);
  }, [running, g.id, total, setIndex]);

  useEffect(() => setZoom(false), [g.id]);

  // Preload the screenshot of the next step so advancing never waits on the network.
  useEffect(() => {
    if (total < 2) return;
    const nx = extras[nextIndex(index, total)];
    if (!nx) return;
    const im = new Image();
    im.decoding = "async";
    im.src = nx.shot.src;
  }, [index, extras, total]);

  // The enlarged view is a portal: React reports pointer and focus events inside it as events
  // inside the walkthrough, and no "pointer left" or "blur" follows once it is gone. So closing it
  // forgets both. If focus returns to the screenshot button, its focus event sets "focused" again.
  const closeZoom = () => {
    setZoom(false);
    setHover(false);
    setFocused(false);
  };

  const jump = (n) => {
    onUserStop();
    setIndex(wrapIndex(n, total));
  };
  const at = slides[index] ? index : 0;
  const cur = slides[at];
  const ex = extras[at];
  const key = `${g.id}:${at}`;
  const bad = !!failed[key];
  const sc = scenes[at];
  const showShot = !!ex && !bad;
  const showScene = !showShot && !!sc; // a screenshot that failed to load falls back to its illustration
  const url = ex && ex.shot.url ? ex.shot.url : g.portal.replace(/^https:\/\//, "");

  return (
    <div
      className="slideshow ds-gd-stage"
      data-autoplay={state}
      onMouseEnter={() => setHover(true)}
      onMouseLeave={() => setHover(false)}
      onFocus={() => setFocused(true)}
      onBlur={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget)) setFocused(false);
      }}
      role="group"
      aria-roledescription="carousel"
      aria-label={pick(g.title, lang)}
    >
      <div className="slide-view ds-gd-slide" aria-live={running ? "off" : "polite"}>
        <div className="slide-shot ds-gd-shot">
          <button type="button" className="slide-arrow left ds-gd-arrow" onClick={() => jump(index - 1)} aria-label={T("prev")}>
            <Icon name="chevL" size={20} />
          </button>
          <div className="shot-inner ds-gd-shot-inner">
            <div className="shot-chrome ds-gd-chrome" aria-hidden="true">
              <span className="ds-gd-chrome-dot" />
              <span className="ds-gd-chrome-dot" />
              <span className="ds-gd-chrome-dot" />
              <span className="shot-url ds-gd-url">{url}</span>
              {/* The enlarge cue sits in the address-bar row, not over the picture, so it can never cover a
                  highlight or a label chip. The picture itself is the real, keyboard-reachable button. */}
              {showShot && (
                <button type="button" className="ds-sc-zoom" tabIndex={-1} aria-hidden="true" onClick={() => setZoom(true)}>
                  <Icon name="zoom" size={16} />
                </button>
              )}
            </div>
            <div className="shot-art ds-gd-art" style={ratio ? { "--ds-gd-ratio": ratio } : undefined}>
              {showShot ? (
                <button
                  key={key}
                  type="button"
                  className="ds-gd-shotbtn"
                  style={{ "--shot-r": ex.shot.width / ex.shot.height }}
                  onClick={() => setZoom(true)}
                  aria-haspopup="dialog"
                  aria-label={`${T("shotEnlarge")}: ${pick(ex.shot.alt, lang)}`}
                >
                  <ShotImage shot={ex.shot} marks={ex.marks} lang={lang} eager={at === 0} onError={() => setFailed((f) => ({ ...f, [key]: true }))} />
                </button>
              ) : showScene ? (
                <button
                  key={key + ":scene"}
                  type="button"
                  className="ds-gd-shotbtn"
                  style={{ "--shot-r": SCENE_RATIO }}
                  onClick={() => setZoom(true)}
                  aria-haspopup="dialog"
                  aria-label={`${T("sceneEnlarge")}: ${pick(cur[0], lang)}`}
                >
                  <StepScene scene={sc} lang={lang} note={false} />
                </button>
              ) : (
                <div className="ds-gd-empty">
                  <Icon name="image" size={28} className="ds-gd-empty-ic" />
                  <p className="ds-gd-empty-title">{bad ? T("shotFailed") : T("shotMissing")}</p>
                  {/* the same text is in the caption below, so it is not read twice */}
                  <p className="ds-gd-empty-text" aria-hidden="true">
                    {pick(cur[1], lang)}
                  </p>
                  {bad && ex.marks.length > 0 && (
                    <ol className="ds-gd-empty-list">
                      {ex.marks.map((m, i) => (
                        <li key={i}>{pick(m.label, lang)}</li>
                      ))}
                    </ol>
                  )}
                </div>
              )}
            </div>
            {/* The illustration label is under the picture, inside the frame. Steps without an illustration keep
                an invisible copy, so the frame has one height for the whole guide. */}
            {anyScene && (
              <SceneNote lang={lang} className={"ds-sc-note--frame" + (showScene ? "" : " is-off")}>
                {/* The enlarge cue sits here, not over the drawing, so it can never cover what is highlighted.
                    The picture itself is the real, keyboard-reachable button; this one is for the pointer. */}
                {/* always present (hidden with the strip when there is no illustration) so the strip's text wraps the same on every step */}
                <button type="button" className="ds-sc-zoom" tabIndex={-1} aria-hidden="true" onClick={() => setZoom(true)}>
                  <Icon name="zoom" size={16} />
                </button>
              </SceneNote>
            )}
          </div>
          <button type="button" className="slide-arrow right ds-gd-arrow" onClick={() => jump(index + 1)} aria-label={T("next")}>
            <Icon name="chevR" size={20} />
          </button>
          <div className="slide-dots ds-gd-dots">
            {slides.map((_, k) => (
              <button key={k} type="button" className={"ds-gd-dotbtn" + (k === index ? " on" : "")} aria-label={`${T("step")} ${bnNum(k + 1, lang)}`} aria-current={k === index} onClick={() => jump(k)} />
            ))}
          </div>
        </div>
        <div className="slide-cap ds-gd-cap">
          <span className="ds-gd-capnum" aria-hidden="true">
            {bnNum(at + 1, lang)}
          </span>
          <div className="ds-gd-cap-main">
            <span className="slide-tag ds-gd-tag">
              {T("step")} {bnNum(at + 1, lang)} / {bnNum(total, lang)}
            </span>
            {/* The visible caption sits in the same grid cell as an invisible copy of EVERY step's caption, so
                the block is always as tall as the longest one: the page below does not move when the walkthrough
                advances. The copies are aria-hidden and visibility:hidden (not read, not selectable). */}
            <div className="ds-gd-cap-stack">
              <div className="ds-gd-cap-live" key={at}>
                <p className="ds-gd-cap-title">{pick(cur[0], lang)}</p>
                <p className="ds-gd-cap-body">{pick(cur[1], lang)}</p>
                {/* the capture note belongs to a real screenshot: not shown under an illustration that replaced one */}
                {ex && !showScene && <p className="ds-gd-cap-date">{captureNote(ex, lang)}</p>}
                {showShot && ex.points.length > 0 && <Points points={ex.points} lang={lang} lead={T("pointsLead")} />}
                {/* The highlights are drawn, not announced: the same actions are listed here as text. */}
                {showShot && ex.marks.length > 0 && (
                  <div className="ds-gd-vh">
                    <p>{T("shotActions")}</p>
                    <ol>
                      {ex.marks.map((m, i) => (
                        <li key={i}>
                          {pick(UI[KIND_STRING[m.kind]] || UI.markClick, lang)}: {pick(m.label, lang)}
                        </li>
                      ))}
                    </ol>
                  </div>
                )}
              </div>
              {slides.map((st, k) => (
                <div key={k} className="ds-gd-cap-sizer" aria-hidden="true">
                  <p className="ds-gd-cap-title">{pick(st[0], lang)}</p>
                  <p className="ds-gd-cap-body">{pick(st[1], lang)}</p>
                  {extras[k] && <p className="ds-gd-cap-date">{captureNote(extras[k], lang)}</p>}
                  {extras[k] && extras[k].points.length > 0 && <Points points={extras[k].points} lang={lang} lead={T("pointsLead")} />}
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
      <Dialog open={zoom && (showShot || showScene)} onClose={closeZoom} title={`${T("step")} ${bnNum(at + 1, lang)}: ${pick(cur[0], lang)}`} lang={lang} className="ds-shot-dlg">
        {showShot && (
          <>
            <div className="ds-shot-scroll" tabIndex={0} role="region" aria-label={T("shotScroll")}>
              <ShotImage shot={ex.shot} marks={ex.marks} lang={lang} large eager />
            </div>
            <p className="ds-shot-dlg-note">{captureNote(ex, lang)}</p>
          </>
        )}
        {showScene && (
          <>
            <div className="ds-shot-scroll" tabIndex={0} role="region" aria-label={T("sceneScroll")}>
              <StepScene scene={sc} lang={lang} url={url} chrome large note={false} />
            </div>
            <SceneNote lang={lang} />
          </>
        )}
      </Dialog>
    </div>
  );
}
