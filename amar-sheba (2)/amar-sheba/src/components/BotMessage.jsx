import Icon from "./Icon.jsx";
import FeeTable from "./FeeTable.jsx";
import { SERVICES } from "../data/services.js";
import { UI } from "../i18n/strings.js";
import { pick, formatDate } from "../utils/lang.js";

// Parsed answer text (see api/ragAnswer.js parseAnswer): only React text nodes
// and <strong>, never HTML.
function Inline({ parts }) {
  return parts.map((p, i) => (p.b ? <strong key={i}>{p.t}</strong> : <span key={i}>{p.t}</span>));
}

function Blocks({ blocks }) {
  return blocks.map((b, i) => {
    if (b.type === "ol") {
      return (
        <ol key={i} className="ds-chat-list" start={b.start}>
          {b.items.map((it, k) => (
            <li key={k} className="ds-chat-li">
              <Inline parts={it} />
            </li>
          ))}
        </ol>
      );
    }
    if (b.type === "ul") {
      return (
        <ul key={i} className="ds-chat-list">
          {b.items.map((it, k) => (
            <li key={k} className="ds-chat-li">
              <Inline parts={it} />
            </li>
          ))}
        </ul>
      );
    }
    return (
      <p key={i} className="ds-chat-p ds-chat-p--block">
        <Inline parts={b.inline} />
      </p>
    );
  });
}

export default function BotMessage({ m, lang, onChip, onRate, isLast }) {
  const L = m.lang || lang;
  const T = (k) => pick(UI[k], L);

  return (
    <div className="msg bot">
      <div className="bubble">
        {m.blocks ? <Blocks blocks={m.blocks} /> : m.text && <p className="ds-chat-p">{m.text}</p>}
        {m.list &&
          (m.ordered ? (
            <ol className="ds-chat-list">
              {m.list.map((x, k) => (
                <li key={k} className="ds-chat-li">
                  {x}
                </li>
              ))}
            </ol>
          ) : (
            <ul className="ds-chat-list">
              {m.list.map((x, k) => (
                <li key={k} className="ds-chat-li">
                  {x}
                </li>
              ))}
            </ul>
          ))}
        {m.table && <FeeTable fees={m.table} lang={L} compact />}
        {m.after && <p className="after">{m.after}</p>}
        {m.services && (
          <div className="svc-chips">
            {SERVICES.map((s) => (
              <button key={s.id} className="ds-chat-chip" onClick={() => onChip(pick(s.name, L))}>
                <Icon name={s.icon} size={15} className="ds-chat-chip-ic" />
                {pick(s.name, L)}
              </button>
            ))}
          </div>
        )}
        {m.refs && (
          <div className="srcs">
            <span>{T("sources")}:</span>
            {m.refs.map((r, k) => {
              const date = r.date ? formatDate(r.date, L) || r.date : "";
              const label = (r.marker ? "[" + r.marker + "] " : "") + r.title + (date ? " (" + date + ")" : "");
              return r.url ? (
                <a key={k} className="ds-chat-src" href={r.url} target="_blank" rel="noopener noreferrer">
                  {label}
                  <span className="ds-chat-vh"> ({T("opensNewTab")})</span>
                </a>
              ) : (
                <span key={k} className="ds-chat-src is-plain">
                  {label}
                </span>
              );
            })}
          </div>
        )}
        {m.sources && (
          <div className="srcs">
            <span>{T("sources")}:</span>
            {m.sources.map((s, k) => (
              <a key={k} className="ds-chat-src" href={"#" + s.route}>
                {s.label}
              </a>
            ))}
          </div>
        )}
      </div>
      {m.sources && (
        <div className="rate">
          {m.rated ? (
            <span className="rated">{T("thanks")}</span>
          ) : (
            <>
              <span>{T("helpful")}</span>
              <button className="ds-chat-rate-btn" aria-label="yes" onClick={() => onRate(m.id, "up")}>
                <Icon name="thumbsUp" size={15} />
              </button>
              <button className="ds-chat-rate-btn" aria-label="no" onClick={() => onRate(m.id, "down")}>
                <Icon name="thumbsDown" size={15} />
              </button>
            </>
          )}
        </div>
      )}
      {isLast && m.suggestions && (
        <div className="sugg">
          {m.suggestions.map((x, k) => (
            <button key={k} className="ds-chat-sugg-btn" onClick={() => onChip(x)}>
              {x}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
