#!/usr/bin/env bash
# Idempotent macOS / Linux Team Bootstrapper for /video-director (Antigravity / Multi-Agent Studio).
# Usage:
#   bash scripts/setup-mac.sh
#   bash scripts/setup-mac.sh --dry-run
#   bash scripts/setup-mac.sh --skip-brew --skip-playwright

set -euo pipefail

REPO_URL="https://github.com/Muaz-Aldalil/video-director-skill.git"
INSTALL_DIR="${HOME}/.gemini/config/plugins/video-director"
SKIP_BREW=0
SKIP_PLAYWRIGHT=0
SKIP_COMPANIONS=0
DRY_RUN=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --repo-url) REPO_URL="$2"; shift 2 ;;
    --install-dir) INSTALL_DIR="$2"; shift 2 ;;
    --skip-brew) SKIP_BREW=1; shift ;;
    --skip-playwright) SKIP_PLAYWRIGHT=1; shift ;;
    --skip-companions) SKIP_COMPANIONS=1; shift ;;
    --dry-run) DRY_RUN=1; shift ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

SCRIPT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
step() { printf "\n==> %s\n" "$1"; }
ok()   { printf "  [OK] %s\n" "$1"; }
warn() { printf "  [WARN] %s\n" "$1"; }

ensure_brew_pkg() {
  local cmd="$1" pkg="$2" label="$3"
  if command -v "$cmd" >/dev/null 2>&1; then
    ok "$label already on PATH ($(command -v "$cmd"))"
    return
  fi
  if [[ "$SKIP_BREW" -eq 1 ]] || ! command -v brew >/dev/null 2>&1; then
    warn "$label missing; install manually ($pkg)"
    return
  fi
  if [[ "$DRY_RUN" -eq 1 ]]; then
    ok "[DRY-RUN] Would run: brew install $pkg"
  else
    brew install "$pkg"
  fi
}

step "1/6 Checking core local runtimes (git, python3, node, ffmpeg, uv)"
ensure_brew_pkg git git "Git"
ensure_brew_pkg python3 python@3.13 "Python 3"
ensure_brew_pkg node node "Node.js"
ensure_brew_pkg ffmpeg ffmpeg "FFmpeg + FFprobe"
ensure_brew_pkg uv uv "uv"

step "2/6 Installing or updating video-director Antigravity plugin (${INSTALL_DIR})"
if [[ "${INSTALL_DIR%/}" == "${SCRIPT_ROOT%/}" ]]; then
  ok "Already running inside target plugin directory: ${INSTALL_DIR}"
elif [[ -d "${INSTALL_DIR}/.git" ]]; then
  if [[ "$DRY_RUN" -eq 1 ]]; then
    ok "[DRY-RUN] Would run: git -C \"${INSTALL_DIR}\" pull --ff-only"
  else
    git -C "${INSTALL_DIR}" pull --ff-only
    ok "Updated existing plugin clone at ${INSTALL_DIR}"
  fi
else
  if [[ "$DRY_RUN" -eq 1 ]]; then
    ok "[DRY-RUN] Would clone ${REPO_URL} -> ${INSTALL_DIR}"
  else
    mkdir -p "$(dirname "${INSTALL_DIR}")"
    if [[ -d "${INSTALL_DIR}" ]]; then
      BACKUP="${INSTALL_DIR}.bak-$(date +%Y%m%d-%H%M%S)"
      mv "${INSTALL_DIR}" "${BACKUP}"
      warn "Backed up pre-existing non-git plugin directory to ${BACKUP}"
    fi
    git clone "${REPO_URL}" "${INSTALL_DIR}"
    ok "Cloned plugin to ${INSTALL_DIR}"
  fi
fi

LOOSE_SKILL="${HOME}/.gemini/config/skills/video-director"
if [[ -d "${LOOSE_SKILL}" ]]; then
  warn "Loose skill detected at ${LOOSE_SKILL} — remove or sync it so it does not shadow the plugin."
fi

step "3/6 Installing companion CC0 SFX & explainer skills (Barty-Bart/motion-graphics)"
COMPANIONS=(
  "Barty-Bart/motion-graphics@sound-effects"
  "Barty-Bart/motion-graphics@motion-broll"
  "Barty-Bart/motion-graphics@object-separation"
  "Barty-Bart/motion-graphics@explainer-default"
  "Barty-Bart/motion-graphics@explainer-engaging"
  "Barty-Bart/motion-graphics@explainer-high-energy"
)
if [[ "$SKIP_COMPANIONS" -eq 1 ]]; then
  ok "Skipped companion skills (--skip-companions)"
