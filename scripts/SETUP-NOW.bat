@echo off
REM Quick Setup Using Your Python Installation
REM This uses the exact Python path from your test output

echo.
echo ================================================
echo Python Virtual Environment Setup
echo ================================================
echo.

cd /d "%~dp0"

REM Use your specific Python installation path
set PYTHON_PATH=C:\Users\s35461\AppData\Local\Programs\Python\Python310\python.exe

REM Verify Python exists
if not exist "%PYTHON_PATH%" (
    echo ERROR: Python not found at: %PYTHON_PATH%
    echo.
    echo Please update this script with your Python path.
    echo You can find it by running this test successfully showed:
    echo C:/Users/s35461/AppData/Local/Programs/Python/Python310/python.exe
    pause
    exit /b 1
)

echo Using Python: %PYTHON_PATH%
"%PYTHON_PATH%" --version
echo.

REM Check if venv exists
if exist "venv\Scripts\python.exe" (
    echo Virtual environment already exists!
    echo.
    goto :install
)

REM Create venv
echo [1/3] Creating virtual environment...
"%PYTHON_PATH%" -m venv venv
if %errorlevel% neq 0 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)
echo ✓ Created
echo.

:install
REM Activate and install
echo [2/3] Activating virtual environment...
call venv\Scripts\activate.bat
echo.

echo [3/3] Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo.

echo ================================================
echo Setup Complete!
echo ================================================
echo.
echo Testing DNS migration script...
python dns_migration.py --help
echo.
pause
