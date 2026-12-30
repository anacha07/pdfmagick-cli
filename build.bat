@echo off
setlocal

rem Usage: build.bat [--build-dir "C:\path\to\folder"]
rem Without --build-dir, PDFMAGICK_BUILD_DIR is used if set. Otherwise the exe stays in dist\.

cd /d "%~dp0"
set "BUILD_DIR=%PDFMAGICK_BUILD_DIR%"

:parse_args
if "%~1"=="" goto build
if /i not "%~1"=="--build-dir" goto usage
if "%~2"=="" goto usage
set "BUILD_DIR=%~f2"
shift
shift
goto parse_args

:usage
echo Usage: build.bat [--build-dir "C:\path\to\folder"]
exit /b 1

:build
set PYI_LOG_LEVEL=ERROR
set PYTHONWARNINGS=ignore
python -m PyInstaller --onefile --name pdfmagick-cli --clean --log-level=INFO main.py
if errorlevel 1 (
    echo Build failed.
    exit /b 1
)

if not defined BUILD_DIR (
    echo.
    echo Build complete: dist\pdfmagick-cli.exe
    exit /b 0
)

if not exist "%BUILD_DIR%" mkdir "%BUILD_DIR%"

copy /Y "dist\pdfmagick-cli.exe" "%BUILD_DIR%\pdfmagick-cli.exe" >nul
if errorlevel 1 (
    echo Failed to copy exe to "%BUILD_DIR%".
    exit /b 1
)

set "ENV_SOURCE="
if exist ".env" set "ENV_SOURCE=.env"
if exist "pdfmagick.env" set "ENV_SOURCE=pdfmagick.env"
if exist "%BUILD_DIR%\pdfmagick.env" set "ENV_SOURCE="
if defined ENV_SOURCE (
    copy "%ENV_SOURCE%" "%BUILD_DIR%\pdfmagick.env" >nul
    echo Copied %ENV_SOURCE% next to the exe so the API key doesn't need to be re-entered.
)

echo.
echo Build copied to "%BUILD_DIR%\pdfmagick-cli.exe"
echo Add that folder to PATH to run "pdfmagick-cli" from any terminal.

endlocal
