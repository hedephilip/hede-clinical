/* Hede evaluator — deterministic port of engine/engine.py. No model, no network. */
(function (root) {
  const RANK = { pink: 0, yellow: 1, green: 2 };

  function cond(c, facts) {
    const v = facts[c.fact];
    if (v === undefined || v === null) throw new Error("missing:" + c.fact);
    if ("is" in c) return v === c.is;
    if ("in" in c) return c.in.indexOf(v) !== -1;
    if ("gte" in c) return v >= c.gte;
    if ("lte" in c) return v <= c.lte;
    throw new Error("bad condition");
  }

  function withDerived(module, facts) {
    const e = Object.assign({}, facts);
    (module.derived || []).forEach(function (d) {
      const names = d.any_of;
      if (names.every((n) => e[n] !== undefined && e[n] !== null)) {
        e[d.name] = names.some((n) => !!e[n]);
      }
    });
    return e;
  }

  function fires(rule, facts) {
    const w = rule.when;
    if (w.all && !w.all.every((c) => cond(c, facts))) return false;
    if (w.any && !w.any.some((c) => cond(c, facts))) return false;
    return true;
  }

  function evaluable(rule, facts) {
    return rule.requires.every((n) => facts[n] !== undefined && facts[n] !== null);
  }

  function evaluate(module, answers) {
    const age = answers.age_months;
    const band = module.age_band;
    if (age === undefined || age === null) {
      return { decision: "cannot_tell", reason: "age_missing", fired: [], unevaluable: [] };
    }
    if (age < band.min_months || age > band.max_months) {
      return {
        decision: "refuse_out_of_scope",
        reason: "age " + age + " months outside this module (" + band.min_months + "-" + band.max_months + " months)",
        fired: [], unevaluable: [], route: "escalate"
      };
    }
    const facts = withDerived(module, answers);
    const fired = [], unevaluable = [];
    module.rules.forEach(function (rule) {
      if (!evaluable(rule, facts)) {
        unevaluable.push({ rule_id: rule.rule_id, missing: rule.requires.filter((n) => facts[n] === undefined || facts[n] === null) });
        return;
      }
      if (fires(rule, facts)) fired.push(rule);
    });

    if (!fired.length) {
      return {
        decision: "cannot_tell",
        reason: unevaluable.length ? "inputs_missing" : "no_rule_fired",
        fired: [], unevaluable: unevaluable, route: "escalate"
      };
    }
    fired.sort((a, b) => (RANK[a.severity] - RANK[b.severity]) || a.rule_id.localeCompare(b.rule_id));
    const top = fired[0].severity;
    const unevalIds = new Set(unevaluable.map((u) => u.rule_id));
    for (const rule of module.rules) {
      if (unevalIds.has(rule.rule_id) && RANK[rule.severity] < RANK[top]) {
        return {
          decision: "cannot_tell",
          reason: "more_severe_rule_unevaluable",
          blocking: Array.from(unevalIds).sort(),
          fired: fired.map((r) => r.rule_id),
          unevaluable: unevaluable, route: "escalate"
        };
      }
    }
    return {
      decision: top,
      classifications: fired.map((r) => ({
        rule_id: r.rule_id, classification: r.classification, severity: r.severity,
        actions: r.actions, source: r.source
      })),
      fired: fired.map((r) => r.rule_id),
      unevaluable: unevaluable,
      route: top === "pink" ? "urgent_referral" : "treat_and_review",
      clinical_signoff: fired.every((r) => r.clinical_signoff)
    };
  }

  const api = { evaluate: evaluate };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (root) root.HedeEvaluator = api;
})(typeof window !== "undefined" ? window : globalThis);
