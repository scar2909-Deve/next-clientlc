@echo off
chcp 65001 >nul
cd /d "%~dp0"
py -3 --version >nul 2>&1 || (echo Instale o Python em python.org e abra este arquivo de novo. & pause & exit /b 1)
echo Preparando o Nextage Launcher...
py -3 -m pip install -r requirements.txt pyinstaller || goto erro
py -3 -m PyInstaller -y --onefile --windowed --name NextageLauncher --collect-all minecraft_launcher_lib nextage_launcher.py || goto erro
copy /y dist\NextageLauncher.exe . >nul || goto erro
start "" NextageLauncher.exe
exit /b 0
:erro
echo Algo deu errado. Envie uma foto desta tela.
pause
