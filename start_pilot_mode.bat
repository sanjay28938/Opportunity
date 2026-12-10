@echo off
REM OpportunityAI — Safe Local Pilot Mode Launcher (Batch)
echo =======================================================================
echo          OPPORTUNITYAI -- 14-DAY STUDENT PILOT MODE (LOCAL REHEARSAL)
echo =======================================================================
set DATABASE_URL=sqlite:///D:/Opportunity/scratch/acceptance_test_clone.db
set ALLOW_UNSAFE_HOST_EXECUTION=False
set ENVIRONMENT=development

echo [DATABASE]  D:\Opportunity\scratch\acceptance_test_clone.db [ACTIVE]
echo [SAFETY]    Live DB is UNTOUCHED
echo [SANDBOX]   Host Execution OFF (Safe Fail-Closed)
echo.
powershell -ExecutionPolicy Bypass -File "%~dp0start_pilot_mode.ps1"
