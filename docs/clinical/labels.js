window.HEDE_LABELS = {
  label: {
    // newborn
    feeding: ["Feeding", {ok: "feeding well", not_well: "not feeding well", not_able: "not able to feed"}],
    convulsions: ["Convulsions", null],
    severe_chest_indrawing: ["Severe chest indrawing", null],
    temperature: ["Body temperature", {normal: "normal", high: "high (38 C or above)", low: "low (below 35.5 C)"}],
    movement: ["Movement", {normal: "normal", only_when_stimulated: "only when stimulated", none: "none"}],
    fast_breathing: ["Fast breathing (60 or more per minute)", null],
    umbilicus_red_or_pus: ["Umbilicus red or draining pus", null],
    skin_pustules: ["Skin pustules", null],
    jaundice: ["Jaundice (yellow skin or eyes)", null],
    jaundice_onset: ["Jaundice started", {none: "none", under_24h: "in the first 24 hours", over_24h: "after 24 hours"}],
    palms_soles_yellow: ["Palms or soles yellow", null],
    diarrhoea: ["Diarrhoea", null],
    sunken_eyes: ["Sunken eyes", null],
    skin_pinch: ["Skin pinch", {normal: "normal", slow: "slow", very_slow: "very slow"}],
    restless_irritable: ["Restless or irritable", null],
    // fever
    fever: ["Fever reported now", null],
    unable_to_drink: ["Not able to drink or breastfeed", null],
    vomits_everything: ["Vomits everything", null],
    had_convulsions: ["Convulsions at any point", null],
    lethargic_or_unconscious: ["Lethargic or unconscious", null],
    convulsing_now: ["Convulsing now", null],
    stiff_neck: ["Stiff neck", null],
    measles_recent: ["Measles now or within the last 3 months", null],
    mouth_ulcers: ["Mouth ulcers", null],
    deep_extensive_mouth_ulcers: ["Mouth ulcers deep or extensive", null],
    pus_from_eye: ["Pus draining from the eye", null],
    corneal_clouding: ["Clouding of the cornea", null],
    malaria_risk: ["Malaria risk in this setting", {high: "high", low: "low", none: "none"}],
    malaria_test: ["Malaria test result", {positive: "positive", negative: "negative", unavailable: "not available"}],
    other_bacterial_cause: ["Another bacterial cause present", null],
    fever_days: ["Days of fever", null],
    // adult
    speech_abnormal: ["Cannot speak normally", null],
    noisy_airway: ["Noisy breathing or stridor", null],
    drooling: ["Drooling or cannot swallow", null],
    no_air_movement: ["No air movement", null],
    respiratory_distress: ["Respiratory distress", null],
    cyanosis: ["Cyanosis", null],
    apnoea: ["Apnoea", null],
    shock_signs: ["Shock signs", null],
    avpu: ["Consciousness (AVPU)", {alert: "alert", voice: "responds to voice", pain: "responds to pain", unresponsive: "unresponsive"}],
    convulsion: ["Convulsion", null]
  },
  defaults: {
    feeding: "ok", temperature: "normal", movement: "normal", jaundice_onset: "none",
    skin_pinch: "normal", malaria_risk: "high", malaria_test: "negative", avpu: "alert", fever: true
  },
  skip: {age_months: 1, age_days: 1}
};
