const fs = require("fs");
const path = require("path");
const ev = require("../app/evaluator.js");

const data = JSON.parse(
  fs.readFileSync(path.join(__dirname, "..", "app", "data.js"), "utf8")
    .replace(/^window\.HEDE_DATA\s*=\s*/, "").replace(/;\s*$/, "")
);
const cases = JSON.parse(fs.readFileSync(path.join(__dirname, "partial-cases.json"), "utf8"));

let fail = 0;
for (const c of cases) {
  const res = ev.evaluate(data.modules[c.module], c.answers);
  if (res.decision !== c.decision) {
    fail += 1;
    if (fail <= 5) console.log("MISMATCH", c.module, JSON.stringify({ py: c.decision, js: res.decision, answers: c.answers }));
  }
}
console.log(`${cases.length - fail}/${cases.length} partial cases agree between python and javascript`);
process.exit(fail ? 1 : 0);
