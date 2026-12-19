import Logo from "./Logo.jsx";
import ArtBanner from "./art/ArtBanner.jsx";
import { footerArt, SCENES } from "./art/artConfig.js";
import { UI } from "../i18n/strings.js";
import { pick } from "../utils/lang.js";

// Phase 11: a ruled colophon: the brand and the demo disclaimer on one side, the site's
// main places on the other, the capstone line under a hairline.
// Art: the footer is the ONE art strip at the bottom of every page (a shorter band than a banner, a
// top-to-bottom overlay, the text over it). Its scene comes from the route (artConfig.js footerArt) and is
// never the same scene as that page's banner. Nothing is stacked above it.
export default function Footer({ lang, route }) {
  const T = (k) => pick(UI[k], lang);
  const art = footerArt(route);
  return (
    <ArtBanner as="footer" className="foot ds-foot" bare label={SCENES[art.scene].label} {...art}>
      <div className="wrap foot-in ds-foot-in">
        <div className="ds-foot-main">
          <div className="foot-brand">
            <Logo size={28} ds />
            <span>আমার সেবা · Amar Sheba</span>
          </div>
          <p>{T("footer")}</p>
        </div>
        <nav className="ds-foot-nav" aria-label={T("footerNav")}>
          <a href="#/">{T("services")}</a>
          <a href="#/announcements">{T("announcements")}</a>
        </nav>
        <p className="foot-small ds-foot-small">{T("capstone")}</p>
      </div>
    </ArtBanner>
  );
}
