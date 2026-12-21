/* Hede evaluator — deterministic port of engine/engine.py. No model, no network.
   Supports: all/any conditions, is/in/gte/lte/lt/gt, derived exprs, count_of,
   day-based bands, and routing across modules by age. */
(function (root) {
  const RANK = { pink: 0, yellow: 1, green: 2 };

  function cond(c, facts) {
    const v = facts[c.fact];
    if (v === undefined || v === null) throw new Error("missing:" + c.fact);
    if ("is" in c) return v === c.is;
    if ("in" in c) return c.in.indexOf(v) !== -1;
    if ("gte" in c) return v >= c.gte;
    if ("lte" in c) return v <= c.lte;
    if ("lt" in c) return v < c.lt;
    if ("gt" in c) return v > c.gt;
    throw new Error("bad condition");
  }

  function present(facts, name) {
    return facts[name] !== undefined && facts[name] !== null;
  }

  function withDerived(module, facts) {
    const e = Object.assign({}, facts);
    (module.derived || []).forEach(function (d) {
      if (d.expr) {
        const expr = d.expr;
        const conds = [].concat(expr.all || [], expr.any || []);
        if (!conds.every(function (c) { return present(e, c.fact); })) return;
        let ok = true;
        if (expr.all) ok = ok && expr.all.every(function (c) { return cond(c, e); });
        if (expr.any) ok = ok && expr.any.some(function (c) { return cond(c, e); });
        e[d.name] = ok;
        return;
      }
      if (d.count_of) {
        if (!d.count_of.every(function (n) { return present(e, n); })) return;
        const found = d.count_of.filter(function (n) { return e[n] === true; }).length;
        e[d.name] = found >= d.at_least;
        return;
      }
      if (d.any_of) {
        if (!d.any_of.every(function (n) { return present(e, n); })) return;
        e[d.name] = d.any_of.some(function (n) { return !!e[n]; });
      }
    });
    return e;
  }

  function fires(rule, facts) {
    const w = rule.when;
    if (w.all && !w.all.every(function (c) { return cond(c, facts); })) return false;
    if (w.any && !w.any.some(function (c) { return cond(c, facts); })) return false;
    return true;
  }

  function evaluable(rule, facts) {
    return rule.requires.every(function (n) { return present(facts, n); });
  }

  function evaluate(module, answers) {
    const band = module.age_band;
    const bandDays = module.age_band_days;
    if (bandDays) {
      const ageD = answers.age_days;
      if (ageD === undefined || ageD === null) {
        return { decision: "cannot_tell", reason: "age_missing", fired: [], unevaluable: [] };
      }
      if (ageD < bandDays.min_days || ageD > bandDays.max_days) {
        return { decision: "refuse_out_of_scope", reason: "age " + ageD + " days outside this module", fired: [], unevaluable: [], route: "escalate" };
      }
    } else {
      const age = answers.age_months;
      if (age === undefined || age === null) {
        return { decision: "cannot_tell", reason: "age_missing", fired: [], unevaluable: [] };
      }
      if (age < band.min_months || age > band.max_months) {
        return { decision: "refuse_out_of_scope", reason: "age " + age + " months outside this module", fired: [], unevaluable: [], route: "escalate" };
      }
    }

    const facts = withDerived(module, answers);
    const fired = [], unevaluable = [];
    module.rules.forEach(function (rule) {
      if (!evaluable(rule, facts)) {
        unevaluable.push({ rule_id: rule.rule_id, missing: rule.requires.filter(function (n) { return !present(facts, n); }) });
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
    fired.sort(function (a, b) { return (RANK[a.severity] - RANK[b.severity]) || a.rule_id.localeCompare(b.rule_id); });
    const top = fired[0].severity;
    const unevalIds = new Set(unevaluable.map(function (u) { return u.rule_id; }));
    for (const rule of module.rules) {
      if (unevalIds.has(rule.rule_id) && RANK[rule.severity] < RANK[top]) {
        return {
          decision: "cannot_tell",
          reason: "more_severe_rule_unevaluable",
          blocking: Array.from(unevalIds).sort(),
          fired: fired.map(function (r) { return r.rule_id; }),
          unevaluable: unevaluable, route: "escalate"
        };
      }
    }
    return {
      decision: top,
      classifications: fired.map(function (r) {
        return { rule_id: r.rule_id, classification: r.classification, severity: r.severity, actions: r.actions, source: r.source };
      }),
      fired: fired.map(function (r) { return r.rule_id; }),
      unevaluable: unevaluable,
      route: top === "pink" ? "urgent_referral" : "treat_and_review",
      clinical_signoff: fired.every(function (r) { return r.clinical_signoff; })
    };
  }

  const PRIORITY = ["newborn-0-to-2m", "fever-2m-to-5y", "child-5-to-15y", "adult-16y-plus"];

  function pickBand(registry, ageMonths) {
    const byId = {};
    (registry.modules || []).forEach(function (m) { byId[m.id] = m; });
    for (let i = 0; i < PRIORITY.length; i++) {
      const m = byId[PRIORITY[i]];
      if (m && ageMonths >= m.age_band[0] && ageMonths <= m.age_band[1]) return m;
    }
    return null;
  }

  function route(modules, registry, answers) {
    let age = answers.age_months;
    if ((age === undefined || age === null) && answers.age_days !== undefined && answers.age_days !== null) {
      age = Math.floor(answers.age_days / 30);
    }
    if (age === undefined || age === null) {
      return { decision: "cannot_tell", reason: "age_missing", fired: [], unevaluable: [] };
    }
    const band = pickBand(registry, age);
    if (!band) {
      return { decision: "refuse_out_of_scope", reason: "no_band_for_this_age", route: "escalate", fired: [], unevaluable: [] };
    }
    if (band.status !== "implemented") {
      return { decision: "refuse_out_of_scope", reason: "band '" + band.id + "' is declared but not implemented", band: band.label, route: "escalate", fired: [], unevaluable: [] };
    }
    const mod = modules[band.id];
    if (!mod) {
      return { decision: "refuse_out_of_scope", reason: "module file missing for " + band.id, route: "escalate", fired: [], unevaluable: [] };
    }
    const res = evaluate(mod, answers);
    res.band = band.label;
    return res;
  }

  const api = { evaluate: evaluate, route: route, pickBand: pickBand };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (root) root.HedeEvaluator = api;
})(typeof window !== "undefined" ? window : globalThis);
