import { useCallback, useState } from "react";
import Icon from "../components/Icon.jsx";
import SiteSearch, { searchIndex } from "../components/SiteSearch.jsx";

import Button from "../components/ui/Button.jsx";
import ServiceDirectory from "../components/directory/ServiceDirectory.jsx";
import GuideShowcase from "../components/home/GuideShowcase.jsx";
import HowItWorks from "../components/home/HowItWorks.jsx";
import LatestAnnouncements from "../components/home/LatestAnnouncements.jsx";
import AssistantBand from "../components/home/AssistantBand.jsx";
import TrustStrip from "../components/home/TrustStrip.jsx";
import ArtBanner from "../components/art/ArtBanner.jsx";
import { PAGE_ART, SCENES } from "../components/art/artConfig.js";
import { SERVICES, POPULAR } from "../data/services.js";
import { UI } from "../i18n/strings.js";
import { pick, bnNum } from "../utils/lang.js";

// Phase 3 Home: hero (headline, the site search, "people often ask" chips and a
// quick-start card that rotates through every service guide), then the grouped service directory (#services,
// Phase 4), how it works, latest announcements, the assistant
// band and the trust strip.
//
// `ask(question)` opens the chatbot and, if a question was given, sends it
// right away. Passing null just opens the panel on its welcome message.
export default function Home({ lang, ask }) {
  const T = (k) => pick(UI[k], lang);
  const [typed, setTyped] = useState(null); // best match for what is being typed
  const [hover, setHover] = useState(null); // guide matched by the chip under the pointer / focus
  const onMatch = useCallback((m) => setTyped(m), []);

  const chipMatch = (p) => searchIndex(pick(p, lang), lang)[0] || null;

  // The headline keeps its existing text; one word of it is set in brass.
  const title = T("heroTitle");
  const word = T("heroAccent");
  const at = title.indexOf(word);
  const headline =
    at >= 0 ? (
      <>
        {title.slice(0, at)}
        <span className="ds-hero-accent">{word}</span>
        {title.slice(at + word.length)}
      </>
    ) : (
      title
    );

  return (
    <main className="ds-home">
      <ArtBanner className="hero ds-hero" bare label={SCENES[PAGE_ART.home.scene].label} {...PAGE_ART.home}>
        <div className="wrap hero-in ds-hero-in">
          <div className="ds-hero-copy">
            <h1>{headline}</h1>
            <p className="hero-sub">{T("heroSub")}</p>
            <SiteSearch lang={lang} ask={ask} variant="hero" onMatch={onMatch} />
            <div className="popular">
              <span className="popular-lbl">{T("popular")}</span>
              {POPULAR.map((p, i) => (
                <button key={i} className="chip-hero" onClick={() => ask(pick(p, lang))} onMouseEnter={() => setHover(chipMatch(p))} onMouseLeave={() => setHover(null)} onFocus={() => setHover(chipMatch(p))} onBlur={() => setHover(null)}>
                  {pick(p, lang)}
                </button>
              ))}
            </div>
          </div>
          <div className="ds-hero-visual">
            <div className="ds-hero-ring" aria-hidden="true" />
            <GuideShowcase lang={lang} preview={hover || typed} />
          </div>
        </div>
      </ArtBanner>

      <section className="wrap services" id="services">
        <div className="ds-dir-head">
          <div className="ds-dir-head-top">
            <p className="ds-dir-eyebrow">
              {/* the other language, as a small label: a bilingual touch for the section */}
              <span lang={lang === "bn" ? "en" : "bn"}>{pick(UI.dirEyebrow, lang === "bn" ? "en" : "bn")}</span>
            </p>
            <p className="ds-dir-tally">{pick(UI.dirTally, lang).replace("{s}", bnNum(SERVICES.length, lang)).replace("{g}", bnNum(SERVICES.reduce((n, x) => n + x.guides.length, 0), lang))}</p>
          </div>
          <h2 className="ds-dir-h2">{T("dirHeading")}</h2>
          <p className="ds-dir-sub">{T("whichServiceSub")}</p>
        </div>
        <ServiceDirectory lang={lang} />
        <div className="ds-dir-ask">
          <div className="ds-dir-ask-text">
            <h3 className="ds-dir-ask-title">{T("notSure")}</h3>
            <p className="ds-dir-ask-sub">{T("notSureSub")}</p>
          </div>
          <Button variant="secondary" className="ds-dir-ask-btn" onClick={() => ask(null)} iconLeft={<Icon name="chat" size={18} />}>
            {T("openChat")}
          </Button>
        </div>
      </section>

      <HowItWorks lang={lang} />
      <LatestAnnouncements lang={lang} />
      <AssistantBand lang={lang} ask={ask} />
      <TrustStrip lang={lang} />
    </main>
  );
}
