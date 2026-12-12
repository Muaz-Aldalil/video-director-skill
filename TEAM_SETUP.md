# Team Onboarding Guide — `/video-director` Studio Setup

This repository is packaged as a **self-contained Antigravity plugin** (`plugin.json` + `rules/AGENTS.md` + `skills/` + `agents/` + `scripts/` + `tests/`) so every teammate can replicate the exact same `/video-director` v3.0.0 studio environment — including the **Immutable Zero-Music Policy**, **7 motion style packs**, **bundled Remotion/FFmpeg/Captions skills**, **6 companion CC0 SFX & explainer skills**, **Playwright Chromium (Engine B)**, and **ArtCraft Suite + EffectCraft MCP (Engine C)**.

---

## Option 1 — Zero-Friction Agent Setup (Copy-Paste Prompt for Your Team)

Send the prompt below to any teammate. They paste it directly into **Antigravity** (or Claude Code / Codex / Cursor / OpenCode) on **Windows, macOS, or Linux**, and their AI agent handles the full installation, verification, and ArtCraft MCP wiring automatically:

```text
Set up the complete /video-director v3.0.0 studio plugin, tools, companion skills, and ArtCraft Suite + EffectCraft MCP on my machine from https://github.com/Muaz-Aldalil/video-director-skill.git.

Follow these exact steps and guardrails:

1. Install / Update the Self-Contained Plugin:
   - Detect my OS (Windows vs. macOS/Linux).
   - If I am using Antigravity: clone (or `git pull --ff-only` if already cloned) `https://github.com/Muaz-Aldalil/video-director-skill.git` into `~/.gemini/config/plugins/video-director`.
   - If I am using another agent (Claude Code, Codex, Cursor, OpenCode): also run `npx -y skills add Muaz-Aldalil/video-director-skill -g -y` AND keep a local clone (e.g., `~/video-director-skill`) for `scripts/video_director.py` and `rules/AGENTS.md`.
   - Check if an older loose skill exists at `~/.gemini/config/skills/video-director`; if so, warn me so it does not shadow the plugin.

2. Run the Official Idempotent Team Bootstrapper:
   - Windows (PowerShell):
     `powershell -NoProfile -ExecutionPolicy Bypass -File "$HOME\.gemini\config\plugins\video-director\scripts\setup-windows.ps1"`
     (If I provide a local/shared ArtCraft installers folder, pass `-ArtCraftInstallerDir "<path>"`.)
   - macOS / Linux (Bash):
     `bash "$HOME/.gemini/config/plugins/video-director/scripts/setup-mac.sh"`
   - This checks/installs Git, Python 3.10+, Node.js LTS, FFmpeg + FFprobe, `uv`, Playwright Chromium (Engine B), and the 6 global `Barty-Bart/motion-graphics` companion skills (`sound-effects`, `motion-broll`, `object-separation`, `explainer-default`, `explainer-engaging`, `explainer-high-energy`).

3. ArtCraft Suite + EffectCraft MCP (Engine C — STRICT ZERO-MUSIC RULE):
   - Check whether the 5 approved ArtCraft apps are installed: `EffectCraft`, `FilmCraft`, `PhotoCraft`, `VectorCraft`, `SoundCraft`.
   - HARD RULE: NEVER install, open, or recommend `LoopCraft` (music workstation — strictly forbidden by `POLICY_LOCK.md` and `rules/AGENTS.md`). If `LoopCraft` is detected on my machine, warn me immediately to uninstall it.
   - If any of the 5 approved ArtCraft apps are missing: pause, give me the official download links (`https://getartcraft.com` and `https://github.com/storytold/craft-launcher`), tell me to install ONLY those 5 apps (excluding `LoopCraft`), and ask me to reply "done" once finished.
   - Once ArtCraft is installed, re-run the setup script so it automatically registers `effectcraft` (`effectcraft-cli mcp --autosave`) into `~/.gemini/config/mcp_config.json` (backing up the existing file to `.bak` and writing UTF-8 without BOM).

4. Verify Everything With Fresh Command Outputs (Never Guess):
   - Run `python scripts/video_director.py doctor` inside the plugin directory and confirm `core_ready: true` and ArtCraft CLI detection.
   - Run `python -m unittest discover -s tests -v` inside the plugin directory and confirm 100% of unit tests pass.
   - Verify `rules/AGENTS.md` and `skills/video-director/POLICY_LOCK.md` are intact (NEVER modify, weaken, or delete them).

5. Final Handover Report:
   - Print a concise Readiness Table covering: Core Binaries (`git`, `python`, `node`, `ffmpeg`, `ffprobe`, `uv`), Plugin Path, Zero-Music Policy Lock status, Companion CC0 SFX Skills, Playwright Chromium, 5 Approved ArtCraft Apps, EffectCraft MCP registration, and Unit Test pass count.
   - Remind me to reload/restart Antigravity (and ensure **Video Director** is enabled in Plugins Manager) so the plugin, Zero-Music rule, and `effectcraft` MCP activate.
   - If I plan to use optional cloud AI providers, remind me to enable and sign in to `canva`, `kling-ai`, `invideo`, and `gemini-api` under my own account in Antigravity Plugins Manager (never commit or share API keys).
