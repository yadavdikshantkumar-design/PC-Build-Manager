@echo off
title Build Dikshant PC Build Manager
echo Installing PyInstaller...
py -m pip install --upgrade pyinstaller
if errorlevel 1 (
  echo Could not install PyInstaller. Check Python and internet connection.
  pause
  exit /b 1
)
echo Building Windows EXE...
py -m PyInstaller --noconfirm --clean --onefile --windowed --name DikshantPCBuildManager pc_build_manager.py
if errorlevel 1 (
  echo Build failed.
  pause
  exit /b 1
)
echo.
echo SUCCESS! Your EXE is in the dist folder.
pause
