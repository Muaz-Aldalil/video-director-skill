<#
.SYNOPSIS
  Idempotent Windows Team Bootstrapper for /video-director (Antigravity / Multi-Agent Studio).
.DESCRIPTION
  Installs/verifies Python, Node.js, FFmpeg, uv, Playwright Chromium, companion CC0 SFX &
  explainer skills, clones/updates the self-contained video-director plugin, checks the
  5 approved ArtCraft Suite apps (never LoopCraft), wires EffectCraft MCP safely into
  ~/.gemini/config/mcp_config.json, and verifies readiness with doctor + unit tests.
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts\setup-windows.ps1
  powershell -ExecutionPolicy Bypass -File scripts\setup-windows.ps1 -ArtCraftInstallerDir "Z:\TeamInstallers\ArtCraft"
  powershell -ExecutionPolicy Bypass -File scripts\setup-windows.ps1 -DryRun
#>

[CmdletBinding()]
param(
    [string]$RepoUrl = "https://github.com/Muaz-Aldalil/video-director-skill.git",
    [string]$InstallDir = (Join-Path $env:USERPROFILE ".gemini\config\plugins\video-director"),
    [string]$ArtCraftInstallerDir = "",
    [switch]$SkipWinget,
    [switch]$SkipPlaywright,
    [switch]$SkipCompanions,
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

function Write-Step([string]$Msg) { Write-Host "`n==> $Msg" -ForegroundColor Cyan }
function Write-Ok([string]$Msg)   { Write-Host "  [OK] $Msg" -ForegroundColor Green }
function Write-Warn([string]$Msg) { Write-Host "  [WARN] $Msg" -ForegroundColor Yellow }

function Test-Command([string]$Name) {
    return [bool](Get-Command $Name -ErrorAction SilentlyContinue)
}

function Ensure-WingetPackage([string]$CmdName, [string]$WingetId, [string]$Label) {
    if (Test-Command $CmdName) {
        Write-Ok "$Label already on PATH ($( (Get-Command $CmdName).Source ))"
        return
    }
    if ($SkipWinget) {
        Write-Warn "$Label missing (-SkipWinget set); install manually: winget install --id $WingetId -e"
        return
    }
    if (-not (Test-Command "winget")) {
        Write-Warn "winget unavailable; install $Label manually ($WingetId)"
        return
    }
    if ($DryRun) {
        Write-Ok "[DRY-RUN] Would run: winget install --id $WingetId -e --accept-package-agreements --accept-source-agreements"
        return
    }
    Write-Host "  Installing $Label ($WingetId)..."
    winget install --id $WingetId -e --accept-package-agreements --accept-source-agreements
}

Write-Step "1/6 Checking core local runtimes (Git, Python, Node.js, FFmpeg, uv)"
Ensure-WingetPackage -CmdName "git"    -WingetId "Git.Git"           -Label "Git"
Ensure-WingetPackage -CmdName "python" -WingetId "Python.Python.3.13" -Label "Python 3"
Ensure-WingetPackage -CmdName "node"   -WingetId "OpenJS.NodeJS.LTS" -Label "Node.js LTS"
Ensure-WingetPackage -CmdName "ffmpeg" -WingetId "Gyan.FFmpeg"       -Label "FFmpeg + FFprobe"
Ensure-WingetPackage -CmdName "uv"     -WingetId "astral-sh.uv"      -Label "uv (optional Python runner)"

Write-Step "2/6 Installing or updating video-director Antigravity plugin ($InstallDir)"
$scriptRepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$normInstall = [System.IO.Path]::GetFullPath($InstallDir).TrimEnd('\')
$normScriptRoot = [System.IO.Path]::GetFullPath($scriptRepoRoot).TrimEnd('\')

if ($normInstall -ieq $normScriptRoot) {
    Write-Ok "Already running inside target plugin directory: $InstallDir"
} elseif (Test-Path (Join-Path $InstallDir ".git")) {
    if ($DryRun) {
        Write-Ok "[DRY-RUN] Would update existing git clone: git -C `"$InstallDir`" pull --ff-only"
    } else {
        git -C $InstallDir pull --ff-only
        if ($LASTEXITCODE -eq 0) {
            Write-Ok "Updated existing plugin clone at $InstallDir"
        } else {
            Write-Warn "git pull --ff-only exited $LASTEXITCODE at $InstallDir (check local changes or network)."
        }
    }
} else {
    if ($DryRun) {
        Write-Ok "[DRY-RUN] Would clone $RepoUrl -> $InstallDir"
    } else {
        $parentDir = Split-Path $InstallDir -Parent
        New-Item -ItemType Directory -Force -Path $parentDir | Out-Null
        if (Test-Path $InstallDir) {
            $backup = "${InstallDir}.bak-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
            Move-Item -Path $InstallDir -Destination $backup
            Write-Warn "Backed up pre-existing non-git plugin folder to $backup"
        }
        git clone $RepoUrl $InstallDir
        if ($LASTEXITCODE -ne 0) { throw "git clone failed with exit code $LASTEXITCODE" }
        Write-Ok "Cloned plugin to $InstallDir"
    }
}

# Detect shadow loose skill copy that could override or drift from plugin
$looseSkill = Join-Path $env:USERPROFILE ".gemini\config\skills\video-director"
if (Test-Path $looseSkill) {
    Write-Warn "Loose skill detected at $looseSkill — remove or sync it so it does not shadow the plugin copy."
}

Write-Step "3/6 Installing companion CC0 SFX & explainer skills (Barty-Bart/motion-graphics)"
$companions = @(
    "Barty-Bart/motion-graphics@sound-effects",
    "Barty-Bart/motion-graphics@motion-broll",
    "Barty-Bart/motion-graphics@object-separation",
    "Barty-Bart/motion-graphics@explainer-default",
    "Barty-Bart/motion-graphics@explainer-engaging",
    "Barty-Bart/motion-graphics@explainer-high-energy"
)
if ($SkipCompanions) {
    Write-Ok "Skipped companion skills (-SkipCompanions)"
} elseif (-not (Test-Command "npx")) {
    Write-Warn "npx not found yet; open a new terminal after Node.js install and run: npx skills add Barty-Bart/motion-graphics@sound-effects"
} else {
    foreach ($pkg in $companions) {
        if ($DryRun) {
            Write-Ok "[DRY-RUN] Would run: npx -y skills add $pkg -g -y"
        } else {
            Write-Host "  Installing $pkg globally..."
            npx -y skills add $pkg -g -y
            if ($LASTEXITCODE -ne 0) {
                Write-Warn "Companion install returned exit $LASTEXITCODE for $pkg (retry manually if offline)."
            }
        }
    }
}

Write-Step "4/6 Checking headless Chromium for HTML seek(t) Engine B"
$pwCache = Join-Path $env:LOCALAPPDATA "ms-playwright"
$hasHeadlessShell = (Test-Path $pwCache) -and (Get-ChildItem $pwCache -Directory -Filter "chromium_headless_shell*" -ErrorAction SilentlyContinue)
if ($hasHeadlessShell) {
    Write-Ok "Playwright Chromium headless shell already cached in $pwCache"
} elseif ($SkipPlaywright) {
    Write-Ok "Skipped Playwright Chromium (-SkipPlaywright)"
} elseif ($DryRun) {
    Write-Ok "[DRY-RUN] Would run: npx -y playwright install chromium"
} elseif (Test-Command "npx") {
    npx -y playwright install chromium
    if ($LASTEXITCODE -eq 0) { Write-Ok "Installed Playwright Chromium" } else { Write-Warn "Playwright Chromium install failed; Edge/Chrome fallback still works." }
}

Write-Step "5/6 Checking ArtCraft Suite (5 approved apps — NEVER LoopCraft) & EffectCraft MCP"
$approvedApps = @(
    @{ Folder="EffectCraft"; Cli="effectcraft-cli.exe" },
    @{ Folder="FilmCraft";   Cli="filmcraft-cli.exe" },
    @{ Folder="PhotoCraft";  Cli="photocraft-cli.exe" },
    @{ Folder="VectorCraft"; Cli="vectorcraft-cli.exe" },
    @{ Folder="SoundCraft";  Cli="soundcraft-cli.exe" }
)

# Forbidden LoopCraft check (Immutable Zero-Music Policy)
$loopPaths = @(
    (Join-Path $env:ProgramFiles "ArtCraft\LoopCraft"),
    (Join-Path $env:LOCALAPPDATA "ArtCraft\LoopCraft")
)
foreach ($lp in $loopPaths) {
    if (Test-Path $lp) {
        Write-Warn "POLICY WARNING: LoopCraft detected at $lp. Uninstall LoopCraft (music workstation is forbidden by POLICY_LOCK.md)."
    }
}

# Optional team-shared offline ArtCraft installer folder
if ($ArtCraftInstallerDir -and (Test-Path $ArtCraftInstallerDir)) {
    $installers = Get-ChildItem -Path $ArtCraftInstallerDir -File | Where-Object {
        $_.Extension -in ".exe", ".msi" -and $_.Name -notmatch "loopcraft"
    }
    foreach ($inst in $installers) {
        if ($DryRun) {
            Write-Ok "[DRY-RUN] Would launch approved ArtCraft installer: $($inst.FullName)"
        } else {
            Write-Host "  Running installer: $($inst.Name)..."
            if ($inst.Extension -eq ".msi") {
                Start-Process msiexec.exe -ArgumentList "/i `"$($inst.FullName)`" /passive" -Wait
            } else {
                Start-Process $inst.FullName -Wait
            }
        }
    }
}

$effectCraftCli = $null
$missingArtCraft = @()
foreach ($app in $approvedApps) {
    $cands = @(
        (Join-Path $env:ProgramFiles "ArtCraft\$($app.Folder)\$($app.Cli)"),
        (Join-Path $env:LOCALAPPDATA "ArtCraft\$($app.Folder)\$($app.Cli)")
    )
    $found = $cands | Where-Object { Test-Path $_ } | Select-Object -First 1
    if ($found) {
        Write-Ok "$($app.Folder) found: $found"
        if ($app.Folder -eq "EffectCraft") { $effectCraftCli = $found }
    } else {
        $missingArtCraft += $app.Folder
    }
}
if ($missingArtCraft.Count -gt 0) {
    Write-Warn "Missing ArtCraft app(s): $($missingArtCraft -join ', ')"
    Write-Host "  Install via ArtCraft Launcher: https://getartcraft.com  (or https://github.com/storytold/craft-launcher)" -ForegroundColor Yellow
    Write-Host "  Install ONLY: EffectCraft, FilmCraft, PhotoCraft, VectorCraft, SoundCraft — DO NOT install LoopCraft." -ForegroundColor Yellow
}

# Wire EffectCraft MCP cleanly into ~/.gemini/config/mcp_config.json
if ($effectCraftCli) {
    $mcpFile = Join-Path $env:USERPROFILE ".gemini\config\mcp_config.json"
    if ($DryRun) {
        Write-Ok "[DRY-RUN] Would register 'effectcraft' MCP ($effectCraftCli mcp --autosave) in $mcpFile"
    } else {
        $mcpDir = Split-Path $mcpFile -Parent
        New-Item -ItemType Directory -Force -Path $mcpDir | Out-Null
        if (Test-Path $mcpFile) {
            Copy-Item -Path $mcpFile -Destination "$mcpFile.bak" -Force
            $rawJson = Get-Content $mcpFile -Raw -Encoding UTF8
            $cfg = if ([string]::IsNullOrWhiteSpace($rawJson)) { $null } else { $rawJson | ConvertFrom-Json }
        }
        if (-not $cfg) {
            $cfg = [PSCustomObject]@{ mcpServers = [PSCustomObject]@{} }
        }
        if (-not $cfg.mcpServers) {
            $cfg | Add-Member -NotePropertyName "mcpServers" -NotePropertyValue ([PSCustomObject]@{}) -Force
        }
        $entry = [PSCustomObject]@{
            command = $effectCraftCli
            args    = @("mcp", "--autosave")
        }
        $cfg.mcpServers | Add-Member -NotePropertyName "effectcraft" -NotePropertyValue $entry -Force
        $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
        [System.IO.File]::WriteAllText($mcpFile, (($cfg | ConvertTo-Json -Depth 10) + "`n"), $utf8NoBom)
        Write-Ok "Registered 'effectcraft' MCP in $mcpFile (UTF-8 no BOM; backup saved to $mcpFile.bak)"
    }
}

Write-Step "6/6 Running readiness verification (doctor + unit tests)"
$verifyRoot = if (-not $DryRun -and (Test-Path (Join-Path $InstallDir "scripts\video_director.py"))) { $InstallDir } else { $scriptRepoRoot }
if (-not (Test-Command "python")) {
    Write-Warn "Python not on PATH yet—restart your terminal and run: python `"$verifyRoot\scripts\video_director.py`" doctor"
    exit 0
}

python (Join-Path $verifyRoot "scripts\video_director.py") doctor
$docRc = $LASTEXITCODE
if (-not $DryRun) {
    Push-Location $verifyRoot
    try {
        python -m unittest discover -s tests -q
        $testRc = $LASTEXITCODE
    } finally {
        Pop-Location
    }
} else {
    Write-Ok "[DRY-RUN] Skipped full unittest run (run: python -m unittest discover -s tests -v)"
    $testRc = 0
}

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "Video Director Team Setup Complete (doctor=$docRc, tests=$testRc)" -ForegroundColor Cyan
Write-Host "Plugin Path : $verifyRoot"
Write-Host "Next        : Reload Antigravity (or toggle [Video Director] in Plugins Manager) and invoke /video-director."
Write-Host "Updates     : git -C `"$InstallDir`" pull --ff-only"
Write-Host "============================================================" -ForegroundColor Cyan
if ($docRc -ne 0 -or $testRc -ne 0) { exit 1 }
exit 0
