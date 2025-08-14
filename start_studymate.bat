@echo off
cls
echo.
echo ========================================
echo    StudyMate - AI Academic Assistant
echo ========================================
echo.
echo 🧠 Starting your interactive study platform...
echo.
echo Features included:
echo ✅ Conversational Q&A from PDFs
echo ✅ Smart document analysis  
echo ✅ Semantic search capabilities
echo ✅ Study session management
echo ✅ Export and review tools
echo.
echo 🌐 Opening browser...
timeout /t 2 /nobreak >nul
start http://localhost:8502
echo.
echo 🚀 Starting StudyMate server...
echo.
streamlit run studymate_advanced.py --server.port 8502 --server.headless true
echo.
echo StudyMate has stopped. Press any key to exit.
pause >nul
