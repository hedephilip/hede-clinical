const fs = require("fs");
const path = require("path");

global.window = {};
require("../app/labels.js");
const data = JSON.parse(
  fs.readFileSync(path.join(__dirname, "..", "app", "data.js"), "utf8")
    .replace(/^window\.HEDE_DATA\s*=\s*/, "").replace(/;\s*$/, "")
);
const ev = require("../app/evaluator.js");
const agentLib = require("../agent/agent.js");

function newAgent() {
  return agentLib.create({ data, ev, labels: window.HEDE_LABELS });
}

let pass = 0, fail = 0;
function check(name, cond, detail) {
  if (cond) { pass += 1; return; }
  fail += 1;
  console.log("FAIL " + name + (detail ? " :: " + detail : ""));
}

/* 1. age parsing from free text */
const pa = agentLib.parseAge;
check("parse 6 months", pa("6 months").months === 6);
check("parse 5 days", pa("5 days").days === 5);
check("parse 35 years", pa("35 years").months === 420);
check("parse newborn", pa("newborn").days === 0);
check("bare number rejected", pa("6") === null);
check("2 weeks", pa("2 weeks").days === 14);

/* 2. routing decisions */
let a = newAgent();
a.start();
let q = a.setAge({ months: 100 });
check("5-15 band refuses", q.kind === "refusal" && q.reason === "band_not_implemented", JSON.stringify(q).slice(0, 120));

a = newAgent();
a.start();
q = a.setAge({ days: 5 });
check("newborn asks a question", q.kind === "question", q.kind);
const PSBI_LEAVES = ["feeding", "convulsions", "severe_chest_indrawing", "temperature", "movement", "fast_breathing"];
check("first question is a danger sign", PSBI_LEAVES.indexOf(q.fact) !== -1, q.fact);

/* 3. one abnormal answer reaches an emergency without a full interview */
a = newAgent();
a.start();
let step = a.setAge({ days: 5 });
const worst = (q) => (q.options ? q.options[q.options.length - 1].value : true);
step = a.answer(step.fact, worst(step));
if (step.kind === "question") step = a.answer(step.fact, worst(step));
check("pink after one or two answers", step.kind === "result" && step.decision === "pink", step.decision + "/" + step.kind);
check("pink cites its rule", (step.fired || []).indexOf("IMCI-NB-001") !== -1, JSON.stringify(step.fired));
check("pink carries a source page", step.classifications[0].source.page > 0);
check("few questions asked", step.answered <= 2, "answered=" + step.answered);

/* 4. a well newborn needs the full set before turning green */
a = newAgent();
a.start();
step = a.setAge({ days: 10 });
let guard = 0;
while (step.kind === "question" && guard < 40) {
  let v;
  if (step.type === "boolean") v = false;
  else if (step.type === "enum") v = { feeding: "ok", temperature: "normal", movement: "normal",
                                       jaundice_onset: "none", skin_pinch: "normal" }[step.fact] || step.options[0].value;
  else v = 3;
  step = a.answer(step.fact, v);
  guard += 1;
}
check("well newborn terminates", step.kind === "result", step.kind);
check("well newborn is green or cannot_tell", step.decision === "green" || step.decision === "cannot_tell", step.decision);
check("examination did not loop forever", guard < 40, "loops=" + guard);

/* 5. missing answers are never read as normal */
a = newAgent();
a.start();
step = a.setAge({ days: 10 });
guard = 0;
while (step.kind === "question" && guard < 40) {
  step = a.answer(step.fact, null);
  guard += 1;
}
check("all-unknown ends as cannot_tell", step.decision === "cannot_tell", step.decision);
check("all-unknown list recorded", step.not_measured.length >= 1, JSON.stringify(step.not_measured));

/* 6. adult airway */
a = newAgent();
a.start();
step = a.setAge({ months: 420 });
check("adult asks a question", step.kind === "question", step.kind);
step = a.answer(step.fact, true);
check("adult abnormal speech is pink", step.kind === "result" && step.decision === "pink", step.decision);

/* 7. fever child reaches an emergency early */
a = newAgent();
a.start();
step = a.setAge({ months: 30 });
check("fever band asks", step.kind === "question", step.kind);
guard = 0;
while (step.kind === "question" && guard < 30) {
  step = a.answer(step.fact, true); // every danger sign abnormal
  guard += 1;
}
check("all-danger child goes pink", step.decision === "pink", step.decision);
check("danger interview is short", guard <= 4, "questions=" + guard);

/* 8. a record is produced */
check("record has a time and sign-off line", /HEDE DECISION RECORD/.test(step.record) && /clinical sign-off: NO/.test(step.record));
check("record mentions no network", /no network/.test(step.record));
check("trace records tool calls", step.trace.length >= 2, JSON.stringify(step.trace.map(t => t.tool)));

/* 9. a number outside its range is sent back, not stored */
{
  const a = newAgent();
  a.start();
  a.setAge({ days: 913, months: 30 });
  const bad = a.answer("fever_days", -3);
  check("negative days rejected", bad.kind === "invalid", bad.kind);
  check("rejected value is not stored", a.state().answers.fever_days === undefined, String(a.state().answers.fever_days));
  check("400 days rejected", a.answer("fever_days", 400).kind === "invalid");
  check("a fraction is rejected", a.answer("fever_days", 2.5).kind === "invalid");
  const ok = a.answer("fever_days", 2);
  check("a valid number is accepted", ok.kind === "question" || ok.kind === "result", ok.kind);
  check("valid number is stored", a.state().answers.fever_days === 2, String(a.state().answers.fever_days));
}

console.log(`\n${pass}/${pass + fail} passed`);
process.exit(fail ? 1 : 0);
