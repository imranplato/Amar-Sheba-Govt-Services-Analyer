import { Fragment, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import Icon from "../Icon.jsx";
import { UI } from "../../i18n/strings.js";
import { pick, bnNum } from "../../utils/lang.js";
import { CHROME_PCT, KIND_VERB_KEY, SCENE_RATIO, sceneLayout } from "../../utils/sceneGeometry.js";

// A generated illustration of what the user does in a guide step that has no real screenshot
// (docs/GUIDE_ILLUSTRATIONS_SCHEMA.md). It is a calm wireframe, never a copy of a portal: neutral
// shapes in the site's own colours, only the words the step's own text already contains, grey
// bars where a form would hold a value. The element to act on has a brass outline and a label
// chip; the rest is dimmed by about 35 %, never hidden.
//
// Two layers, like the screenshot highlights (MarkOverlay):
//   - an SVG in a 160 x 100 space (the 16:10 box) draws the shapes. Its strokes do not scale
//     (vector-effect: non-scaling-stroke), so the lines look the same at every size;
//   - the words are HTML positioned in percent of the same box, with a font size that never goes
//     under 14px (an SVG <text> would shrink with the drawing: at 320px wide a 16:10 box is only
//     ~262px, so any size that is readable there is huge on a desktop).
// The drawing is aria-hidden: the step's title and sentence in the caption are the accessible
// content. The label that says it is an illustration is part of this component and always drawn
// with it (`note`); data cannot switch it off.
//
// It fills the width it is given and keeps 16:10, so nothing around it moves.

const KIND_ICON = { click: "pointer", type: "keyboard", select: "listCheck", upload: "upload", read: "eye", wait: "clock", office: "building" };
const KIND_STRING = KIND_VERB_KEY;

const VB_W = 160; // 16:10 -> 160 x 100
const VB_H = 100;
const X = (pct) => (pct / 100) * VB_W;

const rectPath = (x, y, w, h) => `M${x} ${y}h${w}v${h}h${-w}Z`;

// The permanent "this is an illustration" label.
export function SceneNote({ lang, className = "", children }) {
  return (
    <p className={"ds-sc-note" + (className ? " " + className : "")} aria-hidden="true">
      <Icon name="info" size={14} />
      <span className="ds-sc-note-text">{pick(UI.sceneNote, lang)}</span>
      {children}
    </p>
  );
}

// One element's shapes (SVG) and its words (HTML). `it` is in percent of the box.
function shapes(it, mode) {
  const x = X(it.x);
  const y = it.y;
  const w = X(it.w);
  const h = it.h;
  const r = Math.min(2.2, h / 3);
  const svg = [];
  let words = null; // { x, y, w, h, align } in percent of the box

  switch (it.type) {
    case "bar":
      svg.push(<rect key="b" className="ds-sc-fill" x={x} y={y} width={w} height={h} rx={Math.min(1.6, h / 2)} />);
      break;
    case "text": {
      const lh = Math.min(2.6, h / 3.4);
      [[1, 0], [0.88, 0.5], [0.58, 1]].forEach(([k, f], n) => svg.push(<rect key={n} className="ds-sc-soft" x={x} y={y + f * (h - lh)} width={w * k} height={lh} rx={lh / 2} />));
      break;
    }
    case "field":
    case "select": {
      // roomy: the label on a line of its own, above an empty box with a grey bar where a value goes.
      // compact (a phone, 5 rows in ~150px): the label sits inside the box, so it has the whole width.
      const stacked = mode === "roomy";
      const by = stacked ? y + h * 0.44 : y;
      const bh = stacked ? h * 0.56 : h;
      svg.push(<rect key="box" className="ds-sc-line ds-sc-input" x={x} y={by} width={w} height={bh} rx={r} />);
      if (stacked) svg.push(<rect key="ph" className="ds-sc-soft" x={x + 2.4} y={by + bh / 2 - Math.min(1.5, bh * 0.14)} width={w * (it.type === "select" ? 0.46 : 0.58)} height={Math.min(3, bh * 0.28)} rx={1.2} />);
      else if (it.type === "field") svg.push(<path key="caret" className="ds-sc-line ds-sc-icon" d={`M${x + w - 3} ${y + h * 0.3}V${y + h * 0.7}`} />);
      if (it.type === "select") {
        const cx = x + w - 4.2;
        const cy = by + bh / 2;
        svg.push(<path key="chev" className="ds-sc-line ds-sc-chev" d={`M${cx - 1.6} ${cy - 0.7}L${cx} ${cy + 1}L${cx + 1.6} ${cy - 0.7}`} />);
      }
      words = stacked ? { x: it.x, y: it.y, w: it.w, h: it.h * 0.4, align: "start" } : { x: it.x, y: it.y, w: it.w * (it.type === "select" ? 0.88 : 0.95), h: it.h, align: "start", inbox: true };
      break;
    }
    case "button":
      svg.push(<rect key="btn" className="ds-sc-line ds-sc-btn" x={x} y={y} width={w} height={h} rx={r} />);
      words = { x: it.x, y: it.y, w: it.w, h: it.h, align: "center" };
      break;
    case "upload": {
      svg.push(<rect key="up" className="ds-sc-line ds-sc-dash" x={x} y={y} width={w} height={h} rx={r} />);
      const s = Math.min(h * 0.5, 5);
      const cx = x + 3.2 + s / 2;
      const cy = y + h / 2;
      svg.push(<path key="arr" className="ds-sc-line ds-sc-icon" d={`M${cx} ${cy + s / 2}V${cy - s / 2}M${cx - s / 3} ${cy - s / 6}L${cx} ${cy - s / 2}L${cx + s / 3} ${cy - s / 6}`} />);
      const off = ((3.2 + s + 2.2) / VB_W) * 100;
      words = { x: it.x + off, y: it.y, w: it.w - off - 1.5, h: it.h, align: "start" };
      break;
    }
    case "checkbox": {
      const s = Math.min(h * 0.62, 5);
      svg.push(<rect key="cb" className="ds-sc-line ds-sc-input" x={x} y={y + (h - s) / 2} width={s} height={s} rx={0.9} />);
      const off = ((s + 2.2) / VB_W) * 100;
      words = { x: it.x + off, y: it.y, w: it.w - off, h: it.h, align: "start" };
      break;
    }
    case "notice": {
      svg.push(<rect key="n" className="ds-sc-line ds-sc-notice" x={x} y={y} width={w} height={h} rx={r} />);
      svg.push(<rect key="ns" className="ds-sc-accent" x={x} y={y} width={1.4} height={h} />);
      words = { x: it.x + 3, y: it.y, w: it.w - 3.5, h: it.h, align: "start" };
      break;
    }
    case "wait": {
      const th = Math.min(3.4, h * 0.5);
      const ty = y + (h - th) / 2;
      svg.push(<rect key="tr" className="ds-sc-soft" x={x} y={ty} width={w} height={th} rx={th / 2} />);
      svg.push(<rect key="fl" className="ds-sc-fill" x={x} y={ty} width={w * 0.38} height={th} rx={th / 2} />);
      break;
    }
    case "office": {
      const bh = h;
      const bw = Math.min(w * 0.7, bh * 1.1);
      const bx = x + (w - bw) / 2;
      svg.push(<path key="bd" className="ds-sc-line ds-sc-icon" d={`M${bx} ${y + bh}V${y + bh * 0.2}L${bx + bw / 2} ${y}L${bx + bw} ${y + bh * 0.2}V${y + bh}ZM${bx - 1.4} ${y + bh}H${bx + bw + 1.4}`} />);
      svg.push(<rect key="dr" className="ds-sc-soft" x={bx + bw / 2 - bw * 0.09} y={y + bh * 0.62} width={bw * 0.18} height={bh * 0.38} rx={0.4} />);
      [0.22, 0.62].forEach((f, n) => [0.34, 0.5].forEach((g, m) => svg.push(<rect key={`w${n}${m}`} className="ds-sc-soft" x={bx + bw * f - bw * 0.07} y={y + bh * g - bh * 0.05} width={bw * 0.14} height={bh * 0.12} rx={0.3} />)));
      break;
    }
    default:
      break;
  }
  return { svg, words };
}

// large: the enlarged view; chrome: draw its own window (dots + address bar); url: the
// address shown in it; note: also draw the "this is an illustration" label under the drawing.
export default function StepScene({ scene, lang, url, chrome = false, large = false, note = true }) {
  const ref = useRef(null);
  const [size, setSize] = useState({ w: 0, h: 0 });
  // chips measured to wrap although the layout gave them one line (a font that is wider than the
  // estimate): they get the taller two-line row, so a chip never overlaps its neighbour
  const [forced, setForced] = useState(() => new Set());
  useEffect(() => setForced(new Set()), [scene]);
  useLayoutEffect(() => {
    const el = ref.current;
    if (!el) return undefined;
    const set = () => {
      const r = el.getBoundingClientRect();
      setSize((o) => (o.w === r.width && o.h === r.height ? o : { w: r.width, h: r.height }));
    };
    set();
    if (typeof ResizeObserver === "undefined") return undefined;
    const ro = new ResizeObserver(set);
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  const top = chrome ? CHROME_PCT : 0;
  const lay = useMemo(() => (size.h > 0 && scene ? sceneLayout(scene.elements, { width: size.w, height: size.h, top, kind: scene.kind, forced }) : null), [scene, size, top, forced]);
  useLayoutEffect(() => {
    const el = ref.current;
    if (!el || !lay) return;
    const more = [];
    el.querySelectorAll(".ds-sc-chipslot").forEach((slot) => {
      const chip = slot.firstElementChild;
      if (chip && Number(slot.dataset.lines) < 2 && chip.getBoundingClientRect().height > slot.getBoundingClientRect().height + 1) more.push(Number(slot.dataset.i));
    });
    if (more.length) setForced((o) => new Set([...o, ...more]));
  }, [lay]);
  const parts = useMemo(() => (lay ? lay.items.map((it) => shapes(it, lay.mode)) : []), [lay]);
  const focused = lay ? lay.items.filter((it) => it.focus) : [];
  const many = focused.length > 1;
  const kind = scene ? scene.kind : "read";

  return (
    <>
      <span className={"ds-sc" + (large ? " is-large" : "")} ref={ref} aria-hidden="true" style={{ "--shot-r": SCENE_RATIO }} data-kind={kind} data-mode={lay ? lay.mode : undefined}>
        {lay && (
          <>
            <svg className="ds-sc-svg" viewBox={`0 0 ${VB_W} ${VB_H}`} preserveAspectRatio="none" focusable="false">
              {chrome && (
                <>
                  <rect className="ds-sc-bar-top" x="0" y="0" width={VB_W} height={CHROME_PCT} />
                  {[4, 8, 12].map((cx) => (
                    <circle key={cx} className="ds-sc-dot" cx={cx} cy={CHROME_PCT / 2} r="1.3" />
                  ))}
                  {url && <rect className="ds-sc-url" x="15" y={CHROME_PCT * 0.18} width="143" height={CHROME_PCT * 0.64} rx={CHROME_PCT * 0.32} />}
                </>
              )}
              {parts.map((p, k) => (
                <Fragment key={k}>{p.svg}</Fragment>
              ))}
            </svg>
            {chrome && url && (
              <span className="ds-sc-addr" dir="ltr" style={{ left: `${(16 / VB_W) * 100}%`, top: 0, height: `${CHROME_PCT}%`, width: `${(141 / VB_W) * 100}%` }}>
                <span>{url}</span>
              </span>
            )}
            {lay.items.map((it, k) => {
              const { words } = parts[k];
              if (!words || !it.label) return null;
              return (
                <span key={it.i} className={"ds-sc-words" + (words.align === "center" ? " is-center" : "") + (words.inbox ? " is-inbox" : "")} style={{ left: `${words.x}%`, top: `${words.y}%`, width: `${words.w}%`, height: `${words.h}%` }}>
                  <span>{pick(it.label, lang)}</span>
                </span>
              );
            })}
            {focused.length > 0 && (
              <span className="ds-mk ds-sc-hl">
                <svg className="ds-mk-svg" viewBox={`0 0 ${VB_W} ${VB_H}`} preserveAspectRatio="none" focusable="false">
                  <path className="ds-mk-dim" fillRule="evenodd" d={`M0 ${top}H${VB_W}V${VB_H}H0Z ` + focused.map((it) => rectPath(X(it.x) - 1.4, it.y - 1.4, X(it.w) + 2.8, it.h + 2.8)).join(" ")} />
                  {focused.map((it) => (
                    <rect key={"h" + it.i} className="ds-mk-halo" x={X(it.x) - 1.4} y={it.y - 1.4} width={X(it.w) + 2.8} height={it.h + 2.8} rx="2.4" ry="2.4" />
                  ))}
                  {focused.map((it) => (
                    <rect key={"r" + it.i} className="ds-mk-ring" x={X(it.x) - 1.4} y={it.y - 1.4} width={X(it.w) + 2.8} height={it.h + 2.8} rx="2.4" ry="2.4" />
                  ))}
                </svg>
                {many &&
                  focused.map((it, n) => (
                    <span key={"n" + it.i} className="ds-mk-badge" style={{ left: `clamp(0px, calc(${it.x}% - 10px), calc(100% - 26px))`, top: `clamp(0px, calc(${it.y}% - 10px), calc(100% - 26px))` }}>
                      {bnNum(n + 1, lang)}
                    </span>
                  ))}
                {lay.chips.map((c) => {
                  const it = lay.items[c.i];
                  const side = c.align === "end" ? { right: `${100 - it.x - it.w}%` } : { left: `${c.x}%` };
                  return (
                    <span key={"c" + c.i} className="ds-sc-chipslot" data-i={c.i} data-lines={c.lines} style={{ ...side, top: `${c.y}%`, height: `${c.h}%`, maxWidth: `${c.maxPct}%` }}>
                      <span className="ds-mk-chip ds-sc-chip" data-kind={kind}>
                        <Icon name={KIND_ICON[kind] || "pointer"} size={16} />
                        <span className="ds-mk-text">
                          <b>{pick(UI[KIND_STRING[kind]] || UI.markClick, lang)}:</b> {pick(it.label, lang)}
                        </span>
                      </span>
                    </span>
                  );
                })}
              </span>
            )}
          </>
        )}
      </span>
      {note && <SceneNote lang={lang} />}
    </>
  );
}
