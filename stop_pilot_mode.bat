@echo off
REM OpportunityAI — Stop Local Pilot Mode Servers (Batch)
powershell -ExecutionPolicy Bypass -File "%~dp0stop_pilot_mode.ps1"
