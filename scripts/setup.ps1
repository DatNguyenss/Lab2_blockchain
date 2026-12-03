$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
py -3.11 -m venv .venv
if ($LASTEXITCODE -ne 0) { throw 'Không tạo được venv Python 3.11.' }
& '.\.venv\Scripts\python.exe' -m pip install -r requirements.txt -r requirements-dev.txt
if ($LASTEXITCODE -ne 0) { throw 'Cài dependency thất bại.' }
& '.\.venv\Scripts\python.exe' main.py --help
& '.\.venv\Scripts\python.exe' -m pytest -q
if ($LASTEXITCODE -ne 0) { throw 'Kiểm thử thất bại; xem lỗi phía trên.' }
