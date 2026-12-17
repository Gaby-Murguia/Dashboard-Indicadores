@echo off
title Servidor Web - Dashboard Operativo de Produccion
cd /d "%~dp0"

"venv\Scripts\python.exe" -m streamlit run app.py --server.address=0.0.0.0 --server.port=8501 --server.headless=true
