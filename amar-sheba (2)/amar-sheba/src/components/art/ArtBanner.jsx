import { useEffect, useRef, useState } from "react";
import { SCENES, SHOW_SCENE_LABELS } from "./artConfig.js";

// A full-bleed art band. Layers, bottom to top:
//   1. the scene, as a CSS background-image (dark-* or light-* chosen by [data-theme] in art.css),
//   2. an overlay gradient that guarantees the text contrast (the art never carries contrast),
//   3. the content (heading, lede, buttons).
// The art and the overlay are aria-hidden: they are decoration, no information lives only in them.
// Nothing here animates, so prefers-reduced-motion needs no special case.
//
// Props
//   scene      key of SCENES (artConfig.js), or null for a plain solid banner
//   focusY     0-100: the vertical slice of the (tall) scene to show; background-position: 50% focusY%
//   variant    'fb' | 'soft' | 'clr' | 'none'  (overlay shape, see art.css)
//   dim        overlay strength multiplier, becomes --dim (default .85)
//   dir        'right' (left-to-right fade, banners) | 'down' (top-to-bottom, the footer)
//   minHeight  any CSS length, e.g. "clamp(380px, 40vw, 460px)"
//   label      optional: shown as a small "Scene: {label}" chip (hidden when showLabel is false)
//   showLabel  overrides SHOW_SCENE_LABELS for this banner
//   dark/light per-theme override { image, size, pos, posLg, repeat, fit }
//                image  a different file for that theme
//                size / pos / repeat  CSS background-size / -position / -repeat
//                posLg  the position from 1100px wide up
//                fit    { h, y, ar }  lay the image out by HEIGHT instead of cover: it is h% of the banner
//                       tall, positioned so y (0-1) of its overflow is above the banner, aspect ratio ar;
//                       the sides beyond it are filled with the image's own outermost columns stretched
//                       sideways (sky, hills and water are horizontal bands, so this reads as more scene).
//                       Used where a landmark must never be cropped at any width.
//   box        { mt, top, topSm }  lay the image out as a box exactly as wide as the banner (height from its aspect
//              ratio), its top edge at `top` (`topSm` on phones) and pulled up by `mt` (a % of the width, so the
//              spot of the image you want at `top` lands there at every width). Below the image the banner shows
//              `fill`. Used where a landmark must sit above the text, not behind it (Login).
//   fill       { dark, light }  the colour shown below / beside the image in a box layout
//   as, className, bare  element, extra classes; bare = no content padding / max-width (the caller's own
//                       .wrap supplies it, as on Home and in the footer)
//   lazy       only start loading the image when the banner is about to scroll into view (the footer)
export default function ArtBanner({ scene = null, focusY = 50, variant = "fb", dim, dir = "right", minHeight, label, showLabel, dark, light, box, fill, as: Tag = "section", className = "", bare = false, lazy = false, children, ...rest }) {
  const sc = scene ? SCENES[scene] : null;
  const ref = useRef(null);
  const [seen, setSeen] = useState(!lazy || typeof IntersectionObserver === "undefined");
  useEffect(() => {
    if (seen) return undefined;
    const el = ref.current;
    if (!el) return undefined;
    const io = new IntersectionObserver(
      (es) => {
        if (es.some((e) => e.isIntersecting)) {
          setSeen(true);
          io.disconnect();
        }
      },
      { rootMargin: "400px 0px" }
    );
    io.observe(el);
    return () => io.disconnect();
  }, [seen]);

  const style = {};
  if (dim != null) style["--dim"] = dim;
  if (minHeight) style["--art-min"] = minHeight;
  const fitFlags = {};
  for (const [t, ov] of [
    ["dark", dark],
    ["light", light],
  ]) {
    const o = ov || {};
    const image = o.image || (sc && sc[t]);
    if (!sc || !image || !seen) continue;
    style["--art-img-" + t] = `url("${image}")`;
    style["--art-size-" + t] = o.size || sc.size || "cover";
    style["--art-pos-" + t] = o.pos || sc.pos || `50% ${focusY}%`;
    style["--art-rep-" + t] = o.repeat || sc.repeat || "no-repeat";
    if (o.posLg) style["--art-pos-lg-" + t] = o.posLg;
    if (o.fit) {
      style["--art-fit-h-" + t] = o.fit.h + "%";
      style["--art-fit-y-" + t] = o.fit.y;
      style["--art-fit-ar-" + t] = o.fit.ar;
      fitFlags["data-fit-" + t] = "";
    }
  }

  if (box && sc) {
    style["--box-mt"] = box.mt;
    style["--box-top"] = box.top;
    style["--box-top-sm"] = box.topSm || box.top;
    if (fill && fill.dark) style["--art-fill-dark"] = fill.dark;
    if (fill && fill.light) style["--art-fill-light"] = fill.light;
    fitFlags["data-box"] = "";
  }

  const chip = label && (showLabel ?? SHOW_SCENE_LABELS);
  const cls = ["art", "art--" + variant, dir === "down" ? "art--down" : "", sc ? "" : "art--solid", className].filter(Boolean).join(" ");
  return (
    <Tag ref={ref} className={cls} style={style} {...fitFlags} {...rest}>
      {sc && <span className="art__img" aria-hidden="true" />}
      <span className="art__ov" aria-hidden="true" />
      <div className={"art__in" + (bare ? " art__in--bare" : "")}>{children}</div>
      {chip && (
        <span className="art__chip" aria-hidden="true" lang="en">
          Scene: {label}
        </span>
      )}
    </Tag>
  );
}
