@echo off
echo Starting Investment Dashboard...
echo.

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Run Flask application
echo Dashboard is starting at http://127.0.0.1:5000
echo Press Ctrl+C to stop the server
echo.
python app.py

pause
