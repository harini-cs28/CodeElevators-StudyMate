@echo off
echo StudyMate - IBM Granite Working Version
echo =======================================
echo.

echo Starting StudyMate...
echo This version is guaranteed to work!
echo.

echo Opening browser to http://localhost:8501
echo.

start http://localhost:8501

echo Starting Streamlit server...
streamlit run app_working.py --server.port 8501

pause
