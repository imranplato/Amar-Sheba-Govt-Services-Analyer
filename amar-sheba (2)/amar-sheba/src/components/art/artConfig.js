// Bangladesh background art: every scene, which page / guide uses which, and the footer map.
// Adding a service's art is ONE line in GUIDE_ART below; an unknown service falls back to the village.
//
// Each file in src/assets/bg is its own image. Importing it here only gives Vite's hashed URL: a scene is
// downloaded when a banner that shows it is on screen (CSS backgrounds are fetched on use, per theme), so
// nothing that is not on the current page, and not in the current theme, is ever requested.

import darkMinar from "../../assets/bg/dark-minar.webp";
import darkVillage from "../../assets/bg/dark-village.webp";
import darkSmriti from "../../assets/bg/dark-smriti.webp";
import darkSmritiWide from "../../assets/bg/dark-smriti-wide.webp";
import darkSundarbans from "../../assets/bg/dark-sundarbans.webp";
import darkMosque from "../../assets/bg/dark-mosque.webp";
import darkTea from "../../assets/bg/dark-tea.webp";
import lightMinar from "../../assets/bg/light-minar.webp";
import lightVillage from "../../assets/bg/light-village.webp";
import lightSmriti from "../../assets/bg/light-smriti.webp";
import lightSundarbans from "../../assets/bg/light-sundarbans.webp";
import lightMosque from "../../assets/bg/light-mosque.webp";
import lightTea from "../../assets/bg/light-tea.webp";
import nakshi from "../../assets/bg/nakshi-embroidery.webp";

// The small "Scene: ..." chip at a banner's bottom-right. It is for demos only: set this to false (or pass
// showLabel={false} to one banner) and it disappears everywhere.
export const SHOW_SCENE_LABELS = true;

// scene key -> { label, dark, light, size?, repeat?, pos? }.  size / repeat / pos are optional defaults
// (a scene such as the embroidery is a tile, not a photo); otherwise a banner uses cover + 50% focusY%.
export const SCENES = {
  village: { label: "Village, kites and paddy", dark: darkVillage, light: lightVillage },
  mosque: { label: "Mosque", dark: darkMosque, light: lightMosque },
  sundarbans: { label: "Sundarbans, tiger", dark: darkSundarbans, light: lightSundarbans },
  minar: { label: "Shaheed Minar", dark: darkMinar, light: lightMinar },
  tea: { label: "Sylhet tea garden", dark: darkTea, light: lightTea },
  smriti: { label: "Jatiyo Smriti Soudho", dark: darkSmriti, light: lightSmriti },
  // Nakshi kantha embroidery as the BANNER BACKGROUND: one strip, already mirrored so it tiles sideways.
  nakshi: { label: "Nakshi kantha", dark: nakshi, light: nakshi, size: "auto 100%", repeat: "repeat-x", pos: "50% 50%" },
};

// One art spec = { scene, focusY, variant, dim?, minHeight?, dark?, light? }.
//   scene     a key of SCENES, or null for a plain solid banner
//   focusY    0-100: which vertical slice of the tall scene to show
//   variant   'fb' (standard left-to-right fade) | 'soft' (flatter, covers the whole width)
//             | 'vivid' (a scrim behind the left text only; the art stays at full brightness)
//             | 'clr' (light touch, art shows through) | 'none' (no overlay)
//   dim       overlay strength multiplier (default .85)
//   dark/light  per-theme override { image, size, pos, posLg, repeat, fit }  (see ArtBanner.jsx)

export const PAGE_ART = {
  home: { scene: "village", focusY: 9, variant: "fb", minHeight: "clamp(420px, 56vw, 560px)" },
  // the mosque stays bright: a scrim behind the text on the left only, and the lede is kept narrow (art.css .art--vivid)
  announcements: { scene: "mosque", focusY: 71, variant: "vivid" },
  // no picture: a plain solid banner (dark green / pale green, set in art.css)
  profile: { scene: null, variant: "none", minHeight: "0px" },
};

// The left panel of the Login and Register pages. Same scenes and the same dark-* / light-* files.
// Login: the Shaheed Minar sits in the upper part of the panel (box layout), the text below it.
// Register: the tea garden, plain cover.
export const AUTH_ART = {
  login: {
    scene: "minar",
    focusY: 78,
    variant: "panel",
    box: { mt: "-149.5%", top: "56px", topSm: "6px" },
    fill: { dark: "#132017", light: "#306040" }, // the grass at the foot of the artwork
  },
  register: { scene: "tea", focusY: 62, variant: "panel" }, // 74 cut the sun off the top; 62 keeps sun and hills above the text
};

const NID_BANNER_MIN = "clamp(380px, 40vw, 460px)";

// service id -> banner. Every guide of a service shares its service's banner.
export const GUIDE_ART = {
  // Dark: the wide Smriti Soudho. Light: the tall one, laid out by HEIGHT ("fit") so all seven spires sit
  // inside the banner at every width (see the fit notes in ArtBanner.jsx).
  nid: {
    scene: "smriti",
    focusY: 72,
    variant: "fb",
    minHeight: NID_BANNER_MIN,
    dark: { image: darkSmritiWide, size: "cover", pos: "50% 40%", posLg: "50% -40px" },
    light: { fit: { h: 204, y: 0.558, ar: "930 / 2012" } },
  },
  passport: { scene: "village", focusY: 25, variant: "fb" },
  driving: { scene: "village", focusY: 82, variant: "fb" },
  landtax: { scene: "tea", focusY: 80, variant: "fb" },
  // the embroidery must stay bright and vivid: a scrim behind the text on the left only (see art.css .art--vivid)
  ereturn: { scene: "nakshi", focusY: 50, variant: "vivid" },
  gd: { scene: "sundarbans", focusY: 70, variant: "fb" },
  edu: { scene: "minar", focusY: 84, variant: "fb" },
};
export const GUIDE_ART_FALLBACK = { scene: "village", focusY: 50, variant: "fb" };

export function guideArt(serviceId) {
  return GUIDE_ART[serviceId] || GUIDE_ART_FALLBACK;
}

// Footer: ONE art image on every page, shorter than a banner, never the same scene as the page's banner.
const FOOTER_BASE = { variant: "fb", dir: "down", minHeight: "300px", dim: 1, lazy: true };
const FOOTER_VILLAGE = { ...FOOTER_BASE, scene: "village", focusY: 70 };
const FOOTER_MOSQUE = { ...FOOTER_BASE, scene: "mosque", focusY: 54 };
const FOOTER_TEA = { ...FOOTER_BASE, scene: "tea", focusY: 88 };

export const FOOTER_ART = {
  home: { ...FOOTER_BASE, scene: "sundarbans", focusY: 75 },
  announcements: FOOTER_VILLAGE,
  profile: FOOTER_VILLAGE,
  default: FOOTER_VILLAGE,
};
// service id -> footer scene for its service and guide pages (mosque or tea, whichever the banner is not)
export const FOOTER_BY_SERVICE = {
  nid: FOOTER_MOSQUE,
  passport: FOOTER_TEA,
  driving: FOOTER_MOSQUE,
  landtax: FOOTER_MOSQUE,
  ereturn: FOOTER_TEA,
  gd: FOOTER_MOSQUE,
  edu: FOOTER_TEA,
};

// route = the object from utils/route.js parseHash(): { page, sid, ... }
export function footerArt(route) {
  const page = route && route.page;
  if ((page === "guide" || page === "service") && route.sid) return FOOTER_BY_SERVICE[route.sid] || FOOTER_MOSQUE;
  return FOOTER_ART[page] || FOOTER_ART.default;
}
