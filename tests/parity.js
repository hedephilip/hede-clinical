const fs = require("fs");
const path = require("path");
const evaluator = require("../app/evaluator.js");

const root = path.resolve(__dirname, "..");
const dataText = fs.readFileSync(path.join(root, "app", "data.js"), "utf8");
const data = JSON.parse(dataText.replace(/^window\.HEDE_DATA\s*=\s*/, "").replace(/;\s*$/, ""));

const sets = [
  { file: "cases.json", band: "fever-2m-to-5y", label: "fever" },
  { file: "cases-newborn.json", band: "newborn-0-to-2m", label: "newborn" },
  { file: "cases-adult.json", band: "adult-16y-plus", label: "adult" },
];

let total = 0, failed = 0;
for (const s of sets) {
  const d = JSON.parse(fs.readFileSync(path.join(__dirname, s.file), "utf8"));
  for (const c of d.cases) {
    total += 1;
    const answers = Object.assign({}, d.base, c.set);
    const res = evaluator.evaluate(data.modules[s.band], answers);
    const want = c.expect;
    let ok = res.decision === want.decision;
    if (ok && want.fired_includes) ok = (res.fired || []).includes(want.fired_includes);
    if (ok && want.reason) ok = res.reason === want.reason;
    if (!ok) {
      failed += 1;
      console.log("FAIL", s.label, c.name, JSON.stringify({ got: res.decision, fired: res.fired, reason: res.reason }));
    }
  }
  console.log(s.label, "checked");
}

// routing checks
const routing = [
  { answers: { age_days: 5 }, band: "newborn-0-to-2m" },
  { answers: { age_months: 30 }, band: "fever-2m-to-5y" },
  { answers: { age_months: 360 }, band: "adult-16y-plus" },
  { answers: { age_months: 800 }, band: "adult-16y-plus" },
];
for (const r of routing) {
  total += 1;
  const picked = evaluator.pickBand(data.registry, r.answers.age_months !== undefined ? r.answers.age_months : Math.floor(r.answers.age_days / 30));
  if (!picked || picked.id !== r.band) {
    failed += 1;
    console.log("FAIL routing", JSON.stringify(r), "->", picked && picked.id);
  }
}
total += 1;
const child = evaluator.pickBand(data.registry, 100);
if (!child) { failed += 1; console.log("FAIL routing 100 months returned null (expected declared band)"); }

console.log(`\n${total - failed}/${total} passed`);
process.exit(failed ? 1 : 0);
