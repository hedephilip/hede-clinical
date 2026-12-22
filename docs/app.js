/* Hede web app — thin UI over the deterministic agent. No network, no model. */
(function () {
  var D = window.HEDE_DATA, EV = window.HedeEvaluator, L = window.HEDE_LABELS, A = window.HedeAgent;
  var stage = document.getElementById("stage");
  var bar = document.getElementById("bar");
  var hero = document.getElementById("hero");

  var age = null, history = [], agent = null, current = null, auto = false;

  // The most abnormal option per finding, used only by judge demos.
  var WORST = {
    feeding: "not_able", temperature: "high", movement: "none",
    jaundice_onset: "under_24h", skin_pinch: "very_slow", avpu: "unresponsive",
    malaria_risk: "high", malaria_test: "positive", speech_abnormal: "yes"
  };

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function fresh() { agent = A.create({ data: D, ev: EV, labels: L }); agent.start(); }
  function setBar(f) { bar.style.width = Math.max(0, Math.min(1, f)) * 100 + "%"; }
  function running(on) { document.body.classList.toggle("running", !!on); }

  /* ---------- age ---------- */
  function renderAge() {
    age = null; history = []; current = null; auto = false;
    fresh(); running(false); setBar(0);

    stage.innerHTML =
      '<div class="kicker"><span class="dot"></span>Step 1 · age</div>' +
      '<h2 class="q" id="qtitle" tabindex="-1">How old is the patient?</h2>' +
      '<p class="sub">Age picks the clinical method. Bands are not interchangeable, so a missing band is refused rather than borrowed.</p>' +
      '<div class="age-row">' +
        '<input id="ageInput" type="number" inputmode="decimal" min="0" step="any" placeholder="e.g. 5" aria-label="Age">' +
        '<div class="seg" role="group" aria-label="Age unit">' +
          '<button type="button" data-unit="days" aria-pressed="false">days</button>' +
          '<button type="button" data-unit="weeks" aria-pressed="false">weeks</button>' +
          '<button type="button" data-unit="months" aria-pressed="true">months</button>' +
          '<button type="button" data-unit="years" aria-pressed="false">years</button>' +
        '</div>' +
        '<button class="btn primary" id="go" type="button">Start</button>' +
      '</div>' +
      '<div class="chips">' +
        '<button class="chip" type="button" data-age="5 days">Newborn · 5 days</button>' +
        '<button class="chip" type="button" data-age="6 months">Infant · 6 months</button>' +
        '<button class="chip" type="button" data-age="30 months">Child · 30 months</button>' +
        '<button class="chip" type="button" data-age="10 years">Child · 10 years</button>' +
        '<button class="chip" type="button" data-age="35 years">Adult · 35 years</button>' +
      '</div>';

    var input = document.getElementById("ageInput");
    var unit = "months";

    stage.querySelectorAll(".seg button").forEach(function (b) {
      b.addEventListener("click", function () {
        unit = b.dataset.unit;
        stage.querySelectorAll(".seg button").forEach(function (x) {
          x.setAttribute("aria-pressed", x === b ? "true" : "false");
        });
        input.focus();
      });
    });

    document.getElementById("go").addEventListener("click", function () {
      var v = parseFloat(input.value);
      if (isNaN(v) || v < 0) { input.style.borderColor = "var(--pink)"; input.focus(); return; }
      submitAge(toAge(v, unit));
    });
    input.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); document.getElementById("go").click(); } });

    stage.querySelectorAll(".chip").forEach(function (c) {
      c.addEventListener("click", function () {
        var parsed = A.parseAge(c.dataset.age);
        if (parsed) submitAge(parsed);
      });
    });

    input.focus();
  }

  function toAge(v, unit) {
    if (unit === "days") return { days: Math.round(v), months: Math.floor(v / 30) };
    if (unit === "weeks") return { days: Math.round(v * 7), months: Math.floor(v * 7 / 30) };
    if (unit === "years") return { days: Math.round(v * 365), months: Math.round(v * 12) };
    return { days: Math.round(v * 30.44), months: Math.round(v) };
  }

  function submitAge(a) {
    age = a; history = []; running(true); fresh();
    current = agent.setAge(a);
    render();
  }

  /* ---------- questions ---------- */
  function bandTotal(q) {
    var mod = D.modules[q.bandId];
    if (!mod) return 20;
    return Math.max(1, mod.facts.filter(function (f) {
      return f.name !== "age_days" && f.name !== "age_months";
    }).length);
  }

  function renderQuestion(q) {
    var band = D.modules[q.bandId] || null;
    setBar((q.asked + 1) / bandTotal(q));

    var html =
      '<div class="kicker"><span class="dot"></span>Step 2 · ' + esc(q.band) + '</div>' +
      '<h2 class="q" id="qtitle" tabindex="-1">' + esc(q.text) + '</h2>';

    if (q.options) {
      html += '<p class="sub">Question ' + (q.asked + 1) + ' · choose what you see. Nothing is assumed if you skip.</p>' +
              '<div class="options" role="group" aria-labelledby="qtitle">';
      q.options.forEach(function (o) {
        html += '<button class="opt" type="button" data-v="' + esc(String(o.value)) + '" data-label="' + esc(o.label) + '">' +
                '<span class="bullet" aria-hidden="true"></span>' + esc(o.label) + '</button>';
      });
      html += '<button class="opt skip" type="button" data-skip="1"><span class="bullet" aria-hidden="true"></span>Not measured</button>';
      html += '</div>';
    } else {
      html += '<p class="sub">Question ' + (q.asked + 1) + ' · a number, or skip it.</p>' +
              '<div class="numeric">' +
                '<input id="numInput" type="number" inputmode="numeric" min="0" step="1" aria-label="' + esc(q.text) + '">' +
                '<button class="btn primary" type="button" id="numGo">Enter</button>' +
                '<button class="btn ghost" type="button" id="numSkip">Not measured</button>' +
              '</div>' +
              '<p class="sub" id="numErr" role="alert" style="color:var(--pink);margin:8px 0 0"></p>';
    }

    html += '<div class="qfoot"><span class="tiny">' + esc(q.band) + ' · rule set ' + esc(q.bandId) + '</span><span class="spacer"></span>' +
            (history.length ? '<button class="btn ghost" type="button" id="back">Back</button>' : '') +
            '<button class="btn ghost" type="button" id="restart">New assessment</button></div>';

    stage.innerHTML = html;

    if (q.options) {
      stage.querySelectorAll(".opt").forEach(function (b) {
        b.addEventListener("click", function () {
          if (b.dataset.skip) answer(q.fact, null, "Not measured");
          else answer(q.fact, parseValue(b.dataset.v), b.dataset.label);
        });
      });
    } else {
      var num = document.getElementById("numInput");
      document.getElementById("numGo").addEventListener("click", function () {
        if (num.value === "") { num.style.borderColor = "var(--pink)"; num.focus(); return; }
        answer(q.fact, Number(num.value), num.value);
      });
      document.getElementById("numSkip").addEventListener("click", function () { answer(q.fact, null, "Not measured"); });
      num.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); document.getElementById("numGo").click(); } });
      num.focus();
    }

    var back = document.getElementById("back");
    if (back) back.addEventListener("click", undo);
    document.getElementById("restart").addEventListener("click", renderAge);

    var t = document.getElementById("qtitle");
    if (t) t.focus({ preventScroll: true });
  }

  function parseValue(v) {
    if (v === "true") return true;
    if (v === "false") return false;
    return v;
  }

  function answer(fact, value, label) {
    var next = agent.answer(fact, value);
    if (next.kind === "invalid") {
      var err = document.getElementById("numErr");
      if (err) err.textContent = next.text;
      var box = document.getElementById("numInput");
      if (box) { box.style.borderColor = "var(--pink)"; box.focus(); }
      return;
    }
    history.push({ fact: fact, value: value, label: label });
    current = next;
    render();
  }

  function undo() {
    if (!history.length || !age) return;
    history.pop();
    fresh();
    current = agent.setAge(age);
    history.forEach(function (h) { current = agent.answer(h.fact, h.value); });
    render();
  }

  /* ---------- result ---------- */
  var TONE = { pink: "pink", yellow: "yellow", green: "green" };

  function renderResult(r) {
    setBar(1);
    var html = '<div class="kicker"><span class="dot"></span>Step 3 · decision' + (auto ? ' · judge demo' : '') + '</div>';

    if (auto && history.length) {
      html += '<p class="sub" style="margin-bottom:12px">Demo: the findings were filled automatically with the most abnormal option, to show the shortest path. Nothing here is a real patient.</p>';
    }

    if (r.kind === "refusal") {
      html +=
        '<div class="verdict">' +
          '<div class="tag">Refused</div>' +
          '<div class="big">Not answered — referred to a health worker</div>' +
          '<p style="margin:10px 0 0">' + esc(r.text) + '</p>' +
          '<div class="cite"><b>' + esc(r.reason) + '</b> · no rule set was borrowed for this age</div>' +
        '</div>';
      return finish(html, r, "refuse");
    }

    if (r.decision === "cannot_tell") {
      var why = r.reason === "more_severe_rule_unevaluable"
        ? "A more serious rule could not be checked: " + (r.missing || []).map(function (m) { return m.rule_id; }).join(", ") + "."
        : (r.reason === "inputs_missing" ? "Some findings were not measured." : "No rule matched the findings given.");
      html +=
        '<div class="verdict">' +
          '<div class="tag">Cannot tell</div>' +
          '<div class="big">Escalate — this build will not guess</div>' +
          '<p style="margin:10px 0 0">' + esc(why) + ' A missing finding is never read as a normal one.</p>' +
          '<div class="cite"><b>' + esc(r.reason) + '</b> · band ' + esc(r.band) + ' · route: refer to a health worker</div>' +
        '</div>';
      return finish(html, r, "cannot_tell");
    }

    (r.classifications || []).forEach(function (c) {
      var s = c.source || {};
      html +=
        '<div class="verdict ' + (TONE[c.severity] || "") + '">' +
          '<div class="tag">' + esc(c.severity) + '</div>' +
          '<div class="big">' + esc(c.classification) + '</div>' +
          '<ul>' + (c.actions || []).map(function (a) { return '<li>' + esc(a) + '</li>'; }).join("") + '</ul>' +
          '<div class="cite"><b>' + esc(c.rule_id) + '</b> · ' + esc(s.document || "") + ' ' + esc(s.edition || "") +
            ', p.' + esc(s.page) + ' · ' + esc(s.row || "") + ' · ' + esc(s.licence || "") + '</div>' +
        '</div>';
    });

    if (history.length) {
      html += '<div class="chips" style="margin-top:14px">' + history.map(function (h) {
        var name = (L.label[h.fact] && L.label[h.fact][0]) ? L.label[h.fact][0] : h.fact.replace(/_/g, " ");
        return '<span class="chip static">' + esc(name) + ": " + esc(h.label) + "</span>";
      }).join("") + '</div>';
    }

    html += '<div class="metarow">' +
      '<span class="meta">band <b>' + esc(r.band) + '</b></span>' +
      '<span class="meta">route <b>' + esc(r.route) + '</b></span>' +
      '<span class="meta">asked <b>' + r.answered + '</b></span>' +
      '<span class="meta">rules fired <b>' + esc((r.fired || []).join(", ")) + '</b></span>' +
      '<span class="meta">sign-off <b>' + (r.clinical_signoff ? "yes" : "no") + '</b></span>' +
      '</div>';

    return finish(html, r, r.decision);
  }

  function finish(html, r, tone) {
    if (r.record) {
      html +=
        '<details class="sheet"><summary>Decision record</summary>' +
          '<pre id="recText">' + esc(r.record) + '</pre>' +
          '<div class="sheet-actions">' +
            '<button class="btn ghost" type="button" id="copyRec">Copy</button>' +
            '<button class="btn ghost" type="button" id="saveRec">Save .txt</button>' +
          '</div>' +
        '</details>';
    }
    if (r.trace && r.trace.length) {
      html +=
        '<details class="sheet"><summary>How the agent got here · ' + r.trace.length + ' tool calls</summary>' +
          '<pre>' + esc(r.trace.map(function (t) {
            return t.tool + "(" + JSON.stringify(t.args) + ") → " + JSON.stringify(t.result);
          }).join("\n")) + '</pre>' +
        '</details>';
    }
    html += '<div class="row">' +
      '<button class="btn primary" type="button" id="again">New assessment</button>' +
      (history.length ? '<button class="btn ghost" type="button" id="back">Change last answer</button>' : '') +
      '</div>';

    stage.innerHTML = html;

    var copy = document.getElementById("copyRec");
    if (copy) copy.addEventListener("click", function () {
      if (navigator.clipboard) navigator.clipboard.writeText(r.record);
      copy.textContent = "Copied";
      setTimeout(function () { copy.textContent = "Copy"; }, 1600);
    });
    var save = document.getElementById("saveRec");
    if (save) save.addEventListener("click", function () {
      var blob = new Blob([r.record], { type: "text/plain" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "hede-decision-record.txt";
      a.click();
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
    });
    document.getElementById("again").addEventListener("click", renderAge);
    var back = document.getElementById("back");
    if (back) back.addEventListener("click", undo);
  }

  function render() {
    if (!current) return renderAge();
    if (current.kind === "ask_age") return renderAge();
    if (current.kind === "question") return renderQuestion(current);
    return renderResult(current);
  }

  /* ---------- judge demos ---------- */
  function worstValue(step) {
    if (step.options) {
      var vals = step.options.map(function (o) { return o.value; });
      if (typeof vals[0] === "boolean") return true;
      if (WORST[step.fact] !== undefined && vals.indexOf(WORST[step.fact]) !== -1) return WORST[step.fact];
      return vals[vals.length - 1];
    }
    return 3;
  }

  function demo(kind) {
    closeDrawers();
    auto = true;
    if (kind === "unimplemented") { submitAge({ days: 3650, months: 120 }); return; }
    submitAge(kind === "newborn-pink" || kind === "unknown" ? { days: 5, months: 0 } : { days: 913, months: 30 });
    var guard = 0;
    while (current.kind === "question" && guard < 40) {
      var v = kind === "unknown" ? null : worstValue(current);
      var label = kind === "unknown" ? "Not measured"
        : (current.options || []).filter(function (o) { return o.value === v; }).map(function (o) { return o.label; })[0] || String(v);
      history.push({ fact: current.fact, value: v, label: label });
      current = agent.answer(current.fact, v);
      guard++;
    }
    render();
  }

  /* ---------- drawers ---------- */
  var scrim = document.getElementById("scrim");
  var drawers = { about: document.getElementById("about"), judge: document.getElementById("judge") };

  function openDrawer(name) {
    Object.keys(drawers).forEach(function (k) { drawers[k].classList.toggle("on", k === name); drawers[k].setAttribute("aria-hidden", k === name ? "false" : "true"); });
    scrim.classList.add("on");
  }
  function closeDrawers() {
    Object.keys(drawers).forEach(function (k) { drawers[k].classList.remove("on"); drawers[k].setAttribute("aria-hidden", "true"); });
    scrim.classList.remove("on");
  }

  document.getElementById("btnJudge").addEventListener("click", function () { openDrawer("judge"); });
  document.getElementById("btnAbout").addEventListener("click", function () { openDrawer("about"); });
  scrim.addEventListener("click", closeDrawers);
  document.querySelectorAll("[data-close]").forEach(function (b) { b.addEventListener("click", closeDrawers); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeDrawers(); });
  document.querySelectorAll(".scenario").forEach(function (b) {
    b.addEventListener("click", function () { demo(b.dataset.demo); });
  });

  /* ---------- start ---------- */
  var total = 0;
  Object.keys(D.modules).forEach(function (k) { total += D.modules[k].rules.length; });
  var fr = document.getElementById("fRules");
  if (fr) fr.textContent = total;

  function boot() {
    renderAge();
    try {
      var hp = new URLSearchParams(location.hash.replace(/^#/, ""));
      var dk = hp.get("demo");
      if (dk && ["newborn-pink", "fever-worst", "unimplemented", "unknown"].indexOf(dk) !== -1) demo(dk);
      else if (hp.get("age")) { var pa = A.parseAge(hp.get("age")); if (pa) submitAge(pa); }
      var dr = hp.get("drawer");
      if (dr && drawers[dr]) openDrawer(dr);
    } catch (e) { /* no hash */ }
  }

  boot();
})();
