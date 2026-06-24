$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot
$python = Join-Path $PSScriptRoot ".uv-cache-run\archive-v0\3iT8NtSo1T3xTWTXwCWog\Scripts\python.exe"
& $python -m uvicorn api:app --host 127.0.0.1 --port 8000
