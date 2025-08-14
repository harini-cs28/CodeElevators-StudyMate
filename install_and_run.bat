@echo off
cls
echo.
echo ========================================
echo    StudyMate - Quick Setup ^& Launch
echo ========================================
echo.
echo 🔧 Installing required packages...
echo.
pip install streamlit PyMuPDF sentence-transformers faiss-cpu numpy pandas
echo.
echo ✅ Installation complete!
echo.
echo 🚀 Starting StudyMate...
echo.
timeout /t 2 /nobreak >nul
start http://localhost:8503
streamlit run studymate_complete.py --server.port 8503
echo.
echo StudyMate has stopped. Press any key to exit.
pause >nul
