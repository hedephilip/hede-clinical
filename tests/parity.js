const fs = require("fs");
const path = require("path");
const evaluator = require("../app/evaluator.js");

const root = path.resolve(__dirname, "..");
const module_ = JSON.parse(fs.readFileSync(path.join(root, "rules", "imci-2014-fever-2m-to-5y.json"), "utf8"));
const data = JSON.parse(fs.readFileSync(path.join(__dirname, "cases.json"), "utf8"));

let failed = 0;
for (const c of data.cases) {
  const answers = Object.assign({}, data.base, c.set);
  const res = evaluator.evaluate(module_, answers);
  const want = c.expect;
  let ok = res.decision === want.decision;
  if (ok && want.fired_includes) ok = (res.fired || []).includes(want.fired_includes);
  if (ok && want.reason) ok = res.reason === want.reason;
  if (!ok) {
    failed += 1;
    console.log("FAIL", c.name, JSON.stringify({ got: res.decision, fired: res.fired, reason: res.reason }));
  } else {
    console.log("ok  ", c.name, "->", res.decision, (res.fired || []).join(","));
  }
}
console.log(`\n${data.cases.length - failed}/${data.cases.length} passed`);
process.exit(failed ? 1 : 0);
