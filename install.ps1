# install.ps1 - Windows Installation Script
# Cross-Agent Smart Skill Search Package

Write-Host "🚀 Starting Cross-Agent Skill Search Package installation..." -ForegroundColor Cyan

# Detect Python
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    Write-Host "❌ Python not found. Please install Python 3.8+" -ForegroundColor Red
    exit 1
}

$pythonVersion = & python --version 2>&1
Write-Host "✅ Found Python: $pythonVersion" -ForegroundColor Green

$versionMatch = [regex]::Match($pythonVersion.ToString(), '(\d+)\.(\d+)')
if ($versionMatch.Success) {
    $major = [int]$versionMatch.Groups[1].Value
    $minor = [int]$versionMatch.Groups[2].Value
    if ($major -lt 3 -or ($major -eq 3 -and $minor -lt 8)) {
        Write-Host "❌ Python 3.8+ required, found $pythonVersion" -ForegroundColor Red
        exit 1
    }
}

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$skillSrc = Join-Path $scriptDir "skill-src"

if (-not (Test-Path $skillSrc)) {
    Write-Host "❌ skill-src directory not found: $skillSrc" -ForegroundColor Red
    exit 1
}

# Detect Agent
$agent = $env:CURRENT_AGENT
if (-not $agent) {
    $configPath = Join-Path $env:USERPROFILE ".agent-skill-config.yaml"
    if (Test-Path $configPath) {
        $configContent = Get-Content $configPath -Raw
        if ($configContent -match 'current_agent:\s*(\w+)') {
            $agent = $Matches[1]
        }
    }
}

if (-not $agent) {
    $agent = "trae"
}

Write-Host "✅ Detected Agent: $agent" -ForegroundColor Green

# Map agent to skill directory
$skillRootMap = @{
    "claude" = "$env:USERPROFILE\.claude\skills"
    "trae" = "$env:USERPROFILE\.trae-cn\skills"
    "openai" = "$env:USERPROFILE\.agents\skills"
    "gemini" = "$env:USERPROFILE\.gemini\skills"
    "cursor" = "$env:USERPROFILE\.cursor\skills"
    "copilot" = "$env:USERPROFILE\.copilot\skills"
    "windsurf" = "$env:USERPROFILE\.windsurf\skills"
    "cline" = "$env:USERPROFILE\.cline\skills"
    "aider" = "$env:USERPROFILE\.aider\skills"
    "kimi" = "$env:USERPROFILE\.kimi\skills"
    "qwen" = "$env:USERPROFILE\.qwen\skills"
}

$skillRoot = $skillRootMap[$agent]
if (-not $skillRoot) {
    $skillRoot = "$env:USERPROFILE\.trae-cn\skills"
}

# Special handling for openai
if ($agent -eq "openai") {
    $codexPath = "$env:USERPROFILE\.codex\skills"
    if (Test-Path $codexPath) {
        $skillRoot = $codexPath
    }
}

Write-Host "📁 Skill root directory: $skillRoot" -ForegroundColor Yellow

# Create target directory
$targetDir = Join-Path $skillRoot "auto-find-skill"
New-Item -ItemType Directory -Path $targetDir -Force | Out-Null

# Copy skill files
Copy-Item -Path "$skillSrc\*" -Destination $targetDir -Recurse -Force
Write-Host "📋 Skill files copied to: $targetDir" -ForegroundColor Green

# Generate initial index
$scriptsDir = Join-Path $targetDir "scripts"
$indexGenerator = Join-Path $scriptsDir "index_generator.py"

if (Test-Path $indexGenerator) {
    Write-Host "🔄 Generating initial index..." -ForegroundColor Yellow
    & python $indexGenerator zh-CN
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Initial index generated successfully" -ForegroundColor Green
    } else {
        Write-Host "⚠️ Index generation failed, you can run it manually later" -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "🎉 Installation complete!" -ForegroundColor Green
Write-Host "   Agent: $agent" -ForegroundColor White
Write-Host "   Skill directory: $targetDir" -ForegroundColor White
Write-Host "   Try typing '找技能' in $agent to test" -ForegroundColor White
