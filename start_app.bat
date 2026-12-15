@echo off
cd /d "%~dp0"
start "DermoLens AI - Model Server" cmd /k "call venv\Scripts\activate && uvicorn app.main:app --reload"
start "DermoLens AI - Web UI" cmd /k "call venv\Scripts\activate && streamlit run app/app.py"
