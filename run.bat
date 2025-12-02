@echo off
REM Simple run script for the Micro-Consultant app (Windows)

REM Load environment variables from .env if it exists
if exist .env (
    for /f "tokens=*" %%a in (.env) do set %%a
)

REM Start the FastAPI server (--host 0.0.0.0 allows external access)
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload






