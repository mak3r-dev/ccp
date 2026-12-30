:: Turn off command printing
@echo off

:: Entry
echo ----------------------------------------
echo Starting project setup...
echo ----------------------------------------

:: 1. Check if Python is installed
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo ERROR: Python could not be found. Please install Python to run this project.
    pause
    exit /b 1
)

:: 2. Define the virtual environment folder name
set BATCH_DIR=%~dp0
set VENV_DIR=%BATCH_DIR%..\.venv

:: 3. Create the virtual environment if it doesn't already exist
IF NOT EXIST "%VENV_DIR%\" (
    echo Creating a dedicated virtual environment...
    python -m venv %VENV_DIR%
) ELSE (
    echo Virtual environment already exists. Skipping creation.
)

:: 4. Activate the virtual environment
echo Activating virtual environment...
call %VENV_DIR%\Scripts\activate.bat

:: 5. Install or update dependencies from requirements.txt
IF EXIST "%BATCH_DIR%\requirements.txt" (
    echo Installing required dependencies...
    python -m pip install --upgrade pip --quiet
    pip install -r "%BATCH_DIR%\requirements.txt"
) ELSE (
    echo Warning: requirements.txt not found. Make sure it is in the same directory.
)

:: 6. Run the gui application
start "backend" cmd /k python %BATCH_DIR%../bmain.py
start "frontend" cmd /k python %BATCH_DIR%../fmain.py 

deactivate 
echo Front End Application stopped. Virtual environment deactivated. 
pause
