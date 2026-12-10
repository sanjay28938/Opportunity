$ErrorActionPreference = "Stop"

$ProjectRoot = "D:\Opportunity"
$BackendDir = Join-Path $ProjectRoot "backend"
$FrontendDir = Join-Path $ProjectRoot "frontend"
$CloneDbPath = Join-Path $ProjectRoot "scratch\acceptance_test_clone.db"
$PreferredPythonExe = Join-Path $BackendDir "venv\Scripts\python.exe"
$LegacyPythonExe = Join-Path $BackendDir ".venv\Scripts\python.exe"
$PythonExe = if (Test-Path $PreferredPythonExe) { $PreferredPythonExe } else { $LegacyPythonExe }
$NodeExe = (Get-Command node.exe -ErrorAction Stop).Source
$NextEntry = Join-Path $FrontendDir "node_modules\next\dist\bin\next"
$BuildId = Join-Path $FrontendDir ".next\BUILD_ID"
$PidFile = Join-Path $ProjectRoot "scratch\pilot_pids.json"

Write-Host "=== OPPORTUNITYAI LOCAL PILOT LAUNCHER ===" -ForegroundColor Cyan

# Never create a clone from the Main database.
if (-not (Test-Path $CloneDbPath)) {
    throw "Acceptance clone is missing. Refusing to start. Main database will NOT be copied."
}
if (-not (Test-Path $PythonExe)) { throw "Backend virtual-environment Python was not found." }
if (-not (Test-Path $NextEntry)) { throw "Next.js executable was not found. Check frontend dependencies." }
if (-not (Test-Path $BuildId)) { throw "Frontend production build is missing. Run npm run build inside D:\Opportunity\frontend first." }
if (Test-Path $PidFile) { throw "Pilot PID file already exists. Inspect it before starting another instance." }

# Verify clone integrity.
$integrity = & $PythonExe -c "import sqlite3; c=sqlite3.connect(r'$CloneDbPath'); print(c.execute('PRAGMA integrity_check').fetchone()[0]); c.close()"
if ($LASTEXITCODE -ne 0 -or $integrity.Trim() -ne "ok") {
    throw "Acceptance clone integrity check failed. Result: $integrity"
}

# Refuse to start if either required port is occupied.
foreach ($port in @(8000, 3000)) {
    $listeners = @(Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue)
    if ($listeners.Count -gt 0) {
        $owners = ($listeners | Select-Object -ExpandProperty OwningProcess -Unique) -join ", "
        throw "Port $port is occupied by PID(s): $owners. Stop the correct existing application first."
    }
}

# Set isolated Pilot environment. These values are inherited by both child processes.
$env:DATABASE_URL = "sqlite:///D:/Opportunity/scratch/acceptance_test_clone.db"
$env:ALLOW_UNSAFE_HOST_EXECUTION = "False"
$env:ENVIRONMENT = "development"

$backendProcess = $null
$frontendProcess = $null

try {
    Write-Host "[DATABASE] Using acceptance clone only." -ForegroundColor Green
    Write-Host "[SAFETY] Unsafe host execution is disabled." -ForegroundColor Green

    $backendProcess = Start-Process -FilePath $PythonExe `
        -ArgumentList @("-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000") `
        -WorkingDirectory $BackendDir -PassThru

    Start-Sleep -Seconds 2
    if (-not (Get-Process -Id $backendProcess.Id -ErrorAction SilentlyContinue)) {
        throw "Backend process exited during startup."
    }

    $frontendProcess = Start-Process -FilePath $NodeExe `
        -ArgumentList @($NextEntry, "start", "-H", "127.0.0.1", "-p", "3000") `
        -WorkingDirectory $FrontendDir -PassThru

    Start-Sleep -Seconds 2
    if (-not (Get-Process -Id $frontendProcess.Id -ErrorAction SilentlyContinue)) {
        throw "Frontend process exited during startup."
    }

    $record = @{
        backend_pid = $backendProcess.Id
        frontend_pid = $frontendProcess.Id
        backend_exe = (Get-CimInstance Win32_Process -Filter "ProcessId = $($backendProcess.Id)").ExecutablePath
        frontend_exe = $NodeExe
        frontend_entry = $NextEntry
        database = $CloneDbPath
        started_at = (Get-Date).ToString("o")
    }

    $record | ConvertTo-Json | Set-Content -Path $PidFile -Encoding UTF8

    Write-Host "[STARTED] Backend PID: $($backendProcess.Id)" -ForegroundColor Green
    Write-Host "[STARTED] Frontend PID: $($frontendProcess.Id)" -ForegroundColor Green
    Write-Host "Student:    http://127.0.0.1:3000/login" -ForegroundColor Cyan
    Write-Host "Head Admin: http://127.0.0.1:3000/admin/pilot" -ForegroundColor Cyan
    Write-Host "Stop using: .\stop_pilot_mode.ps1" -ForegroundColor Yellow
}
catch {
    Write-Host "[ERROR] $($_.Exception.Message)" -ForegroundColor Red

    if ($frontendProcess -and (Get-Process -Id $frontendProcess.Id -ErrorAction SilentlyContinue)) {
        Stop-Process -Id $frontendProcess.Id -ErrorAction SilentlyContinue
    }
    if ($backendProcess -and (Get-Process -Id $backendProcess.Id -ErrorAction SilentlyContinue)) {
        Stop-Process -Id $backendProcess.Id -ErrorAction SilentlyContinue
    }

    throw
}

