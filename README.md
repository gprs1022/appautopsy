<p align="center">
  <img src="assets/logo.png" alt="AppAutopsy Logo" width="160" height="160">
</p>

<h1 align="center">AppAutopsy</h1>

<p align="center">
  <strong>Evidence-First Application Intelligence & Reverse-Engineering Skills for IDE Agents</strong><br>
  <em>Deconstruct workflows, extract business logic, compare competitors, and generate new product blueprints for Android, iOS, and Web applications.</em>
</p>

<p align="center">
  <a href="https://github.com/gprs1022/appautopsy"><img src="https://img.shields.io/badge/GitHub-gprs1022%2Fappautopsy-blue?logo=github" alt="GitHub"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License: MIT"></a>
  <a href="plugin.json"><img src="https://img.shields.io/badge/Antigravity-Plugin%20v0.1.0-cyan.svg" alt="Antigravity Plugin"></a>
  <a href="https://www.agensi.io/skills/appautopsy"><img src="https://img.shields.io/badge/Agensi.io-appautopsy-purple.svg" alt="Agensi.io Skills"></a>
  <img src="https://img.shields.io/badge/Platforms-Android%20%7C%20iOS%20%7C%20Web-orange.svg" alt="Platforms">
</p>

---

## ⚡ Overview

**AppAutopsy** is a model-independent collection of application intelligence skills. It runs inside IDE coding agents with workspace and terminal access, using whichever model the IDE provides. Browser chat and chat-only usage are outside the scope. IDE browser automation for inspecting web apps is still supported. It orchestrates evidence-backed inspection of mobile and web applications to help developers, product managers, and security researchers:

- 🔍 **Discover & Enumerate**: Detect installed third-party apps on connected Android devices/emulators with version and APK path resolution.
- 🧩 **Deconstruct Workflows**: Extract onboarding paths, authentication states, transaction flows, and hidden edge cases.
- 💼 **Reverse Business Logic**: Map actor permissions, validation rules, state machines, and monetization mechanisms.
- ⚖️ **Cross-App Comparison**: Build normalized feature matrices comparing competing products.
- 🚀 **Product Blueprinting**: Synthesize market intelligence into a production-ready MVP scope, system architecture, and economic feasibility model with break-even calculations.

---

## 🎬 Demo Video & Agensi.io Listing

