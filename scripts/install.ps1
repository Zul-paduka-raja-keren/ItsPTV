# ItsPTV Windows Installation Script

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "ItsPTV Installation Script for Windows" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

# Check for admin privileges
$currentPrincipal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $currentPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host "❌ Please run as Administrator" -ForegroundColor Red
    exit 1
}

# Check Python
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version
    Write-Host "✓ $pythonVersion found" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python 3.8+ from python.org" -ForegroundColor Red
    exit 1
}

# Check FFmpeg
Write-Host "Checking FFmpeg installation..." -ForegroundColor Yellow
try {
    $ffmpegVersion = ffmpeg -version | Select-Object -First 1
    Write-Host "✓ FFmpeg found" -ForegroundColor Green
} catch {
    Write-Host "❌ FFmpeg not found. Please install from ffmpeg.org" -ForegroundColor Red
    exit 1
}

# Install Python dependencies
Write-Host ""
Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

# Install ItsPTV
Write-Host ""
Write-Host "Installing ItsPTV..." -ForegroundColor Yellow
pip install -e .

# Create directories
Write-Host ""
Write-Host "Creating directories..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path "C:\itsptv"
New-Item -ItemType Directory -Force -Path "C:\itsptv\logs"

# Generate configuration
Write-Host ""
Write-Host "Generating configuration..." -ForegroundColor Yellow
itsptv init --config C:\itsptv\config.yaml

Write-Host ""
Write-Host "=========================================" -ForegroundColor Green
Write-Host "✅ Installation Complete!" -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1. Edit configuration: notepad C:\itsptv\config.yaml"
Write-Host "  2. Start ItsPTV: itsptv start --config C:\itsptv\config.yaml"
Write-Host "  3. Access dashboard: http://localhost:8080"
Write-Host ""