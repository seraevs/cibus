@echo off
REM Simple Test Launcher - Uses Python (works without PowerShell)

echo.
echo ================================================
echo Cibus DevOps Assignment - Quick Test
echo ================================================
echo.

REM Check if Python is available
where python >nul 2>nul
if %errorlevel% equ 0 (
    echo Using Python to run tests...
    echo.
    python test-solution.py %*
    goto :end
)

REM Try python3
where python3 >nul 2>nul
if %errorlevel% equ 0 (
    echo Using Python3 to run tests...
    echo.
    python3 test-solution.py %*
    goto :end
)

REM Try py launcher
where py >nul 2>nul
if %errorlevel% equ 0 (
    echo Using py launcher to run tests...
    echo.
    py test-solution.py %*
    goto :end
)

REM Python not found
echo ERROR: Python not found!
echo.
echo Please install Python 3.10+ from:
echo https://www.python.org/downloads/
echo.
echo Or run directly: python test-solution.py
echo.
pause
exit /b 1

:end
echo.
pause
