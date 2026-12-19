import Icon from "./Icon.jsx";
import { UI } from "../i18n/strings.js";
import { pick } from "../utils/lang.js";
import { goBack } from "../utils/appHistory.js";

// A quiet "Back" control for inner pages.
//   - when the person got here from another Amar Sheba page it goes back in history (exactly the
//     browser's Back);
//   - when the page was opened directly (a bookmark, a shared link, a reload on a deep link) there is
//     no in-app page to return to, so it goes to `fallback`, an in-app parent such as "#/s/nid".
// It is a real <a href={fallback}> so it still works without scripting, can be opened in a new tab,
// and shows where it goes; a plain click is handled in script.
export default function BackButton({ lang, fallback = "#/", className = "" }) {
  const label = pick(UI.back, lang);
  const onClick = (e) => {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    goBack(fallback);
  };
  return (
    <a className={"ds-back " + className} href={fallback} onClick={onClick} data-back>
      <Icon name="arrowL" size={16} />
      <span>{label}</span>
    </a>
  );
}
