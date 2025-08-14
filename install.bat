@echo off
echo StudyMate - AI Academic Assistant
echo ================================
echo.

echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH.
    echo Please install Python 3.8 or higher from https://python.org
    pause
    exit /b 1
)

echo Python found!
echo.

echo Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo Error: Failed to install dependencies.
    pause
    exit /b 1
)

echo.
echo Setting up configuration...
if not exist .env (
    if exist .env.template (
        copy .env.template .env
        echo .env file created from template.
        echo Please edit .env file and add your IBM Watsonx credentials.
    ) else (
        echo Warning: .env.template not found.
    )
) else (
    echo .env file already exists.
)

echo.
echo ================================
echo StudyMate installation complete!
echo ================================
echo.
echo Next steps:
echo 1. Edit .env file and add your IBM Watsonx credentials
echo 2. Run: python run_studymate.py
echo    or: streamlit run app.py
echo.
pause
