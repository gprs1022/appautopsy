# AppAutopsy implementation plan

The release goal is a complete research workflow for founders, developers and PMs. A user discovers apps, supplies any number of selected package names, reads an individual report for each app, then chooses which reports to compare. A separate blueprint turns those findings into an MVP proposal. The user reviews the proposal before starting development.

## Command and output contract

| User action | Expected result |
|---|---|
| `/ax-d` | List third-party packages, versions and accessible base/split APK paths on the selected authorized Android device. |
| `/ax <package> [package ...]` | Start a full analysis for every distinct supplied target. One package is sufficient. No preliminary research question or fixed application-count limit. |
| `/ax-c <report> <report> [report ...]` | Compare two or more selected saved analyses. Package names can resolve to saved reports. Expose the selected builds and ask for disambiguation only when necessary. |
| `/ax-b <comparison-report>` | Generate a proposed product blueprint with evidence links and assumptions. The standalone blueprint skill also retains its existing supported inputs. |

Keep the four existing AppAutopsy skill names as portable entry points. Register short aliases where the host supports them. Document the equivalent skill invocation for other hosts. Android package names are the first batch input. Web origins and authorized iOS artifacts use the same report contract with platform-specific intake.

## Starting point

The local tree contains the installer, discovery scripts, four canonical skills, ledger specification, market/store helpers, Markdown templates, HTML renderer and offline tests. The dashboard already has evidence, diagram and economics views. The repository-level Python helpers still need portable packaging. The renderer consumes a ledger and optional Markdown, so the analysis workflow must produce both inputs. The handoff reports seven passing tests on its previous run.

Implementation references include the [installer](../scripts/install-skills.py), [analysis instructions](../skills/appautopsy/SKILL.md), [ledger contract](../skills/appautopsy/references/evidence-ledger-schema.md), [store parser](../scripts/store-intel.py), [market model](../scripts/market-model.py), [renderer](../scripts/render-report.py) and [dashboard template](../templates/web/report-dashboard.html).

## 1. Make the standalone install complete

- Place the store, market and render helpers in the canonical skill package. Preserve repository CLI entry points and existing arguments. Resolve resources relative to the installed skill. Include each dependency required by the separately sold compare and blueprint packages.
- Keep Python scripts compatible with Python 3.8+ standard library. Maintain portable skills under `skills/`, sync the mirror with the existing installer and rebuild the four Agensi ZIPs with `SKILL.md` at the root and each archive within the stated 50 MB limit.
- Verify each ZIP from a fresh extraction outside the checkout. Render a fixture using only installed resources. Exercise paths containing spaces and existing installer dry-run, overwrite and target selection behavior.

## 2. Add doctor and integrate REA setup

- Implement root `doctor` and `scripts/doctor.py` for `python doctor appautopsy`. Report Python, Git, Node/npm/npx, Java JDK, headless JADX, ADB/device state, REA version, selected provider and host MCP registration. Distinguish installed, registered, reachable, missing and awaiting host restart.
- From `python install appautopsy`, run pre-flight and present the REA install/update target and host changes with the agreed `[Y/n]` prompt. Delegate to upstream setup from a trusted directory. Preserve upstream approval and restart steps. Record the resolved version and check advertised capabilities after setup. Handle declined setup, offline install and failed updates while keeping available local workflows usable.
- Verify clean install, repeat install, offline install and an existing REA configuration on Windows, macOS and Linux. Exercise a read-only fixture through the host connection before declaring inspection ready. Document any unverified host/platform combination.

## 3. Build the evidence-producing analysis pipeline

1. Resolve each package against the selected device. Preserve input order, deduplicate repeated packages and reuse the scope already established by the user. Process a bounded number concurrently or sequentially. Track progress and failure independently per target.
2. Collect only authorized, readable artifacts. Identify build/version, hash each base and split artifact, and record missing components. Keep private app sandboxes, credentials and tokens outside collection. Redact sensitive data before writing evidence or exporting reports.
3. Discover the actual REA tools and input/output schemas. Request supported read-only inspection of relevant code and resources. For each recovered business rule, record starting state, trigger, condition, outcome, alternative paths and scope. Preserve a short real decompiled excerpt with class/method and available line, instruction offset or artifact location. Record tool/provider version. Keep unavailable code and server-controlled conditions explicitly unknown.
4. Link authorized runtime observations separately, using screenshot/frame or recording timestamp when available. SDK presence, a reachable call site and observed ad display are distinct findings. Record which of these the evidence supports.
5. Cover identity, features, user journeys, game or domain rules, architecture, SDKs, monetization, UX, privacy indicators, store metrics, review themes, financial context and limitations for each app. A missing source produces a scoped unknown with the attempted lookup and reason.
6. Save an immutable run ID, per-target ledger, Markdown report and HTML dashboard, plus a batch index linking the results. Use run/build-scoped evidence IDs across reports. Write completed outputs atomically so a retry can resume failed targets without overwriting a previous build.

**Acceptance example.** With one valid package, one missing package and one split APK, the batch index shows each outcome independently. Every completed app has its own working report. A second run against a different build preserves the original report and citations.

## 4. Enforce proof and financial integrity before rendering

