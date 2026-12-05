import { readFileSync } from "node:fs";
import { predict } from "../../web/assets/js/model.js";

const read = (f) => JSON.parse(readFileSync(`web/data/${f}`, "utf8"));
const pairs = [[read("model.json"), read("model_check.json")]];
const hs = read("models_h.json"), hc = read("models_h_check.json");
hs.forEach((m, i) => pairs.push([m, hc[i]]));   // the 1..7-day models
let worst = 0, n = 0;
for (const [model, check] of pairs) {
  check.rows.forEach((row, i) => { worst = Math.max(worst, Math.abs(predict(model, row) - check.expected[i])); n++; });
}
if (worst > 1e-6) { console.log(`MISMATCH max error ${worst}`); process.exit(1); }
console.log(`OK ${pairs.length} models, ${n} rows, max error ${worst.toExponential(2)}`);
