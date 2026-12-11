$Root = Split-Path -Parent $PSScriptRoot
$Py = Join-Path $Root '.venv\Scripts\python.exe'
if (!(Test-Path $Py)) { $Py = 'python' }
$env:PYTHONPATH = "$Root;$Root\backend"
Write-Host 'Starting FastAPI Backend on http://127.0.0.1:8000 ...' -ForegroundColor Cyan
$ApiProc = Start-Process -FilePath $Py -ArgumentList '-m','uvicorn','app.main:app','--app-dir',"$Root\backend",'--host','0.0.0.0','--port','8000','--log-level','warning' -PassThru -NoNewWindow
Start-Sleep -Seconds 2
Write-Host 'Starting Mobile-Responsive React UI on http://localhost:5173 ...' -ForegroundColor Green
try { Push-Location (Join-Path $Root 'ui'); npm run dev } finally { Pop-Location; if ($ApiProc -and !$ApiProc.HasExited) { Stop-Process -Id $ApiProc.Id -Force -ErrorAction SilentlyContinue }; Write-Host 'Neel Auto Paper Trader stopped cleanly.' -ForegroundColor Yellow }