- **Agensi.io Skill Page:** [agensi.io/skills/appautopsy](https://www.agensi.io/skills/appautopsy)
- **Full HD Walkthrough (1080p MP4 + Subtitles):** [Watch Demo MP4](https://geeduzbsatvodnlijqfs.supabase.co/storage/v1/object/public/product-media/8d520156-fac7-43a2-9198-2ab906947e8d/1796290207072.mp4) ([`hd.srt`](demo-video/renders/hd.srt))

https://geeduzbsatvodnlijqfs.supabase.co/storage/v1/object/public/product-media/8d520156-fac7-43a2-9198-2ab906947e8d/1796290207072.mp4

---

## Installation: Windows, macOS, and Linux

Run `python doctor appautopsy` from the checkout to inspect local prerequisites. Supply
`--mcp-config <path>` for a host using JSON MCP registration. Confirm provider
reachability inside the active IDE. Interactive installations offer upstream REA setup
after the pre-flight check. Offline and noninteractive installs copy local skills.

Hosts that expose installed skills as commands can use `/ax-d` for discovery,
`/ax <package> [package ...]` for independent per-app reports, `/ax-c` for a
selected comparison and `/ax-b` for a product blueprint. Supply the report paths
when selecting builds. Each batch has its own index and one directory per target.

The three reporting skills include offline chart and diagram assets. Generate
standalone marketplace ZIPs with `python scripts/package-skills.py` after editing
the canonical implementation under `skills/appautopsy/`.

### 0. Quick Interactive Install (One Common Command for All OSes)

Works identically on **Windows, macOS, and Linux** (requires Git and Python 3.8+):

```bash
git clone https://github.com/gprs1022/appautopsy.git
cd appautopsy
python install appautopsy
```

*(On macOS/Linux, use `python3 install appautopsy` if `python` is not aliased to Python 3. `python install.py` also works.)*

This launches an interactive terminal wizard where you can pick your IDE's skills directory (Workspace `.agents/skills`, Antigravity, Claude Code, Cursor, or a custom path). You can also pass flags directly for non-interactive/automated setups:

```bash
python install appautopsy --target "/path/to/skills" --dry-run
python install appautopsy --target "/path/to/skills" --force
```

### 1. Prerequisites and destination

- An IDE coding agent with workspace read/write and terminal access.
- Git and Python **3.8 or newer** for installation. No Python packages are required.
- Find the **skills directory supported by your IDE agent** in its settings/documentation. Use a project directory for one workspace or its user-level skills directory for all projects. Model names do not determine installation paths.

The examples below use `YOUR_PROJECT/.agents/skills`. Use that layout only if your IDE recognizes it; otherwise replace it with your IDE's documented directory. In interactive mode (`python install appautopsy`), you can choose from common IDE presets or enter a custom path; in non-interactive/scripted mode (`install.ps1`, `install.sh`, `setup.bat`, or CI), `--target` / `-Target` is required so installation never silently chooses a different workspace. The installer puts all four skill folders directly inside the destination.

### 2. Windows — PowerShell

Install Git and Python if missing, then reopen your IDE terminal. Verify:

```powershell
git --version
py -3 --version
```

If the Python launcher is unavailable, check `python --version` instead. The installer tries `py -3`, `python`, then `python3`.

```powershell
git clone https://github.com/gprs1022/appautopsy.git
cd appautopsy
powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1 -Target "C:\YOUR_PROJECT\.agents\skills" -DryRun
powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1 -Target "C:\YOUR_PROJECT\.agents\skills"
```

The execution-policy option applies only to this PowerShell process; it does not change your saved system policy. If your organization blocks script execution, use the Python entrypoint directly:

```powershell
py -3 scripts/install-skills.py --target "C:\YOUR_PROJECT\.agents\skills"
```

From Command Prompt, the equivalent wrapper is:

```bat
setup.bat -Target "C:\YOUR_PROJECT\.agents\skills" -DryRun
setup.bat -Target "C:\YOUR_PROJECT\.agents\skills"
```

### 3. macOS — Terminal or IDE terminal

Install Git and Python 3.8+ if missing, then verify and install:

```bash
git --version
python3 --version
git clone https://github.com/gprs1022/appautopsy.git
cd appautopsy
bash install.sh --target "$HOME/YOUR_PROJECT/.agents/skills" --dry-run
bash install.sh --target "$HOME/YOUR_PROJECT/.agents/skills"
```

### 4. Linux — Terminal or IDE terminal

Install Git, Bash, and Python 3.8+ using your distribution's package manager if missing. Then:

```bash
git --version
python3 --version
git clone https://github.com/gprs1022/appautopsy.git
cd appautopsy
bash install.sh --target "$HOME/YOUR_PROJECT/.agents/skills" --dry-run
bash install.sh --target "$HOME/YOUR_PROJECT/.agents/skills"
```

For a WSL-based IDE agent, run the Linux commands inside WSL and select a directory visible to that agent. Install workflow dependencies in the same environment in which the agent runs commands.

### 4a. Check System & Toolchain Readiness (`doctor`)

Run the diagnostic command on **Windows, macOS, or Linux** to verify Python, Git, Node/npx, JDK, JADX, ADB, connected Android devices, and REA readiness:

```bash
python doctor appautopsy
```

*(Pass `--json` for machine-readable output or `--mcp-config "/path/to/mcp_config.json"` to verify REA MCP registration.)*

### 5. Verify inside the IDE

The chosen destination should contain:

```text
skills/
  appautopsy/SKILL.md
  appautopsy-discover/SKILL.md
  appautopsy-compare/SKILL.md
  appautopsy-blueprint/SKILL.md
```

Each folder also includes its bundled resources. Reload the IDE agent session if necessary, then ask:

```text
List the installed AppAutopsy skills and read appautopsy/SKILL.md.
Confirm you can access its bundled references, templates, and scripts.
```

If the IDE does not auto-discover skills, instruct its agent to read the installed SKILL.md by its full path. This still requires an IDE agent with workspace and terminal access. Installing files does not register slash commands or grant tool permissions automatically.

### Workflow dependencies

| Workflow | Additional requirements |
|---|---|
| Android discovery | Android Platform Tools (`adb`) on the agent terminal PATH; connected device/emulator with USB debugging authorized |
| Android code inspection | An available APK analyzer; REA is optional and its dependencies are configured separately |
| Web runtime inspection | Browser automation available to the IDE agent |
| iOS inspection | Authorized IPA/source/build artifacts and compatible inspection tools; simulator workflows require a supported Apple development environment |
| Comparison / blueprint | Existing application evidence or reports; no connected device required |

Check `adb devices -l` before Android discovery. If several devices are listed, select one via `ANDROID_SERIAL` or `adb -s SERIAL`. Skills do not install or bypass permissions for these tools.

### Updates and troubleshooting

After updating your source clone with `git pull --ff-only`, rerun `python install appautopsy` (it will ask before overwriting in interactive mode) or pass `--force` / `-Force` (`python install appautopsy --target "..." --force`, PowerShell `-Force`, or Bash `--force`). Existing destinations are protected by default. Force overwrites bundled files and preserves unrelated files; save any custom edits first.

- **Already exists:** use Force only when intending to update that installation.
- **Python not found:** install Python 3.8+, reopen the terminal, and verify its version.
- **Permission denied:** choose a writable project/user skills directory supported by the IDE.
- **Skills not listed:** check the destination and IDE discovery settings, then reload the agent session.
- **Without the installer:** copy the four complete folders inside `skills/` into the chosen destination. Keep references, scripts, and templates together; do not copy the entire repository as a single skill.

`skills/` is the canonical source. `.agents/skills/` in this repository is a maintained project copy. `plugin.json` remains for existing integrations; the installer does not configure vendor plugins or alter IDE settings.

---

## 🎮 Slash Commands Guide

AppAutopsy provides four workflows. Use these aliases if your host supports them, or request the workflow in ordinary language:

| Slash Command | Short Alias | Purpose | When to Use |
|---|---|---|---|
| `/appautopsy` | `/ax` | **Full End-to-End Analysis** | Complete, evidence-led inspection of a single app with Store proof, 2-layer financials, and localhost dashboard. |
| `/appautopsy-discover` | `/ax-d` | **Device Package Discovery** | Enumerate installed 3rd-party Android apps on your connected device or emulator with versions and accessible APK paths. |
| `/appautopsy-compare` | `/ax-c` | **Multi-App Comparison** | Normalized feature & business-logic impact matrix, `1★–2★` review pain points, and 2-layer revenue comparison. |
| `/appautopsy-blueprint` | `/ax-b` | **New Product Blueprint** | Opportunity scorecard, grounded MVP roadmap, pricing hypothesis, and interactive 12-month unit economics model. |

---

## 🛠️ Step-by-Step Execution Guide

### 1. Connecting an Android Device or Emulator

1. Connect your Android device via USB (or start an Android Virtual Device via Android Studio / Device Hub).
2. Enable **Developer Options** and turn on **USB Debugging**.
3. Accept the RSA fingerprint prompt on your device screen.
4. In a host with slash-command support, type (otherwise ask to list installed Android apps):
   ```text
   /appautopsy-discover
   ```
   *AppAutopsy automatically runs the native discovery script (`android-discover.ps1` on Windows or `android-discover.sh` on Linux/macOS) and prints a text inventory table:*

   | PACKAGE | VERSION | APK_PATHS |
   |---|---|---|
   | `com.example.fitapp` | `2.4.1` | `/data/app/~~.../base.apk` |
   | `com.example.wallet` | `1.0.8` | `/data/app/~~.../base.apk;split_config.apk` |

---

### 2. Inspecting an Application

Type:
```text
/appautopsy
```
Provide the app package ID or APK file path. AppAutopsy will:
1. Verify assessment authorization and confirm the target boundary.
2. Inspect the APK structure (manifest, permissions, runtime engine—Unity IL2CPP, Flutter, React Native, Cocos2d, or Native—and SDK indicators such as AdMob, AppLovin, Firebase, and Billing).
3. If [REA](https://github.com/morluto/rea) is connected, leverage engine-aware decompilation (`inspect_android_package`, `inspect_il2cpp_metadata`, `identify_flutter_build`, etc.), and save inspected/decompiled sources app-wise under `<report-dir>/decompiled/` (gitignored).
4. Fetch public Google Play / App Store metadata (app icon, store URL, installs, rating, `1★–2★` review pain points) and compute transparent 2-layer MRR/ARR estimates.
5. Generate `report.md`, `evidence-ledger.json`, and the localhost interactive `index.html` dashboard.

---

### 3. Comparing Competitor Applications

Type:
```text
/appautopsy-compare
```
Specify the apps to contrast (e.g., `App A vs App B`). AppAutopsy builds:
- A **Section-by-Section Real Data Comparison** (*Identity & Build*, *Runtime Engine & SDKs*, *Store Traction*, *Permissions*, *1★–2★ Pain Points*, *Modeled MRR/ARR*).
- A **Feature & Business Logic Market Impact Matrix** (`Growth Driver`, `Table Stakes`, `High-Friction Risk`, `Low Impact`) with status (`present`, `partial`, `not observed`, `unknown`).
- Side-by-side journey, UX friction, and architecture comparisons.

---

### 4. Creating an MVP Product Blueprint

Type:
```text
/appautopsy-blueprint
```
AppAutopsy synthesizes all observed market evidence and constructs:
- **Product Thesis & Opportunity Scorecard**: Demand Strength, Competition Difficulty, User Dissatisfaction, Monetization Clarity, and cited **TAM / SAM / SOM**.
- **MoSCoW MVP Roadmap**: Evidence-linked *Must-Have*, *Should-Have*, and *Later* scope.
- **App Growth Strategy & ASO Action Plan**: Store listing & ASO keywords, acquisition channels, retention hooks, monetization/ad balance, and a 30/60/90-day roadmap.
- **Technical Architecture & Economic Feasibility Model**:
  - Conservative, Base, and Optimistic 12-month projections.
  - Fixed monthly operating expenses, variable costs, and interactive break-even formula:
    $$\text{Paying Customers Needed} = \frac{\text{Monthly Fixed Costs}}{\text{Price per User} - \text{Variable Cost per User}}$$

### 5. Localhost Visual Dashboard & Dual Output (`report.md` + `index.html`)

Every completed analysis, comparison, or blueprint emits `report.md` alongside `evidence-ledger.json` and an interactive `index.html` served locally:

```bash
python scripts/render-report.py --ledger path/to/evidence-ledger.json --md path/to/report.md --out path/to/output-dir
```

The enterprise dashboard includes the AppAutopsy brand header, Play Store app icons, Mermaid.js journey/state/architecture graphs, Chart.js coverage/impact/revenue charts, a clickable `[EV-xx]` Evidence Drawer, live Break-Even/CAC sliders, a **Formatted Markdown Document Viewer** (with Raw toggle, Copy `.md`, and Download `.md`), and Print/PDF export.

### 6. Packaging Standalone Skills for Agensi.io

To rebuild the self-contained `.zip` packages under `dist/agensi/` (`appautopsy.zip`, `appautopsy-discover.zip`, `appautopsy-compare.zip`, `appautopsy-blueprint.zip`):

```bash
python scripts/package-skills.py
```

---

## 🔌 Optional REA (Reverse Engineer Anything) MCP Integration

AppAutopsy integrates seamlessly with [REA (Reverse Engineer Anything)](https://github.com/morluto/rea) for advanced decompilation and class analysis:

```bash
npx rea-agents setup
```
Once configured, AppAutopsy automatically utilizes REA's advertised tools (`inspect_android_package`, `open_binary`, `open_bundle_resources`) when available, while preserving evidence references, digests, and confidence scores.

---

## 🛡️ Safety, Legal & Privacy Guardrails

- **Explicit Authorization Only**: Analyze only software and devices you own or are expressly authorized to assess.
- **No Sandbox Violation**: Never extracts protected `/data/data/<package>` private storage, tokens, or plaintext credentials.
- **Zero Hallucination Policy**: Every claim in an AppAutopsy report is tagged with:
  - `status`: `observed` | `inferred` | `unknown`
  - `confidence`: `high` | `medium` | `low`
  - `source_ref`: tool evidence ID, file path, or digest.
- **Data Redaction**: The skill instructs the agent to redact sensitive personal records and secret tokens before inclusion in reports.

---

## 📂 Repository Structure

```text
appautopsy/
├── install                   # Universal cross-platform entrypoint (python install appautopsy)
├── doctor                    # Toolchain & REA readiness checker (python doctor appautopsy)
├── install.py                # Python alias entrypoint (python install.py)
├── install.ps1               # Windows PowerShell wrapper
├── install.sh                # macOS/Linux Bash wrapper
├── setup.bat                 # Windows Command Prompt wrapper
├── plugin.json               # Antigravity plugin manifest
├── README.md                 # User documentation & execution guide
├── LICENSE                   # Open-source MIT license
├── assets/
│   ├── logo.png              # Plugin visual branding (PNG)
│   └── logo.svg              # Plugin visual branding (SVG)
├── references/
│   └── evidence-ledger-schema.md # Machine-readable proof ledger schema
├── templates/
│   ├── app-analysis-report.md
│   ├── comparison-report.md
│   ├── new-app-blueprint.md
│   └── web/
│       └── report-dashboard.html # Interactive localhost dashboard template
├── scripts/
│   ├── install-skills.py     # Portable interactive & CLI installer
│   ├── doctor.py             # Environment & REA diagnostics
│   ├── store-intel.py        # Play Store & App Store public metadata/review fetcher
│   ├── market-model.py       # Pain-point miner, impact scorer & 2-layer financial model
│   ├── render-report.py      # Localhost HTML dashboard renderer & HTTP server
│   ├── package-skills.py     # Standalone Agensi.io zip packager
│   ├── test_*.py             # Offline unit test suite
│   ├── android-discover.sh   # Linux/macOS POSIX ADB discovery script
│   └── android-discover.ps1  # Windows native PowerShell ADB discovery script
├── skills/
│   ├── appautopsy/              # Main /appautopsy skill
│   │   ├── SKILL.md
│   │   ├── references/       # Evidence model, REA notes, capability specs
│   │   ├── scripts/          # Bundled discovery tooling
│   │   └── templates/        # Analysis, comparison, blueprint templates
│   ├── appautopsy-discover/     # /appautopsy-discover skill
│   │   ├── SKILL.md
│   │   └── scripts/
│   ├── appautopsy-compare/      # /appautopsy-compare skill
│   │   ├── SKILL.md
│   │   └── templates/
│   └── appautopsy-blueprint/    # /appautopsy-blueprint skill
│       ├── SKILL.md
│       └── templates/
```

---

## 🤝 Contributing

Contributions are warmly welcomed! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines and testing protocols.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
