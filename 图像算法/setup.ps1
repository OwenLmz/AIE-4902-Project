param(
    [string]$PythonPath = "python",
    [string]$VenvDir = "",
    [switch]$SkipInstall,
    [switch]$SkipModel
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$WorkspaceRoot = Split-Path -Parent $ProjectRoot

if ([string]::IsNullOrWhiteSpace($VenvDir)) {
    # Keep the virtual environment in an ASCII path. Python venv launchers can
    # fail on some Windows machines when the venv itself lives under Chinese paths.
    $VenvDir = Join-Path $WorkspaceRoot ".image_algo_venv"
}

$VenvPython = Join-Path $VenvDir "Scripts\python.exe"

Set-Location $ProjectRoot
$env:PYTHONUTF8 = "1"

$BasePython = Get-Command $PythonPath -ErrorAction SilentlyContinue
if (-not $BasePython) {
    throw "Python executable not found: $PythonPath. Install Python 3.10-3.12 or run .\setup.ps1 -PythonPath C:\path\to\python.exe"
}
$BaseVersion = (& $BasePython.Source -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')").Trim()
if ($LASTEXITCODE -ne 0) {
    throw "Cannot run base Python: $($BasePython.Source)"
}
$ParsedVersion = [Version]$BaseVersion
if ($ParsedVersion.Major -ne 3 -or $ParsedVersion.Minor -lt 10 -or $ParsedVersion.Minor -gt 12) {
    throw "Unsupported Python $BaseVersion. Use Python 3.10, 3.11, or 3.12."
}

$VenvHealthy = $false
if (Test-Path $VenvPython) {
    $VenvVersionOutput = & $VenvPython -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>$null
    if ($LASTEXITCODE -eq 0 -and $null -ne $VenvVersionOutput) {
        $VenvVersion = ([string]$VenvVersionOutput).Trim()
        $VenvHealthy = $VenvVersion -eq $BaseVersion
    }
}

if (-not $VenvHealthy) {
    Write-Host "Creating or repairing Python $BaseVersion virtual environment..."
    & $BasePython.Source -m venv --clear $VenvDir
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to create virtual environment: $VenvDir"
    }
}

if (-not $SkipInstall) {
    Write-Host "Installing Python dependencies..."
    & $VenvPython -m pip install --upgrade pip
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to upgrade pip."
    }
    & $VenvPython -m pip install -r (Join-Path $ProjectRoot "requirements.txt")
    if ($LASTEXITCODE -ne 0) {
        throw "Dependency installation failed. Review the pip error above."
    }
}

if (-not $SkipModel) {
    Write-Host "Downloading YOLOv8n model if needed..."
    & $VenvPython (Join-Path $ProjectRoot "main.py") --download-model-only
    if ($LASTEXITCODE -ne 0) {
        throw "Model download or validation failed."
    }
}

Write-Host ""
Write-Host "Setup complete."
Write-Host "1. Copy .env.example to .env and set MySQL password."
Write-Host "2. Put test images into images/."
Write-Host "3. Run: $VenvPython main.py"
