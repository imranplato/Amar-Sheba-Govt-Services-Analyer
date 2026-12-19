import { useEffect, useMemo, useState } from "react";
import Icon from "../Icon.jsx";
import Badge from "../ui/Badge.jsx";
import Button from "../ui/Button.jsx";
import { SERVICES } from "../../data/services.js";
import { UI } from "../../i18n/strings.js";
import { pick, bnNum } from "../../utils/lang.js";
import { createShowcaseTimer, isShowcaseRunning, showcaseFacts, showcaseHref, showcaseItems, showcaseState, wrap } from "../../utils/heroShowcase.js";

const REDUCED = "(prefers-reduced-motion: reduce)";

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

// One slide: the card's content for one guide. Rendered once visibly and once per guide as an
// invisible "sizer", so the card is always as tall as its tallest slide (nothing jumps on a swap).
function Slide({ item, lang, link }) {
  const T = (k) => pick(UI[k], lang);
  const { s, g } = item;
  const href = showcaseHref(item);
  const facts = showcaseFacts(g);
  const LABEL = { time: T("time"), fee: T("fee"), steps: T("tabSteps") };
  return (
    <>
      <div className="ds-hero-card-top">
        <span className="ds-hero-card-ic" aria-hidden="true">
          <Icon name={s.icon} size={20} />
        </span>
        <Badge variant="warning" dot>
          {T("sampleBadge")}
        </Badge>
      </div>
      <p className="ds-hero-card-svc">{pick(s.name, lang)}</p>
      {link ? <h2 className="ds-hero-card-title">{pick(g.title, lang)}</h2> : <p className="ds-hero-card-title">{pick(g.title, lang)}</p>}
      {facts.length > 0 && (
        <dl className="ds-hero-card-facts">
          {facts.map((f) => (
            <div key={f.key}>
              <dt>{LABEL[f.key]}</dt>
              <dd>{f.key === "steps" ? pick(UI.stepsCount, lang).replace("{n}", bnNum(f.count, lang)) : pick(f.value, lang)}</dd>
            </div>
          ))}
        </dl>
      )}
      {href &&
        (link ? (
          <Button href={href} variant="secondary" size="sm" className="ds-hero-card-link">
            {T("openGuide")}
          </Button>
        ) : (
          <span className="ds-btn ds-btn--secondary ds-btn--sm ds-hero-card-link">{T("openGuide")}</span>
        ))}
    </>
  );
}

// The homepage's quick-start card: one guide at a time, rotating through every service guide.
//   preview  { s, g } | null -- a guide the visitor is steering to (search text, a hovered suggestion).
//            While it is set the card shows that guide and rotation is held; when it clears the card
//            stays where it is and carries on from there.
export default function GuideShowcase({ lang, preview = null }) {
  const T = (k) => pick(UI[k], lang);
  const items = useMemo(() => showcaseItems(SERVICES), []);
  const n = items.length;
  const reduced = useReducedMotion();

  const [index, setIndex] = useState(0);
  const [hover, setHover] = useState(false);
  const [focused, setFocused] = useState(false);
  const [manual, setManual] = useState(false); // the last change was the visitor's: announce it

  // Follow the guide the visitor is steering to.
  const previewId = preview && preview.g ? preview.g.id : null;
  useEffect(() => {
    if (!previewId) return;
    const i = items.findIndex((it) => it.g.id === previewId);
    if (i >= 0) {
      setIndex(i);
      setManual(true);
    }
  }, [previewId, items]);

  const hold = hover || focused || !!previewId;
  const state = showcaseState({ total: n, reduced, hold });
  const running = isShowcaseRunning(state);

  // One timer per slide; the cleanup cancels it on a slide change, a hold and an unmount.
  useEffect(() => {
    if (!running) return undefined;
    const timer = createShowcaseTimer({
      onTick: () => {
        setManual(false);
        setIndex((i) => wrap(i + 1, n));
      },
    });
    timer.start();
    return () => timer.stop();
  }, [running, index, n]);

  if (n === 0) {
    return (
      <aside className="ds-hero-card ds-hero-show" aria-label={T("heroCardLabel")}>
        <div className="ds-hero-card-in">
          <p className="ds-hero-card-svc">{T("heroShowEmpty")}</p>
        </div>
      </aside>
    );
  }

  const at = wrap(index, n);
  const item = items[at];
  const go = (d) => {
    setManual(true);
    setIndex((i) => wrap(i + d, n));
  };
  const live = running && !manual ? "off" : "polite";

  return (
    <aside
      className="ds-hero-card ds-hero-show"
      aria-label={T("heroCardLabel")}
      aria-roledescription="carousel"
      data-showcase={state}
      onPointerEnter={() => setHover(true)}
      onPointerLeave={() => setHover(false)}
      onFocus={() => setFocused(true)}
      onBlur={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget)) setFocused(false);
      }}
    >
      <div className="ds-hero-show-stage" aria-live={live} aria-atomic="true">
        <div key={item.g.id} className="ds-hero-card-in ds-hero-show-slide">
          <Slide item={item} lang={lang} link />
        </div>
        {items.map((it) => (
          <div key={it.g.id} className="ds-hero-show-sizer" aria-hidden="true">
            <Slide item={it} lang={lang} link={false} />
          </div>
        ))}
      </div>

      {/* Previous / Next sit on the card's left and right edges, vertically centred (CSS), inside the
          card's side gutters so they never cover the guide's text or its action. */}
      {n > 1 && (
        <>
          <button type="button" className="ds-hero-show-btn ds-hero-show-prev" onClick={() => go(-1)} aria-label={T("heroShowPrev")} title={T("heroShowPrev")}>
            <Icon name="chevL" size={20} />
          </button>
          <button type="button" className="ds-hero-show-btn ds-hero-show-next" onClick={() => go(1)} aria-label={T("heroShowNext")} title={T("heroShowNext")}>
            <Icon name="chevR" size={20} />
          </button>
        </>
      )}    </aside>
  );
}
