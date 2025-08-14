@echo off
cls
echo.
echo ========================================
echo    StudyMate - Modern Academic Theme
echo ========================================
echo.
echo 🧠 Starting StudyMate with ALL FEATURES:
echo.
echo ✅ PDF Upload ^& Text Extraction
echo ✅ Text Chunking ^& Embeddings
echo ✅ Semantic Search
echo ✅ Answer Generation
echo ✅ Interactive UI (Modern Academic Theme)
echo ✅ Session History ^& Export
echo.
echo 🎨 New Modern Academic Color Scheme:
echo    • Primary: Vibrant Blue (#2563EB)
echo    • Success: Fresh Green (#22C55E)
echo    • Background: Soft Grey (#F9FAFB)
echo    • Cards: Pure White (#FFFFFF)
echo.
echo 🌐 Opening browser at http://localhost:8509
echo.
timeout /t 2 /nobreak >nul
start http://localhost:8509
echo.
echo 🚀 Starting StudyMate server...
echo.
python -m streamlit run studymate_working.py --server.port 8509
echo.
echo StudyMate has stopped. Press any key to exit.
pause >nul
