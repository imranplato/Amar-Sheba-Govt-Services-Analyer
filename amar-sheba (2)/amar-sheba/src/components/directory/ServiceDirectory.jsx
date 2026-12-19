import { useEffect, useId, useState } from "react";
import Icon from "../Icon.jsx";
import { SERVICES } from "../../data/services.js";
import { UI } from "../../i18n/strings.js";
import { pick, bnNum } from "../../utils/lang.js";
import { groupServices, portalHost, servicePortals } from "./serviceDirectory.js";

// The service catalogue: numbered category sections, and one entry per service, each exactly once.
//
// Every entry has the same three parts, in the same columns on a wide screen:
//   1. the service: icon, name and one-line description (the whole block opens the service);
//   2. its guides: a count and one arrowed link per guide;
//   3. its official portal: the portal's domain as a real external link, when the data has one.
//
// Tablet: the portal moves under the entry. Phones (<= 640px): single column; the guide links sit
// behind a button that shows the count (aria-expanded), the portal link stays in view.
//
// Props
//   services  the services to list (default: the real ones)
//   lang      "bn" | "en"
//   hrefs     optional { service(s), guide(s, g) } to override the links
//             (the styleguide stress sample uses it to keep its page in place)
const COMPACT = "(max-width: 640px)";
const useCompact = () => {
  const [compact, setCompact] = useState(() => typeof window !== "undefined" && !!window.matchMedia && window.matchMedia(COMPACT).matches);
  useEffect(() => {
    if (!window.matchMedia) return undefined;
    const mq = window.matchMedia(COMPACT);
    const on = () => setCompact(mq.matches);
    on();
    mq.addEventListener("change", on);
    return () => mq.removeEventListener("change", on);
  }, []);
  return compact;
};

const defaultHrefs = {
  service: (s) => `#/s/${s.id}`,
  guide: (s, g) => `#/s/${s.id}/${g.id}`,
};

function Row({ s, lang, compact, hrefs }) {
  const T = (k) => pick(UI[k], lang);
  const [open, setOpen] = useState(false);
  const listId = useId();
  const n = s.guides.length;
  const name = pick(s.name, lang);
  const count = n === 1 ? T("dirGuideOne") : T("dirGuideMany").replace("{n}", bnNum(n, lang));
  const collapsed = compact && !open;
  const portals = servicePortals(s);
  return (
    <li className="ds-dir-row" data-service={s.id}>
      <div className="ds-dir-line">
        <a className="ds-dir-main" href={hrefs.service(s)}>
          <span className="ds-dir-ic" aria-hidden="true">
            <Icon name={s.icon} size={22} />
          </span>
          <span className="ds-dir-text">
            <b className="ds-dir-name">{name}</b>
            <span className="ds-dir-desc">{pick(s.desc, lang)}</span>
          </span>
          <Icon name="chevR" size={20} className="ds-dir-chev" />
        </a>
        {compact && n > 0 && (
          <button type="button" className="ds-dir-toggle" aria-expanded={open} aria-controls={listId} aria-label={`${T(open ? "dirHideGuides" : "dirShowGuides")}: ${name} (${count})`} onClick={() => setOpen((v) => !v)}>
            <span className="ds-dir-toggle-n" aria-hidden="true">
              {count}
            </span>
            <Icon name="down" size={20} className="ds-dir-toggle-ic" />
          </button>
        )}
      </div>

      {n > 0 && (
        <div className="ds-dir-guidebox">
          <p className="ds-dir-label ds-dir-label--guides" aria-hidden="true">
            {count}
          </p>
          <ul className="ds-dir-guides" id={listId} aria-label={T("dirGuidesFor").replace("{name}", name)} hidden={collapsed}>
            {s.guides.map((g) => (
              <li key={g.id}>
                <a className="ds-dir-guide" href={hrefs.guide(s, g)}>
                  <Icon name="chevR" size={14} className="ds-dir-guide-ic" />
                  {pick(g.title, lang)}
                </a>
              </li>
            ))}
          </ul>
        </div>
      )}

      {portals.length > 0 && (
        <div className="ds-dir-side">
          <p className="ds-dir-label" aria-hidden="true">
            {T("dirColPortal")}
          </p>
          <ul className="ds-dir-portals" aria-label={`${T("dirColPortal")}: ${name}`}>
            {portals.map((p) => (
              <li key={p}>
                <a className="ds-dir-portal" href={p} target="_blank" rel="noopener noreferrer">
                  <span dir="ltr">{portalHost(p)}</span>
                  <Icon name="ext" size={14} />
                  <span className="ds-dir-vh">{T("svcNewTab")}</span>
                </a>
              </li>
            ))}
          </ul>
        </div>
      )}
    </li>
  );
}

export default function ServiceDirectory({ services = SERVICES, lang, hrefs }) {
  const T = (k) => pick(UI[k], lang);
  const compact = useCompact();
  const h = { ...defaultHrefs, ...(hrefs || {}) };
  const groups = groupServices(services);
  const uid = useId();
  return (
    <div className="ds-dir">
      {/* column headings for the wide layout: decorative, the lists below carry the structure */}
      <div className="ds-dir-cols" aria-hidden="true">
        <span>{T("dirColService")}</span>
        <span>{T("dirColGuides")}</span>
        <span>{T("dirColPortal")}</span>
      </div>
      {groups.map((g, i) => (
        <section key={g.id} className="ds-dir-group" aria-labelledby={`${uid}-${g.id}`}>
          <h3 id={`${uid}-${g.id}`} className="ds-dir-title">
            <span className="ds-dir-no" aria-hidden="true">
              {bnNum(String(i + 1).padStart(2, "0"), lang)}
            </span>
            <span className="ds-dir-title-text">{T(g.titleKey)}</span>{" "}
            <span className="ds-dir-count">{bnNum(g.items.length, lang)}</span>
          </h3>
          <ul className="ds-dir-list">
            {g.items.map((s) => (
              <Row key={s.id} s={s} lang={lang} compact={compact} hrefs={h} />
            ))}
          </ul>
        </section>
      ))}
    </div>
  );
}
