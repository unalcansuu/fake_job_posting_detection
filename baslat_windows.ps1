# JobShield AI - uygulamayi baslatir (kapatmak icin terminalde Ctrl + C)
Set-Location $PSScriptRoot
& (Join-Path $PSScriptRoot ".venv\Scripts\python.exe") -m streamlit run app.py
