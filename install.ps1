#!/usr/bin/env pwsh
$ErrorActionPreference = "Stop"
$ScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition
$PythonCmd = Get-Command python -ErrorAction SilentlyContinue
if (-not $PythonCmd) {
    $PythonCmd = Get-Command python3 -ErrorAction SilentlyContinue
}
if (-not $PythonCmd) {
    Write-Error "Python 3.9+ is required to run install.ps1"
    exit 2
}
& $PythonCmd.Source "$ScriptRoot\scripts\install_skills.py" @args
exit $LASTEXITCODE
