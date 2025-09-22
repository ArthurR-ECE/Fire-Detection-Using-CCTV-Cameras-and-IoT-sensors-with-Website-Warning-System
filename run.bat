start /B python3 -u FIREDetectionOutput.py
start /B node server.js
start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" "%~dp0index.html"