elif ! command -v npx >/dev/null 2>&1; then
  warn "npx not found; install Node.js then run: npx skills add Barty-Bart/motion-graphics@sound-effects"
else
  for pkg in "${COMPANIONS[@]}"; do
    if [[ "$DRY_RUN" -eq 1 ]]; then
      ok "[DRY-RUN] Would run: npx -y skills add ${pkg} -g -y"
    else
      npx -y skills add "${pkg}" -g -y || warn "Failed to install ${pkg} (retry when online)."
    fi
  done
fi

step "4/6 Checking headless Chromium for HTML seek(t) Engine B"
if [[ "$SKIP_PLAYWRIGHT" -eq 1 ]]; then
  ok "Skipped Playwright Chromium (--skip-playwright)"
elif [[ "$DRY_RUN" -eq 1 ]]; then
  ok "[DRY-RUN] Would run: npx -y playwright install chromium"
elif command -v npx >/dev/null 2>&1; then
  npx -y playwright install chromium || warn "Playwright Chromium install failed; Chrome/Chromium fallback still works."
fi

step "5/6 Checking ArtCraft Suite (5 approved apps — NEVER LoopCraft) & EffectCraft MCP"
if [[ -d "/Applications/LoopCraft.app" ]] || command -v loopcraft-cli >/dev/null 2>&1; then
  warn "POLICY WARNING: LoopCraft detected. Uninstall LoopCraft (music workstation is forbidden by POLICY_LOCK.md)."
fi

EFFECTCRAFT_CLI=""
for app in EffectCraft FilmCraft PhotoCraft VectorCraft SoundCraft; do
  cli="$(echo "$app" | tr '[:upper:]' '[:lower:]')-cli"
  found=""
  if command -v "$cli" >/dev/null 2>&1; then
    found="$(command -v "$cli")"
  elif [[ -x "/Applications/${app}.app/Contents/MacOS/${cli}" ]]; then
    found="/Applications/${app}.app/Contents/MacOS/${cli}"
  elif [[ -x "${HOME}/.local/bin/${cli}" ]]; then
    found="${HOME}/.local/bin/${cli}"
  fi
  if [[ -n "$found" ]]; then
    ok "${app} found: ${found}"
    if [[ "$app" == "EffectCraft" ]]; then EFFECTCRAFT_CLI="$found"; fi
  else
    warn "Missing ArtCraft app: ${app} (install via https://getartcraft.com or https://github.com/storytold/craft-launcher)"
  fi
done

if [[ -n "$EFFECTCRAFT_CLI" ]]; then
  MCP_FILE="${HOME}/.gemini/config/mcp_config.json"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    ok "[DRY-RUN] Would register 'effectcraft' MCP (${EFFECTCRAFT_CLI} mcp --autosave) in ${MCP_FILE}"
  else
    python3 - "$MCP_FILE" "$EFFECTCRAFT_CLI" <<'PYEOF'
import json, shutil, sys
from pathlib import Path

mcp_path = Path(sys.argv[1])
cli_path = sys.argv[2]
mcp_path.parent.mkdir(parents=True, exist_ok=True)
if mcp_path.is_file():
    shutil.copy2(mcp_path, mcp_path.with_suffix(".json.bak"))
    data = json.loads(mcp_path.read_text(encoding="utf-8"))
else:
    data = {}
data.setdefault("mcpServers", {})["effectcraft"] = {
    "command": cli_path,
    "args": ["mcp", "--autosave"],
}
mcp_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
PYEOF
    ok "Registered 'effectcraft' MCP in ${MCP_FILE}"
  fi
fi

step "6/6 Running readiness verification (doctor + unit tests)"
VERIFY_ROOT="${SCRIPT_ROOT}"
if [[ "$DRY_RUN" -eq 0 ]] && [[ -f "${INSTALL_DIR}/scripts/video_director.py" ]]; then
  VERIFY_ROOT="${INSTALL_DIR}"
fi
python3 "${VERIFY_ROOT}/scripts/video_director.py" doctor
if [[ "$DRY_RUN" -eq 0 ]]; then
  (cd "${VERIFY_ROOT}" && python3 -m unittest discover -s tests -q)
else
  ok "[DRY-RUN] Skipped full unittest run"
fi

printf "\n============================================================\n"
printf "Video Director Team Setup Complete\n"
printf "Plugin Path : %s\n" "${VERIFY_ROOT}"
printf "Updates     : git -C \"%s\" pull --ff-only\n" "${INSTALL_DIR}"
printf "============================================================\n"
