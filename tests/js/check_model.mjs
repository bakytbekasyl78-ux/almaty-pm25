import { readFileSync } from "node:fs";
import { predict } from "../../web/assets/js/model.js";

const model = JSON.parse(readFileSync("web/data/model.json", "utf8"));
const check = JSON.parse(readFileSync("web/data/model_check.json", "utf8"));
let worst = 0;
check.rows.forEach((row, i) => { worst = Math.max(worst, Math.abs(predict(model, row) - check.expected[i])); });
if (worst > 1e-6) { console.log(`MISMATCH max error ${worst}`); process.exit(1); }
console.log(`OK ${check.rows.length} rows, max error ${worst.toExponential(2)}`);
