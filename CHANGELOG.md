# Changelog

All notable changes to **AppAutopsy** are documented in this file.

## [0.2.0] - 2026-12-03

### Added
- **Universal Cross-Platform Installer & Doctor:**
  - Added root `install` / `install.py` (`python install appautopsy`) with an interactive terminal wizard, AppAutopsy ASCII logo branding, and short command aliases (`/ax`, `/ax-d`, `/ax-c`, `/ax-b`).
  - Added interactive `jadx` CLI install prompt (`winget` / `brew` / `apt-get`) and REA setup flow inside `scripts/install-skills.py`.
  - Added `doctor` (`scripts/doctor.py`) with `flutter doctor`-style diagnostics, `--json`, `--mcp-config`, and a separate `jadx CLI` PATH check.
- **Enterprise Localhost Interactive Dashboard (`render-report.py` + `report-dashboard.html`):**
  - Dual output generating `report.md`, `evidence-ledger.json`, and an offline-capable `index.html` served on `localhost`.
  - Embedded AppAutopsy logo, Executive KPI strip, Limitations & Blind Spots banner, Mermaid.js journey/architecture diagrams, Chart.js coverage/impact/revenue charts, and a clickable `[EV-xx]` Evidence Drawer.
  - Added **Formatted Document / Raw Markdown** viewer with Copy `.md`, Download `.md`, and Print/PDF export.
- **Play Store & App Store Intelligence (`store-intel.py` & `market-model.py`):**
  - Fetches verifiable store URLs, app icons, install brackets, ratings, review counts, IAP ranges, update dates, and `1★–2★` reviews.
  - Added `1★–2★` review pain-point clustering, Feature & Business Logic Market Impact classification (`Growth Driver`, `Table Stakes`, `High-Friction Risk`, `Low Impact`), and honest 2-layer MRR/ARR estimates (IAP + ad-supported userbase benchmark).
- **Android Engine & SDK Detection + Decompiled Workspace (`android-report.py`):**
  - Automatically detects runtime engines (`Unity IL2CPP`, `Flutter Dart AOT`, `React Native`, `Cocos2d`, `Native Android`) and SDK indicators (`AdMob`, `AppLovin`, `Unity Ads`, `Firebase`, `RevenueCat`, `Google Play Billing`).
  - Exports app-wise `decompiled/` sources (`jadx` CLI full export + REA method excerpts) with `.gitignore` protection.
- **Comparison, Blueprint & Packaging:**
  - Added **Section-by-Section Real Data Comparison** in `saved-reports.py` and the dashboard.
  - Added **TAM / SAM / SOM**, **App Growth Strategy & ASO Action Plan**, and interactive Break-Even/CAC sliders to `appautopsy-blueprint`.
  - Added `scripts/package-skills.py` to build standalone Agensi.io `.zip` bundles under `dist/agensi/`.

### Changed
- Renamed project, skills, plugin manifest, and repository references from `appxray` / `AppXRay` to `appautopsy` / `AppAutopsy`.
- Updated `README.md`, `CONTRIBUTING.md`, `.gitignore`, and skill templates (`SKILL.md`, `templates/*.md`) for portable multi-IDE support.

## [0.1.0] - 2026-11-21

### Added
- Initial release with `appautopsy`, `appautopsy-discover`, `appautopsy-compare`, and `appautopsy-blueprint` skills, ADB discovery scripts (`android-discover.ps1` / `android-discover.sh`), and 1-click installer wrappers.
