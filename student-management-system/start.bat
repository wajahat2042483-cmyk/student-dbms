
@echo off

pause

REM Start the Flask app in the background and open the browser after a short delay
start /B python app.py

REM Wait for the server to start (5 seconds)
timeout /t 5 /nobreak >nul

REM Open the default browser
start http://localhost:5000

REM Keep the console window open to show server logs
pause