```

---

## Option 2 — Direct One-Command Manual Setup

### Windows (PowerShell 5.1+)

```powershell
git clone https://github.com/Muaz-Aldalil/video-director-skill.git "$env:USERPROFILE\.gemini\config\plugins\video-director"
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\.gemini\config\plugins\video-director\scripts\setup-windows.ps1"
```

Optional flags:
- `-DryRun` — Preview every action without modifying your system.
- `-ArtCraftInstallerDir "Z:\TeamInstallers\ArtCraft"` — Automatically run approved ArtCraft `.exe`/`.msi` installers from a shared team drive/USB (automatically skips any `*loopcraft*` filename).
- `-SkipWinget`, `-SkipCompanions`, `-SkipPlaywright` — Skip individual stages on metered/offline connections.

### macOS / Linux (Bash)

```bash
git clone https://github.com/Muaz-Aldalil/video-director-skill.git "$HOME/.gemini/config/plugins/video-director"
bash "$HOME/.gemini/config/plugins/video-director/scripts/setup-mac.sh"
```

Optional flags: `--dry-run`, `--skip-brew`, `--skip-companions`, `--skip-playwright`, `--install-dir <path>`.

---

## ArtCraft Suite Setup (5 Approved Apps Only)

Download the official open-source ArtCraft Launcher from:
- Website: **https://getartcraft.com**
- Official Launcher Repo: **https://github.com/storytold/craft-launcher**

Install **ONLY** the 5 approved apps below:

| App | Role in `/video-director` | Approved? |
| :--- | :--- | :--- |
| **EffectCraft** (`effectcraft-cli`) | Engine C keyframe motion graphics, 3D layers, particles, ProRes/WebM alpha, live MCP | YES |
| **FilmCraft** (`filmcraft-cli`) | Non-linear video editing & timeline assembly | YES |
| **PhotoCraft** (`photocraft-cli`) | Image retouching, plates, and thumbnail prep | YES |
| **VectorCraft** (`vectorcraft-cli`) | Clean SVG vector graphics, icons, and logos | YES |
| **SoundCraft** (`soundcraft-cli`) | Non-musical SFX editing, speech cleanup, foley prep | YES |
| **LoopCraft** | Music/DAW workstation | **FORBIDDEN (`POLICY_LOCK.md`) — DO NOT INSTALL** |

After installing ArtCraft, re-run the setup script. It dynamically detects your OS path to `effectcraft-cli` and safely merges the MCP server entry into `~/.gemini/config/mcp_config.json` (creating a `.bak` backup first):

```json
{
  "mcpServers": {
    "effectcraft": {
      "command": "<detected path to effectcraft-cli>",
      "args": ["mcp", "--autosave"]
    }
  }
}
```

> **Cross-platform rule:** Never commit a hardcoded `C:\Program Files\...` path into this repository; let `setup-windows.ps1` / `setup-mac.sh` detect the local binary path per machine.

---

## Keeping the Whole Team Updated (2-Second Sync)

Whenever `/video-director` is updated on `main`, teammates pull the latest version with one command:

```bash
git -C ~/.gemini/config/plugins/video-director pull --ff-only
```

Then reload Antigravity if `plugin.json` or `rules/AGENTS.md` changed.

---

## Team Best Practices, Secrets & Licensing

1. **Keep Client/Company Brand Kits in a Private Repo:**
   Store proprietary logos, fonts, `brand_kit.json`, and `pronunciation-map.json` in a separate **private** team repository (e.g., `your-org/video-brand-kits`), never inside the public `video-director-skill` repo.
2. **Optional Marketplace Cloud Plugins (`canva`, `kling-ai`, `invideo`, `gemini-api`):**
   Each teammate enables and authenticates these optional plugins with their own account inside Antigravity Plugins Manager. Never commit API keys or `.env` files to Git.
3. **Engine Licensing Check for Teams of 4+:**
   - **Engine B (HTML `seek(t)` + Playwright Chromium + FFmpeg):** Open-source, zero seat fees.
   - **Engine C (ArtCraft Suite — MIT / Apache-2.0):** Open-source, zero seat fees.
   - **Engine A (Remotion):** Free for individuals and teams of up to 3 people; teams of **4+ people** require a Remotion Company License (`remotion.dev/license`). Default to Engine B or Engine C when commercial team licensing is not in place.
4. **Immutable Zero-Music Policy:**
   `rules/AGENTS.md` and `skills/video-director/POLICY_LOCK.md` are enforced automatically across every project and verified by `scripts/policy_guard.py`. Background music, melodies, and `LoopCraft` remain strictly prohibited.
