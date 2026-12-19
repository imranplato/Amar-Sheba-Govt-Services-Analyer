import MarkOverlay from "./MarkOverlay.jsx";
import { pick } from "../../utils/lang.js";

// One portal screenshot with its highlights. The box takes the image's own aspect ratio from
// the declared `width` and `height`, so nothing shifts while the file loads, and the overlay
// is positioned against that box, not against whatever container it sits in: when a tall phone
// capture is letterboxed by its container, the highlights stay on the right pixels.
//
// Only phrasing elements are used so the whole thing can sit inside a <button>.
export default function ShotImage({ shot, marks, lang, eager = false, large = false, spotlight = true, onError }) {
  return (
    <span className={"ds-shot" + (large ? " is-large" : "")} style={{ "--shot-r": shot.width / shot.height, "--shot-w": shot.width }}>
      <img
        className="ds-shot-img"
        src={shot.src}
        width={shot.width}
        height={shot.height}
        alt={pick(shot.alt, lang)}
        loading={eager ? "eager" : "lazy"}
        decoding="async"
        draggable="false"
        onError={onError}
      />
      <MarkOverlay marks={marks} width={shot.width} height={shot.height} lang={lang} spotlight={spotlight} />
    </span>
  );
}
