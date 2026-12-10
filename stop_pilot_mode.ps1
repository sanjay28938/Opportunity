$ErrorActionPreference = "Stop"

$ProjectRoot = "D:\Opportunity"
$PidFile = Join-Path $ProjectRoot "scratch\pilot_pids.json"
$ExpectedDb = Join-Path $ProjectRoot "scratch\acceptance_test_clone.db"

Write-Host "=== STOP OPPORTUNITYAI LOCAL PILOT ===" -ForegroundColor Cyan

if (-not (Test-Path $PidFile)) {
    Write-Host "No Pilot PID file found. No process will be stopped." -ForegroundColor Yellow
    return
}

$record = Get-Content $PidFile -Raw | ConvertFrom-Json

if ($record.database -ne $ExpectedDb) {
    throw "PID file database does not match the expected acceptance clone. Refusing to stop anything."
}

$AllowedBackendExes = @(
    (Join-Path $ProjectRoot "backend\venv\Scripts\python.exe"),
    (Join-Path $ProjectRoot "backend\.venv\Scripts\python.exe")
)
if ([string]$record.backend_exe -notin $AllowedBackendExes) {
    throw "PID file backend_exe does not match a known Opportunity backend interpreter. Refusing to stop anything."
}

$processes = @(Get-CimInstance Win32_Process)

$targets = @(
    @{
        Name = "Backend"
        Id = [int]$record.backend_pid
        ExpectedExe = [string]$record.backend_exe
        ExpectedCommand = [string]$record.backend_exe
    },
    @{
        Name = "Frontend"
        Id = [int]$record.frontend_pid
        ExpectedExe = [string]$record.frontend_exe
        ExpectedCommand = [string]$record.frontend_entry
    }
)

$allSafe = $true

foreach ($target in $targets) {
    $proc = $processes | Where-Object { $_.ProcessId -eq $target.Id } | Select-Object -First 1

    if (-not $proc) {
        Write-Host "[ALREADY STOPPED] $($target.Name) PID $($target.Id)" -ForegroundColor Gray
        continue
    }

    $exeMatches = ([string]$proc.ExecutablePath -ieq $target.ExpectedExe)
    $commandMatches = ([string]$proc.CommandLine -like "*$($target.ExpectedCommand)*")

    if (-not ($exeMatches -and $commandMatches)) {
        Write-Host "[SAFETY BLOCK] PID $($target.Id) does not match the recorded $($target.Name) identity. It will NOT be stopped." -ForegroundColor Red
        $allSafe = $false
        continue
    }

    Stop-Process -Id $target.Id -ErrorAction Stop
    Write-Host "[STOPPED] $($target.Name) PID $($target.Id)" -ForegroundColor Green
}

if ($allSafe) {
    Remove-Item $PidFile -Force
    Write-Host "Pilot shutdown check complete. PID file removed." -ForegroundColor Green
}
else {
    Write-Host "PID file retained because a process identity did not match. Review it manually." -ForegroundColor Yellow
}

