# Hede — threat model

Version 0.1 · 23 December 2026

Scope: the shipped runtime — the static site on GitHub Pages, the installable
service worker, the single-file build, and the rule data they carry. The
repository and its CI are in scope only where they change what is served.

## 1. Assets

| Asset | Why it matters |
|---|---|
| The rule content served to users | A changed threshold or action changes advice |
| The page a health worker sees | A changed page can misreport sign-off or severity |
| The decision record | It is the audit trail handed to a supervisor |
| What the user types | Age and findings are patient data even though they are not stored |

There is no account, no key, no token, no server-side component, and no database.

## 2. Trust boundaries

1. **User device ↔ GitHub Pages.** Only static files cross this boundary, in one
   direction. Nothing typed in the page crosses it.
2. **Page ↔ service worker cache.** The worker caches its own origin's assets and
   hashes them into `VERSION`; the app shell is served from cache when offline.
3. **Repository ↔ Pages.** Whatever is committed to `docs/` is what is served.
   This is the boundary with the widest blast radius and the weakest technical
   control: it is protected by the maintainer's GitHub account, not by code.
4. **Build ↔ served build.** `docs/` is generated. If it is stale, the served
   site disagrees with the rule files — the defect this project has already hit
   once (a stale demo banner in round 2).

## 3. Threats and controls

| # | Threat | Likelihood | Impact | Control now | Gap |
|---|---|---|---|---|---|
| T1 | Altering a response or action in a rule file | Low without repo access | High | Rule files are versioned; every rule cites page and row; `verify_citations` re-hashes the source page; a diff to a threshold is visible in a pull request | No branch protection or required review is configured for a solo maintainer; a pushed change is live |
| T2 | Altering the served page to hide "not clinically signed off" | Low | High | Banner text is in `site/app.js`, not in data; served build is checked by `tools/check_site.py`, which fails if the build hash and assets disagree | Nothing on the page itself proves provenance; a mirror could be modified. The README is the reference copy |
| T3 | Cache poisoning / stale worker serving an old rule set | Medium (it happened once) | Medium | Worker version is a hash of the cached assets, newline-normalised so it is equal on Windows and Linux; `check_site.py` recomputes it | A user who stays offline keeps the cached version; there is no expiry |
| T4 | Malicious or accidental deep link (`#age=`, `#demo=`) driving an unexpected state | Low | Low | Only four named demo keys and a parseable age are accepted; anything else falls back to the age screen | No allow-list test on the `#demo` parameter beyond the four keys |
| T5 | Patient data captured by a browser extension, screenshot or shared device | Medium | Medium | The page sends nothing and stores nothing; closing the tab clears memory | Out of the application's control; the intended-use page tells users not to enter identifiable data |
| T6 | A malicious dependency in the build | Low | High | Runtime has no third-party JavaScript, fonts or CDNs; the build uses Python packages only on the maintainer's machine | No lockfile pin is documented for the Python build tools |
| T7 | The repository is compromised (account takeover) | Low | High | GitHub account security; the site is served from a protected branch by Pages | No signed commits, no 2FA statement recorded here, no second maintainer |
| T8 | The offline single file is edited on the USB stick | Medium | High | File works by inspection; integrity is the user's | No checksum is published beside the download; the build hash is visible in the file's `<meta name="hede-build">` and in `docs/sw.js` |

## 4. What was verified for this document

- No third-party script, font, stylesheet or image is loaded: `docs/index.html`
  loads only same-origin assets, and `tools/check_site.py` fails if the
  single-file build contains an external reference.
- No storage API and no network API in `app/`, `agent/`, `site/` except the
  worker's same-origin `fetch` (grep of the tracked files).
- No response headers are set by GitHub Pages that the project controls, so there
  is **no Content-Security-Policy** on the served page. This is stated rather than
  claimed: the page is same-origin static files, and the absence of a CSP is a
  known gap, not a control.
- The bundle is small enough to read: `docs/hede-offline.html` is 82 KB (as served, LF bytes).

## 5. Residual risk statement

The dominant risk is not a remote attacker. It is a **wrong or superseded rule
reaching a user while the page still looks authoritative**. The controls that
address it are procedural (citation hashes, review pack, sign-off flag, 0 of 25
signed shown on every screen) and none of them is a clinical review. That is the
gap this project keeps visible on purpose.

## 6. Next steps, in order of effect

1. Turn on branch protection and require the CI check on `main`.
2. Publish a checksum beside the single-file download so a USB copy can be
   compared with the build stamp.
3. Pin the build tool versions used by `tools/`.
4. Add and test a Content-Security-Policy on the served page (must keep the
   service worker registering; the single-file build needs its own variant).
