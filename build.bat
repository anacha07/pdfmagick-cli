@echo off
setlocal

cd /d "%~dp0"
set BUILD_DIR=C:\Users\anand\Documents\Code\projects\BUILDS

set PYI_LOG_LEVEL=ERROR
set PYTHONWARNINGS=ignore
python -m PyInstaller --onefile --name pdfmagick-cli --clean --log-level=INFO main.py
if errorlevel 1 (
    echo Build failed.
    exit /b 1
)

if not exist "%BUILD_DIR%" mkdir "%BUILD_DIR%"

copy /Y "dist\pdfmagick-cli.exe" "%BUILD_DIR%\pdfmagick-cli.exe" >nul
if errorlevel 1 (
    echo Failed to copy exe to %BUILD_DIR%.
    exit /b 1
)

if not exist "%BUILD_DIR%\pdfmagick.env" (
    if exist "pdfmagick.env" (
        copy "pdfmagick.env" "%BUILD_DIR%\pdfmagick.env" >nul
        echo Copied pdfmagick.env to %BUILD_DIR% so the API key doesn't need to be re-entered.
    ) else if exist ".env" (
        copy ".env" "%BUILD_DIR%\pdfmagick.env" >nul
        echo Copied .env to %BUILD_DIR%\pdfmagick.env so the API key doesn't need to be re-entered.
    )
)

echo.
echo Build copied to %BUILD_DIR%\pdfmagick-cli.exe
echo %BUILD_DIR% is already on PATH, so you can run "pdfmagick-cli" from any terminal.

endlocal
