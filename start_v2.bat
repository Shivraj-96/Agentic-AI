@echo off
title Agentic AI Data Analyst v2 - LangChain + RAG
color 0A
echo.
echo  ============================================
echo   AGENTIC DATA ANALYST v2 - LangChain + RAG
echo  ============================================
echo.

where ollama >nul 2>&1
if %errorlevel% neq 0 ( echo [ERROR] Ollama not found. Install: https://ollama.com/download/windows & pause & exit /b 1 )
where python >nul 2>&1
if %errorlevel% neq 0 ( echo [ERROR] Python not found. Install: https://python.org/downloads & pause & exit /b 1 )
where node >nul 2>&1
if %errorlevel% neq 0 ( echo [ERROR] Node.js not found. Install: https://nodejs.org & pause & exit /b 1 )

echo [OK] All tools found
set OLLAMA_ORIGINS=*

echo [1/5] Checking llama3.2 model...
ollama list | findstr "llama3.2" >nul 2>&1
if %errorlevel% neq 0 ( ollama pull llama3.2 )
echo [OK] Model ready

echo [2/5] Starting Ollama...
start "Ollama" cmd /k "set OLLAMA_ORIGINS=* && ollama serve"
timeout /t 3 /nobreak >nul

echo [3/5] Setting up Python backend...
cd /d %~dp0backend
if not exist venv ( python -m venv venv )
call venv\Scripts\activate
pip install -r requirements.txt -q
echo [OK] Python deps ready

echo [4/5] Starting FastAPI backend...
start "FastAPI" cmd /k "cd /d %~dp0backend && call venv\Scripts\activate && uvicorn main:app --host 0.0.0.0 --port 8000"
timeout /t 5 /nobreak >nul

echo [5/5] Starting React frontend...
cd /d %~dp0frontend
if not exist node_modules ( call npm install )
start "React" cmd /k "cd /d %~dp0frontend && npm start"
timeout /t 8 /nobreak >nul
start "" "http://localhost:3000"

echo.
echo  Frontend : http://localhost:3000
echo  Backend  : http://localhost:8000
echo  Ollama   : http://localhost:11434
echo  Close all 3 windows to stop.
pause
