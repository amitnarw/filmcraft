@echo off
cd /d "%~dp0"
echo Film 002 review dashboard: http://127.0.0.1:5180/
start "" http://127.0.0.1:5180/
node server.cjs
