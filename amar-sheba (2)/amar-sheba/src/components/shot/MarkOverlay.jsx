import { Fragment, useLayoutEffect, useRef, useState } from "react";
import Icon from "../Icon.jsx";
import { pick, bnNum } from "../../utils/lang.js";
import { chipPlacement, separateChips } from "../../utils/shotGeometry.js";

// The highlights drawn over a portal screenshot. It is shared by the guide walkthrough, its
// enlarged view and (later) the annotator, so what an editor previews is what a citizen sees.
//
// It must be placed inside an element that has exactly the image's own aspect ratio (see
// ShotImage): marks are percentages of that element, so they stay on the right pixels at
// every size. Everything here is decorative to assistive technology (aria-hidden); the same
// action is always available as text in the guide's caption.
//
// Outline: an SVG in the IMAGE's pixel space (viewBox = width x height) with a constant-width
// stroke (vector-effect: non-scaling-stroke), drawn twice (a dark halo under a brass line)
// so it reads on both light and dark portal pages. Spotlight: the rest of the image is dimmed
// by about 35 %, never hidden. Label chips and number badges are HTML with solid backgrounds
// so their contrast does not depend on the screenshot.

const KIND_ICON = { click: "pointer", type: "keyboard", select: "listCheck", upload: "upload", read: "eye", wait: "clock" };

// Must equal the badge size in ds-shot.css.
const BADGE_PX = 26;

const rectPath = (x, y, w, h) => `M${x} ${y}h${w}v${h}h${-w}Z`;

function chipStyle(m, p) {
  const gap = 8;
  const st = {};
  const inside = p.side === "inside";
  st.maxWidth = inside ? `calc(${p.maxPct}% - ${gap}px)` : `${p.maxPct}%`;
  const hx = inside ? ` + ${gap}px` : "";
  if (p.align === "start") st.left = inside ? `calc(${m.x}%${hx})` : `${m.x}%`;
  else st.right = inside ? `calc(${100 - m.x - m.w}%${hx})` : `${100 - m.x - m.w}%`;
  if (p.side === "below") st.top = `calc(${m.y + m.h}% + ${gap}px)`;
  else if (p.side === "above") st.bottom = `calc(${100 - m.y}% + ${gap}px)`;
  else st.top = `calc(${m.y}% + ${gap}px)`;
  return st;
}

export default function MarkOverlay({ marks, width, height, lang, spotlight = true }) {
  const ref = useRef(null);
  const count = marks ? marks.length : 0;
  // positions (px of the image box) for the chips when they had to be stacked; null = where the
  // stylesheet puts them, next to their own marks
  const [stacked, setStacked] = useState(null);
  useLayoutEffect(() => {
    const el = ref.current;
    if (!el || count < 2) {
      setStacked(null);
      return undefined;
    }
    const run = () => {
      const chips = [...el.querySelectorAll(".ds-mk-chip")];
      const b = { w: el.clientWidth, h: el.clientHeight };
      if (!b.w || !b.h || chips.length !== count) return;
      const r = separateChips(marks, chips.map((c) => ({ w: c.offsetWidth, h: c.offsetHeight })), b);
      const next = r.stacked ? r.positions.map((p) => ({ x: Math.round(p.x * 10) / 10, y: Math.round(p.y * 10) / 10 })) : null;
      setStacked((o) => (JSON.stringify(o) === JSON.stringify(next) ? o : next));
    };
    run();
    if (typeof ResizeObserver === "undefined") return undefined;
    const ro = new ResizeObserver(run);
    ro.observe(el);
    el.querySelectorAll(".ds-mk-chip").forEach((c) => ro.observe(c));
    return () => ro.disconnect();
  }, [marks, count, lang, width, height]);

  if (!marks || !marks.length || !width || !height) return null;
  const px = (pct, size) => (pct / 100) * size;
  const rects = marks.map((m) => {
    const x = px(m.x, width);
    const y = px(m.y, height);
    const w = px(m.w, width);
    const h = px(m.h, height);
    return { x, y, w, h, r: Math.max(0, Math.min(10, w / 4, h / 4)) };
  });
  const many = marks.length > 1;

  return (
    <span className="ds-mk" aria-hidden="true" ref={ref}>
      <svg className="ds-mk-svg" viewBox={`0 0 ${width} ${height}`} preserveAspectRatio="none" focusable="false">
        {spotlight && <path className="ds-mk-dim" fillRule="evenodd" d={`M0 0H${width}V${height}H0Z ${rects.map((r) => rectPath(r.x, r.y, r.w, r.h)).join(" ")}`} />}
        {rects.map((r, i) => (
          <rect key={"h" + i} className="ds-mk-halo" x={r.x} y={r.y} width={r.w} height={r.h} rx={r.r} ry={r.r} />
        ))}
        {rects.map((r, i) => (
          <rect key={"r" + i} className="ds-mk-ring" x={r.x} y={r.y} width={r.w} height={r.h} rx={r.r} ry={r.r} />
        ))}
      </svg>
      {marks.map((m, i) => {
        const p = chipPlacement(m);
        return (
          <Fragment key={i}>
            {many && (
              <span className="ds-mk-badge" style={{ left: `clamp(0px, calc(${m.x}% - 6px), calc(100% - ${BADGE_PX}px))`, top: `clamp(0px, calc(${m.y}% - 6px), calc(100% - ${BADGE_PX}px))` }}>
                {bnNum(i + 1, lang)}
              </span>
            )}
            <span
              className={`ds-mk-chip is-${p.side} is-${p.align}`}
              data-kind={m.kind}
              style={stacked ? { left: stacked[i].x, top: stacked[i].y, right: "auto", bottom: "auto", maxWidth: `calc(100% - ${stacked[i].x}px - 4px)` } : chipStyle(m, p)}
            >
              {many && <span className="ds-mk-num">{bnNum(i + 1, lang)}</span>}
              <Icon name={KIND_ICON[m.kind] || "pointer"} size={16} />
              <span className="ds-mk-text">{pick(m.label, lang)}</span>
            </span>
          </Fragment>
        );
      })}
    </span>
  );
}
