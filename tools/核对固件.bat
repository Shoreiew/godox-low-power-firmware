@echo off
chcp 65001 >nul
python "%~dp0verify_firmware.py" %*
if errorlevel 9009 py -3 "%~dp0verify_firmware.py" %*
echo.
pause
