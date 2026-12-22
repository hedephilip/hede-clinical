/* Hede agent — the triage loop that sits in front of the deterministic engine.

   It is an agent, not a chat wrapper: it has a goal (reach a defensible routing
   decision), it chooses its own next action, it calls the rule engine as a
   tool, and it stops early when an emergency is established.

   There is no language model here, on purpose. The runtime is offline and the
   clinical output must be reproducible from the answers alone. What the agent
   adds is the loop: which question to ask next, when it is allowed to stop,
   and what it must refuse to answer. */
(function (root, factory) {
  var api = factory();
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (root) root.HedeAgent = api;
})(typeof window !== "undefined" ? window : globalThis, function () {
  // How much a question is worth asking, by the severity of the rule it unlocks.
  var SEVW = { pink: 60, yellow: 6, green: 1 };

  // Plausible whole-number ranges for numeric findings. Outside the range the
  // answer is rejected and the question is asked again; it is never stored and
  // never read as a value. Bounds are a data-entry guard, not a clinical cutoff.
  var RANGES = { fever_days: { min: 0, max: 30, unit: "days" } };

  function parseAge(text) {
    var t = String(text || "").toLowerCase().trim();
    if (/^(newborn|new born|birth|at birth)$/.test(t)) return { days: 0, months: 0 };
    var m = t.match(/(\d+(?:\.\d+)?)\s*(days?|d|weeks?|wks?|w|months?|mos?|mo|m|years?|yrs?|y)\b/);
    if (!m) return null;
    var n = parseFloat(m[1]), u = m[2];
    if (/^d/.test(u)) return { days: Math.round(n), months: Math.floor(n / 30) };
    if (/^w/.test(u)) { var d = Math.round(n * 7); return { days: d, months: Math.floor(d / 30) }; }
    if (/^y/.test(u)) return { days: Math.round(n * 365), months: Math.round(n * 12) };
    return { days: Math.round(n * 30.44), months: Math.round(n) };
  }

  function create(opts) {
    var data = opts.data, EV = opts.ev, L = opts.labels;
    var s = null;

    function labelOf(name) {
      var e = L.label[name];
      return e ? e[0] : String(name).replace(/_/g, " ");
    }

    function factsOf(rule) {
      var names = [];
      var w = rule.when || {};
      [].concat(w.all || [], w.any || []).forEach(function (c) { names.push(c.fact); });
      (rule.requires || []).forEach(function (n) { if (names.indexOf(n) === -1) names.push(n); });
      return names;
    }

    var derivedBy = {};

    /* A sign the agent may ask about, as opposed to one it computes. */
    function askable(name) {
      return s.mod.facts.some(function (f) { return f.name === name; });
    }

    /* Expand a computed sign down to the facts a person can actually report. */
    function leaves(name, seen) {
      if (askable(name)) return [name];
      var d = derivedBy[name];
      if (!d) return [];
      seen = seen || {};
      if (seen[name]) return [];
      seen[name] = true;
      var deps = [];
      if (d.expr) {
        [].concat(d.expr.all || [], d.expr.any || []).forEach(function (c) { deps.push(c.fact); });
      } else if (d.count_of) {
        deps = d.count_of.slice();
      } else if (d.any_of) {
        deps = d.any_of.slice();
      }
      var out = [];
      deps.forEach(function (n) {
        leaves(n, seen).forEach(function (x) { if (out.indexOf(x) === -1) out.push(x); });
      });
      return out;
    }

    function log(tool, args, result) {
      if (s) s.log.push({ tool: tool, args: args, result: result });
    }

    /* Tools the agent is allowed to call. Nothing else touches the answers. */
    var tools = {
      route_band: function (months) {
        var band = EV.pickBand(data.registry, months);
        log("route_band", { age_months: months }, band ? { band: band.id, status: band.status } : null);
        return band;
      },
      evaluate_rules: function () {
        var res = EV.evaluate(s.mod, s.answers);
        log("evaluate_rules", { answered: Object.keys(s.answers).length }, { decision: res.decision });
        return res;
      },
      cite: function (ruleId) {
        var rule = s.mod.rules.filter(function (r) { return r.rule_id === ruleId; })[0];
        if (!rule) return null;
        log("cite", { rule_id: ruleId }, { page: rule.source.page });
        return rule.source;
      }
    };

    /* Which unanswered fact buys the most certainty? Severe rules first,
       and a fact that alone decides a rule is worth more than a shared one. */
    function nextFact(res) {
      var fired = {};
      (res.fired || []).forEach(function (id) { fired[id] = true; });
      var score = {}, pick = null;
      s.mod.rules.forEach(function (rule) {
        if (fired[rule.rule_id]) return;
        var need = [];
        factsOf(rule).forEach(function (name) {
          leaves(name).forEach(function (n) {
            if (need.indexOf(n) === -1) need.push(n);
          });
        });
        var unknown = need.filter(function (n) {
          if (s.asked[n]) return false;
          return s.answers[n] === undefined || s.answers[n] === null;
        });
        if (!unknown.length) return;
        var weight = SEVW[rule.severity] * (unknown.length === 1 ? 3 : 1);
        unknown.forEach(function (n) {
          score[n] = (score[n] || 0) + weight;
        });
      });
      var best = 0;
      Object.keys(score).forEach(function (n) {
        if (score[n] > best) { best = score[n]; pick = n; }
      });
      return pick;
    }

    function question(name) {
      var fact = s.mod.facts.filter(function (f) { return f.name === name; })[0] || {};
      var meta = L.label[name] || [labelOf(name), null];
      var q = {
        kind: "question",
        fact: name,
        text: meta[0],
        type: fact.type,
        band: s.band.label,
        bandId: s.band.id,
        asked: Object.keys(s.asked).filter(function (k) {
          return k !== "age_days" && k !== "age_months";
        }).length
      };
      if (fact.type === "enum") {
        var labels = meta[1] || {};
        q.options = fact.values.map(function (v) { return { value: v, label: labels[v] || v }; });
      } else if (fact.type === "boolean") {
        q.options = [{ value: true, label: "Yes" }, { value: false, label: "No" }];
      }
      if (q.type !== "integer") s.asked[name] = true;
      return q;
    }

    function result(res) {
      var out = {
        kind: "result",
        decision: res.decision,
        band: s.band.label,
        route: res.route,
        reason: res.reason || null,
        fired: res.fired || [],
        classifications: (res.classifications || []).map(function (c) {
          return {
            rule_id: c.rule_id,
            classification: c.classification,
            severity: c.severity,
            actions: c.actions,
            source: tools.cite(c.rule_id)
          };
        }),
        missing: (res.unevaluable || []).map(function (u) { return { rule_id: u.rule_id, missing: u.missing }; }),
        not_measured: Object.keys(s.answers).filter(function (k) { return s.answers[k] === null; }).concat([]),
        answered: Object.keys(s.answers).filter(function (k) {
          return k !== "age_days" && k !== "age_months";
        }).length,
        clinical_signoff: !!res.clinical_signoff,
        trace: s.log,
        record: record(res)
      };
      return out;
    }

    function refusal(reason, text) {
      return { kind: "refusal", reason: reason, text: text, band: s.band ? s.band.label : null, trace: s.log };
    }

    /* A plain-text record a health worker can copy or hand to a supervisor. */
    function record(res) {
      var lines = [];
      lines.push("HEDE DECISION RECORD");
      lines.push("time: " + new Date().toISOString());
      lines.push("age: " + s.age.days + " days / " + s.age.months + " months");
      lines.push("band: " + s.band.label + " (" + s.band.id + ")");
      lines.push("decision: " + res.decision + (res.reason ? " (" + res.reason + ")" : ""));
      if (res.classifications && res.classifications.length) {
        res.classifications.forEach(function (c) {
          lines.push("  " + c.severity.toUpperCase() + " " + c.rule_id + ": " + c.classification);
          lines.push("    source: " + c.source.document + " " + c.source.edition +
                     ", p." + c.source.page + ", " + c.source.row + " (" + c.source.licence + ")");
          c.actions.forEach(function (a) { lines.push("    action: " + a); });
        });
      }
      var AGE = { age_days: 1, age_months: 1 };
      var answered = Object.keys(s.answers).filter(function (k) { return s.answers[k] !== null && !AGE[k]; });
      lines.push("answers:");
      answered.forEach(function (k) { lines.push("  " + k + " = " + s.answers[k]); });
      var nm = Object.keys(s.answers).filter(function (k) { return s.answers[k] === null && !AGE[k]; });
      if (nm.length) lines.push("not measured: " + nm.join(", "));
      lines.push("clinical sign-off: " + (res.clinical_signoff ? "yes" : "NO - review only"));
      lines.push("no network was used to produce this record");
      return lines.join("\n");
    }

    function advance() {
      var res = tools.evaluate_rules();
      if (res.decision === "refuse_out_of_scope") {
        return refusal("out_of_scope", "This age is outside the band I can assess.");
      }
      if (res.decision === "pink" || res.decision === "yellow" || res.decision === "green") {
        return result(res);
      }
      var next = nextFact(res);
      if (next) return question(next);
      return result(res);
    }

    return {
      start: function () {
        s = { age: null, band: null, mod: null, answers: {}, asked: {}, log: [] };
        return { kind: "ask_age", text: "How old is the patient? Days, weeks, months or years all work." };
      },
      setAge: function (age) {
        var days = age.days, months = age.months;
        if (days === undefined || days === null) days = Math.round(months * 30.44);
        if (months === undefined || months === null) months = Math.floor(days / 30);
        s.age = { days: days, months: months };
        var band = tools.route_band(months);
        if (!band) return refusal("no_band_for_age", "No age band covers " + months + " months. Routing to a health worker.");
        if (band.status !== "implemented") {
          s.band = band;
          return refusal("band_not_implemented",
            band.label + " is declared but not implemented. I will not approximate it with another band's rules.");
        }
        s.band = band;
        s.mod = data.modules[band.id];
        derivedBy = {};
        (s.mod.derived || []).forEach(function (d) { derivedBy[d.name] = d; });
        s.answers.age_days = days;
        s.answers.age_months = months;
        s.asked.age_days = true;
        s.asked.age_months = true;
        return advance();
      },
      answer: function (fact, value) {
        // A number outside its plausible range is sent back, not recorded.
        if (value !== null && value !== undefined && RANGES[fact]) {
          var r = RANGES[fact];
          var ok = typeof value === "number" && isFinite(value) && Math.floor(value) === value &&
            value >= r.min && value <= r.max;
          if (!ok) {
            return {
              kind: "invalid",
              fact: fact,
              text: "Enter a whole number of " + r.unit + " between " + r.min + " and " + r.max + ".",
              value: value
            };
          }
        }
        s.answers[fact] = value;
        s.asked[fact] = true;
        return advance();
      },
      state: function () { return s; }
    };
  }

  return { create: create, parseAge: parseAge };
});
