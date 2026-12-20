# JobShield AI - Windows kurulumu (yalnizca bir kez calistirin)
Set-Location $PSScriptRoot
$ErrorActionPreference = "Continue"

Write-Host "1/5 Python araniyor..."
$pyKomut = $null
$pyArg = @()
foreach ($v in @("3.13", "3.12", "3.11")) {
    cmd /c "py -$v --version >nul 2>nul"
    if ($LASTEXITCODE -eq 0) { $pyKomut = "py"; $pyArg = @("-$v"); break }
}
if (-not $pyKomut) {
    cmd /c "python --version >nul 2>nul"
    if ($LASTEXITCODE -eq 0) { $pyKomut = "python" }
}
if (-not $pyKomut) {
    Write-Host "Python bulunamadi. python.org'dan Python 3.13 kurun ('Add python.exe to PATH' isaretli) ve tekrar deneyin." -ForegroundColor Red
    exit 1
}
Write-Host ("   Kullanilan: " + $pyKomut + " " + ($pyArg -join " "))

Write-Host "2/5 Sanal ortam olusturuluyor..."
& $pyKomut @pyArg -m venv .venv
$venvPy = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPy)) { Write-Host "Sanal ortam olusturulamadi." -ForegroundColor Red; exit 1 }

Write-Host "3/5 pip guncelleniyor..."
& $venvPy -m pip install --upgrade pip -q

Write-Host "4/5 Paketler kuruluyor (torch buyuk, birkac dakika surebilir)..."
& $venvPy -m pip install torch --index-url https://download.pytorch.org/whl/cpu -q
& $venvPy -m pip install -r requirements.txt -q

Write-Host "5/5 Model notebook'la karsilastiriliyor..."
& $venvPy araclar\kontrol.py

Write-Host ""
Write-Host "Kurulum bitti. Uygulamayi acmak icin: .\baslat_windows.ps1" -ForegroundColor Green