- Validate each material claim, diagram edge and matrix cell against the ledger. Require status (`observed`, `inferred`, `unknown`), confidence (`high`, `medium`, `low`), exact source reference and limitation. For unknowns, reference the inspection record showing the gap. Normalize older ledgers explicitly without inventing citations. Explain coverage percentages and their denominators.
- Keep Layer A for values with verifiable source, period and currency. Layer B shows formula, units, all assumptions and scenario multipliers. Render missing revenue inputs as unavailable. Distinguish listing price, IAP range, installs, ratings and written reviews. Preserve storefront, timestamp and review sample size. Display the iOS review coverage actually obtained.
- Connect the existing feature-impact classifier to report generation. Explain its inputs and label its outputs as heuristic assessments. Carry provenance through store and market transformations to the final evidence drawer.
- Verify missing inputs, broken citations, duplicate evidence IDs, scope mismatches, zero contribution margin and older ledgers. A reader must be able to reproduce a modeled value from the visible assumptions.

## 5. Design and verify the HTML experience

- Build on the current template. Open each app report with identity, build, coverage and the most consequential findings. Follow with navigable journeys, business rules, architecture, monetization and market sections. Use a consistent visual hierarchy, readable typography, restrained color and explicit text labels for evidence status.
- Make each evidence chip and relevant diagram transition open a drawer with the claim, highlighted source excerpt, exact reference, confidence, limits and available runtime capture. Preserve keyboard focus, readable long identifiers and scrollable code. Provide a table or text equivalent for diagrams.
- Use a comparison matrix with a visible criterion column and selectable apps for larger batches. Prioritize decision summaries, MVP scope and assumptions in the blueprint view. Keep detailed proof one interaction away in all three report types.
- Resolve the current CDN dependencies for offline viewing through locally packaged assets with license notices or offline-rendered equivalents. Keep print/PDF, Markdown download and scenario controls usable. Render externally supplied evidence as text and validate diagram input before display.
- Inspect generated HTML in a browser using short and long reports, narrow and desktop widths, many apps, missing evidence, long code excerpts and network disabled. Verify keyboard navigation, print preview, drawer references, chart labels and slider calculations. Record visual defects against the generated artifacts.

## 6. Deliver comparison and product blueprint

- Compare selected completed reports by stable journey, feature and rule keys. Include build, platform, storefront, evidence coverage and inspection date. Distinguish confirmed absence from an unexamined path. Link each cell to the specific source app, build and evidence item.
- Produce a blueprint covering product thesis, intended users, MoSCoW scope, proposed journeys and rules, architecture, pricing hypotheses, 12-month scenarios, CAC payback and break-even. For every major recommendation, show the comparison finding, original evidence, assumptions and a validation experiment.
- Verify a full trace from a blueprint decision through its comparison cell to the underlying per-app snippet or capture. Generate comparison and blueprint only when requested. End at a reviewable build decision.

## 7. Stage the research add-ons

| Add-on | Dependency and acceptance condition |
|---|---|
| Play Store URL intake | Resolve listing and package identity. Begin with available public evidence and continue deeper inspection when an authorized build is available. |
| SDK and cost X-ray | Link SDK identification to artifact evidence and prices to dated public sources. Model usage-dependent spend with explicit inputs. |
| Monetization and ad-trigger map | Generate clickable state transitions from verified rule records, with separate static and runtime evidence. |
| Release velocity and abandonment signals | Compare dated release observations per storefront. Show observation window and uncertainty around abandonment. |
| ASO keyword extraction | Identify terms from captured listing fields by language and storefront, with references to source text. |
| Build-to-build diff | Match two fingerprinted runs and distinguish behavior changes, evidence coverage changes and different test conditions. |

## Release verification

Start with the existing unittest suite and owned deterministic fixtures. Include single-target and larger mixed-result batches, split artifacts, repeat runs, missing REA and partial store data. Test Web with an authorized origin or redacted capture and iOS with an authorized artifact and documented provider limitations. Validate on at least two supported IDE agents for portability.

Use the three Block Puzzle packages from the handoff as one authorized Android acceptance scenario. Run discovery, generate individual reports, inspect the dashboards, compare selected builds and trace a blueprint decision back to evidence. Record actual results, tool versions and remaining unknowns before publishing the marketplace packages.

### Windows acceptance record · 2 December 2026

The installer supplies four skill aliases, and the reporting skills bundle their helpers and offline visual assets. The Windows acceptance run used REA 7.0.0, per-user Node 26.14.0, Java 17 and the SHA-256-checked headless JADX 0.8.0 provider. Codex registration was applied through upstream setup. Existing sessions require a restart to load it.

| Android target | Inspected build | Fingerprinted APK files |
|---|---|---:|
| com.block.juggle | 11.0.9 | 5 |
| com.blockpuzzle.jewel.diamond | 2.0.8 | 7 |
| com.gprstech.blockpuzzel | 1.0.2 | 2 |

The [local acceptance reports](../reports/20261202T064834Z-82dffbfc35da/index.html) contain REA package evidence and saved source excerpts. The third report includes a recovered Unity activity initialization method. Chrome checks covered offline charts, an evidence drawer opening the real snippet, Escape dismissal, PDF generation and a 390-pixel viewport. These reports cover static acceptance checks. Gameplay, ad display, revenue and buyer demand remain unverified.

Outstanding release checks include interactive slash-command discovery after host reload, a full founder investigation through the comparison and blueprint stages, a second IDE host, macOS/Linux installs and an authorized iOS build. Marketplace upload is a separate release action.
