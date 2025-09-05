@echo off
echo Installing Remote Window Controller with mise and uv...
echo.

REM Check if mise is installed
mise --version >nul 2>&1
if errorlevel 1 (
    echo mise is not installed. Installing mise...
    powershell -c "irm https://mise.jdx.dev/install.ps1 | iex"
    if errorlevel 1 (
        echo Error: Failed to install mise
        echo Please install mise manually from https://mise.jdx.dev/getting-started/installation/
        pause
        exit /b 1
    )
    echo mise installed successfully!
    echo Please restart your terminal and run this script again.
    pause
    exit /b 0
)

echo mise found. Installing Python and tools...
mise install

REM Check if uv is installed
uv --version >nul 2>&1
if errorlevel 1 (
    echo uv is not installed. Installing uv...
    mise use uv@latest
    if errorlevel 1 (
        echo Error: Failed to install uv
        echo Please install uv manually from https://docs.astral.sh/uv/getting-started/installation/
        pause
        exit /b 1
    )
)

echo Installing dependencies...
uv sync

if errorlevel 1 (
    echo.
    echo Error: Failed to install dependencies
    echo Please check your internet connection and try again
    pause
    exit /b 1
)

echo.
echo Installation completed successfully!
echo.
echo To test the installation, run: uv run python test_installation.py
echo To run the application, run: uv run python -m remote_window_controller
echo.
pause
