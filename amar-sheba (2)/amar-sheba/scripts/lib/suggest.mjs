// A SUGGESTION of what to capture and highlight for a step, derived only from its English
// title and text (nothing is invented: it re-uses the words of the step). It is a starting
// point for the person who captures, not a rule; the checklist labels it as a suggestion.

const quoted = (text) => [...String(text).matchAll(/'([^']+)'/g)].map((m) => m[1]);

const OFFLINE = "Probably no portal screen (the step happens offline or by waiting). Skip it, or capture a status page if the portal has one.";

// 1) The title alone decides the steps that are about WHERE the step happens.
const TITLE_RULES = [
  { re: /\b(biometrics|collect|take the tests|wait for)\b/i, text: OFFLINE },
  { re: /^(go to|open the portal|visit .*(website|portal))/i, page: "the portal's start page", marks: ["the link or button named in the step (click)"] },
  { re: /\blog ?in\b/i, page: "the log-in page (do not type real details)", marks: ["the ID field (type)", "the password field (type)", "the log-in button (click)"] },
];

// 2) Otherwise the whole step text, first match wins.
const RULES = [
  { re: /\b(upload|attach)\b/i, page: "the page where files are added", marks: ["the upload button or drop area (upload)"] },
  { re: /\b(pay|payment)\b/i, page: "the payment page (stop before paying)", marks: ["the payment method (select)", "the pay button (click)"] },
  { re: /\b(track|check|status|follow progress)\b/i, page: "the status or summary page (hide personal details)", marks: ["the status or figures to look at (read)"] },
  { re: /\b(fill|enter|type|write|describe|add your|register|create an? account)\b/i, page: "the form page (use a test account, hide personal details)", marks: ["the first fields to fill (type)", "the next button (click)"] },
  { re: /\b(submit|download)\b/i, page: "the page with the submit or download button", marks: ["the button named in the step (click)"] },
  { re: /\b(choose|pick|select|click|open the .* menu)\b/i, page: "the page with the choice", marks: ["the option named in the step (select or click)"] },
];

export function suggestCapture(title, text) {
  const rule = TITLE_RULES.find((r) => r.re.test(title)) || RULES.find((r) => r.re.test(`${title}. ${text}`));
  if (!rule) return "The portal page for this step; highlight where the step text says to act.";
  if (rule.text) return rule.text;
  const q = quoted(text).concat(quoted(title));
  const named = q.length ? ` Named in the step: ${q.map((x) => `'${x}'`).join(", ")}.` : "";
  return `Capture ${rule.page}. Highlight: ${rule.marks.join("; ")}.${named}`;
}
