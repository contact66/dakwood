@echo off
cd /d "%~dp0"

:: 1. Activate the virtual environment
call .venv\Scripts\activate

:: 2. Auto-install the missing tool (Fixes the error)
pip install st-clickable-images

:: 3. Run the App
python -m streamlit run app.py
pause