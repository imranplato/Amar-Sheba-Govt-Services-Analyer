// npm run check:guides
//
// Checks every guide step that has a screenshot: the file exists, is a WebP of at most 300 KB
// whose real pixel size matches the declared width and height, has alt text in both languages,
// a valid capture date (a warning after 6 months), and highlights that are inside the image,
// have a valid kind and a label in both languages. It also checks every generated illustration
// (`scene`): valid kind and element types, at most four elements, exactly one focus element for
// click/type/select/upload, labels in both languages, and every label's words present in the
// step's own text in that language. It passes when no step has a screenshot or an illustration.
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { SERVICES } from "../src/data/services.js";
import { checkGuides } from "./lib/guide-checks.mjs";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const { errors, warnings, stats } = checkGuides({ services: SERVICES, root });

for (const w of warnings) console.warn(`warning: ${w}`);
for (const e of errors) console.error(`error:   ${e}`);
console.log(`${stats.guides} guides, ${stats.steps} steps, ${stats.shots} with a screenshot, ${stats.scenes} with an illustration. ${errors.length} error(s), ${warnings.length} warning(s).`);
process.exit(errors.length ? 1 : 0);
