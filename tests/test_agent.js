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

/* 9. no dead question: every fact a module declares is read by some rule, either
   directly or through a derived sign. A declared fact that no rule reads is a
   field that asks a health worker for information and ignores the answer. */
{
  const AGE_FACTS = new Set(["age_days", "age_months"]);
  Object.keys(data.modules).forEach(function (mid) {
    const m = data.modules[mid];
    const derived = {};
    (m.derived || []).forEach(function (d) { derived[d.name] = d; });
    const used = new Set();
    function mark(name, seen) {
      if (used.has(name)) return;
      used.add(name);
      const d = derived[name];
      if (!d) return;
      seen = seen || {};
      if (seen[name]) return;
      seen[name] = true;
      let deps = [];
      if (d.expr) deps = [].concat(d.expr.all || [], d.expr.any || []).map(function (c) { return c.fact; });
      else if (d.count_of) deps = d.count_of.slice();
      else if (d.any_of) deps = d.any_of.slice();
      deps.forEach(function (n) { mark(n, seen); });
    }
    m.rules.forEach(function (r) {
      const w = r.when || {};
      [].concat(w.all || [], w.any || []).forEach(function (c) { mark(c.fact); });
      (r.requires || []).forEach(function (n) { mark(n); });
    });
    const dead = m.facts.map(function (f) { return f.name; }).filter(function (n) {
      return !AGE_FACTS.has(n) && !used.has(n) && !(m.gate && m.gate.fact === n);
    });
    check(mid + ": every declared fact is read by a rule", dead.length === 0, dead.join(","));
  });
}

/* 10. a chart is applied only when its entry sign is confirmed: the fever chart
   asks about fever first and refuses a child without fever, or with fever not
   measured, instead of classifying with a chart that does not apply. */
{
  let a = newAgent();
  a.start();
  let step = a.setAge({ months: 30 });
  check("fever band asks the chart's entry sign first", step.kind === "question" && step.fact === "fever", step.kind + ":" + step.fact);
  step = a.answer("fever", false);
  check("no fever is refused, not classified", step.kind === "refusal" && step.reason === "chart_not_applicable", step.kind + ":" + step.reason);
  check("the refusal explains the missing chart", /no chart|fever chart/i.test(step.text || ""), step.text);

  a = newAgent();
  a.start();
  a.setAge({ months: 30 });
  step = a.answer("fever", null);
  check("unmeasured fever is refused, not assumed", step.kind === "refusal" && step.reason === "chart_not_confirmed", step.kind + ":" + step.reason);
}

/* 11. form view: nothing is pre-selected. A finding the form fills in itself is
   an observation nobody made, which is the defect the agent path never had. */
{
  const defaults = window.HEDE_LABELS.defaults || {};
  check("form view has no pre-selected findings", Object.keys(defaults).length === 0, JSON.stringify(defaults));
  check("labels exist for every fact the form renders",
    Object.keys(data.modules).every(function (mid) {
      return data.modules[mid].facts.every(function (f) {
        return f.name === "age_days" || f.name === "age_months" || !!window.HEDE_LABELS.label[f.name];
      });
    }));
}

/* 12. fever duration: the chart's "more than 7 days" instruction is asked, and
   while it is unmeasured it blocks a green fever answer. */
{
  let a = newAgent();
  a.start();
  let step = a.setAge({ months: 30 });
  step = a.answer("fever", true);
  let askedDuration = false;
  guard = 0;
  while (step.kind === "question" && guard < 30) {
    if (step.fact === "fever_days") { askedDuration = true; break; }
    let v;
    if (step.type === "boolean") v = false;
    else if (step.type === "enum") v = { malaria_risk: "none", malaria_test: "negative" }[step.fact] || step.options[0].value;
    else v = 2;
    step = a.answer(step.fact, v);
    guard += 1;
  }
  check("the duration question is asked", askedDuration, step.kind + ":" + step.fact);
  step = a.answer("fever_days", 8);
  check("more than 7 days of fever refers for assessment",
    step.kind === "result" && step.decision === "yellow" && (step.fired || []).indexOf("IMCI-FV-011") !== -1,
    step.decision + ":" + JSON.stringify(step.fired));
  check("the duration rule cites page 8", step.classifications.some(function (c) {
    return c.rule_id === "IMCI-FV-011" && c.source.page === 8;
  }));

  a = newAgent();
  a.start();
  step = a.setAge({ months: 30 });
  step = a.answer("fever", true);
  guard = 0;
  while (step.kind === "question" && guard < 30) {
    if (step.fact === "fever_days") break;
    let v;
    if (step.type === "boolean") v = false;
    else if (step.type === "enum") v = { malaria_risk: "none", malaria_test: "negative" }[step.fact] || step.options[0].value;
    else v = 2;
    step = a.answer(step.fact, v);
    guard += 1;
  }
  step = a.answer("fever_days", null);
  guard = 0;
  while (step.kind === "question" && guard < 30) {
    let v;
    if (step.type === "boolean") v = false;
    else if (step.type === "enum") v = { malaria_risk: "none", malaria_test: "negative" }[step.fact] || step.options[0].value;
    else v = 2;
    step = a.answer(step.fact, v);
    guard += 1;
  }
  check("unmeasured duration is not read as short", step.kind === "result" && step.decision === "cannot_tell", step.kind + ":" + step.decision);
}

console.log(`\n${pass}/${pass + fail} passed`);
process.exit(fail ? 1 : 0);

