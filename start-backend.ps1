# Run FastAPI with the project venv (has groq, whisper, etc.)
Set-Location $PSScriptRoot

if (-not (Test-Path ".venv\Scripts\uvicorn.exe")) {
    Write-Error "Missing .venv. Run: python -m venv .venv; .venv\Scripts\pip install -r requirements.txt"
    exit 1
}

Write-Host "Starting backend on http://0.0.0.0:8000 (Ctrl+C to stop)"
& ".venv\Scripts\uvicorn.exe" app.main:app --host 0.0.0.0 --port 8000
