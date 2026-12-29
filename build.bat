@echo off
cd /d "%~dp0"
py -m pip install -r requirements.txt pyinstaller || goto fail
py -m PyInstaller --noconfirm --onefile --noconsole --name Timac --add-data "essets;essets" main.py || goto fail
echo BUILD OK - dist\Timac.exe
pause
exit /b
:fail
echo BUILD FAILED
pause
