# Study 02 — Corpus sample: what was actually opened, and what it says

Date: 21 Dec 2026. This is a **sample**, not the whole literature. Everything below is limited to the documents listed in §1.

## 1. The sample (opened this session, in this order)

| # | Source | What was read | Result |
|---|---|---|---|
| 1 | WHO publication page, IMCI Chart Booklet, 4 Mar 2014, ISBN 978 92 4 150682 3 | landing page (download 5.1 MB, 80 pp) | **Copyright: "World Health Organization 2014 - All rights reserved"** |
| 2 | WHO publication page, Management of the sick young infant aged up to 2 months: Chart booklet, 22 Jul 2019, ISBN 978-92-4-151636-5 | landing page (29 pp) | **Licence icon links to CC BY-NC-SA 3.0 IGO** |
| 3 | WHO publication page, WHO-ICRC Basic Emergency Care, 30 Oct 2018, ISBN 978-92-4-151308-1 | landing page + resource list | **CC BY-NC-SA 3.0 IGO** |
| 4 | GitHub API, `WorldHealthOrganization/smart-base` | repo metadata | public; licence **NOASSERTION ("Other")**; Python; created 2023-08-23; pushed 2026-12-07 |
| 5 | GitHub API, `WorldHealthOrganization/smart-dak-srv` | repo metadata | public; licence **NOASSERTION**; created 2025-10-28; pushed 2026-11-19 |
| 6 | GitHub API, `WorldHealthOrganization/smart-imci` | repo lookup | **404 — no such repo** |
| 7 | GitHub search API, `q=imci triage` | 13 results total; 4 metadata records read | see §4 |
| — | MSF guideline PDF (earlier attempt) | direct PDF path | 404; MSF site itself was live at medicalguidelines.msf.org |

Not opened this turn (gaps, not findings): MSF guideline body, WHO EML/EMLc, mhGAP, standalone ETAT manual, IMAI, national standard treatment guidelines, any IMCI training modules, any repo source code.

## 2. Licence position, as far as the sample goes

- Two of the three WHO items read carry **CC BY-NC-SA 3.0 IGO**; the 2014 under-5 chart booklet carries **"All rights reserved"**.
- Therefore: licence is **per document**, and the sample already shows both cases inside the same IMCI family. No blanket assumption is safe in either direction.
- CC BY-NC-SA includes **NC (non-commercial)** and **SA (share-alike)**. NC interacts with the entry form's Revenue Model question; SA interacts with any proprietary wrapper around transcribed content. Both need a legal read before the rule base ships.
- GitHub licence metadata for both WHO repos is **NOASSERTION** — i.e. no standard open licence detected. Do not treat these repos as free to copy.

## 3. Substantive findings worth acting on

**3.1 The 2019 young-infant booklet supersedes the 2014 chart for that section.** The 2019 landing page states the 2014 booklet was last updated in 2014 but "there have been significant updates on the management of sick young infant (SYI) aged up to 2 months" and "This 2019 update … supersedes the 2014 IMCI chart booklet." It also says the update reflects the 2015 *Managing possible serious bacterial infection (PSBI) in young infants when referral is not feasible*. Implication: versioning per section, not per book; the newborn module must cite the 2019 document, not 2014.

**3.2 BEC is the cross-age spine, and it already has a conflict module.** The BEC page describes it as an "open-access training course for first contact healthcare providers who manage acute illness and injury with limited resources", "Integrating the guidance from WHO Emergency Triage, Assessment and Treatment (ETAT) for children and the Integrated Management of Adult/Adolescent Illness (IMAI)". That is the only document in the sample that explicitly covers both children and adults in one triage approach.

**3.3 The conflict-related injury material exists and is public.** The BEC page lists a "BEC Conflict Related Injury module" with separate decks for **Primary Survey, Penetrating Injury, Blast Injury, Burn Injury**, plus a **Postpartum Haemorrhage quick card (updated 2026)**, a **Quick Cards** PDF and an **SBAR job aid**. For a war-zone use case this is the most directly relevant body of material found in this sample.

**3.4 There is no WHO machine-readable IMCI DAK.** `smart-imci` returns 404; the two WHO repos that do exist are base/DHIS-style infrastructure, not an IMCI rule set. So an IMCI rule base would be our own transcription — with the licence consequence in §2 applying to it.

## 4. Prior art on GitHub for "imci triage" (metadata only, code not read)

13 repositories matched. Four examined:

| Repo | Description (as published) | Licence | Notes |
|---|---|---|---|
| `Ausamapta/Imci-triage` | "Swahili-first pediatric triage assistant applying the WHO IMCI protocol for community health workers in East Africa" | none detected | TypeScript, Vercel homepage |
| `Triageos/triageos` | "Offline-first WHO IMCI clinical decision support for community health workers in low-resource environments" | MIT | repo size 6 KB, no language detected — effectively a stub |
| `Chisom-Umeh/ndu-triage` | "Ndu: offline-first WHO IMCI co-pilot for community health workers (Firebase AI Logic hybrid inference)" | Apache-2.0 | JavaScript, topics firebase/gemini/health |
| `superamrin567-blip/triageos` | "WHO IMCI-based decision support … Offline-first PWA. Bilingual (EN/EL) … Built for refugee clinics in Greece" | MIT | HTML |

All four were created in 2026 and show 0 stars. **This is metadata only** — quality, clinical validity and whether they were ever tested are unknown, and nothing here proves they are unused. What it does show: "offline IMCI for community health workers" is a crowded demo space in 2026, so differentiation cannot be the phrase itself. The differentiator would have to be the audit trail, the licence-clean rule base and the reported failure rate.

## 5. Next reads, in order

1. IMCI 2019 young infant booklet (full text) — the newborn band.
2. IMCI 2014 under-5 chart booklet — check whether a CC-licensed edition exists elsewhere before transcribing from the ARR one.
3. BEC 2018 full text + conflict-related injury module — the war-zone band.
4. MSF Clinical Guidelines via the working site path — treatment protocols.
5. WHO EML/EMLc — dosing.
6. ETAT standalone.
7. mhGAP, maternal/newborn (PCPNC), nutrition.
