@echo off
cls
echo.
echo ========================================
echo    StudyMate - Mature Academic Theme
echo ========================================
echo.
echo 🎓 Starting Professional StudyMate:
echo.
echo ✅ PDF Upload ^& Text Extraction
echo ✅ Text Chunking ^& Embeddings  
echo ✅ Semantic Search
echo ✅ Answer Generation
echo ✅ Interactive Chat Interface
echo ✅ Session History ^& Export
echo.
echo 🎨 MATURE ACADEMIC COLOR SCHEME:
echo    • Navy Blue Headers (#1E293B)
echo    • Deep Green Accents (#059669)
echo    • Charcoal Text (#334155)
echo    • Cool Grey Background (#F8FAFC)
echo    • Professional ^& Sophisticated Design
echo.
echo 🌟 ENHANCED FEATURES:
echo    • Interactive chat with typing indicators
echo    • Quick question buttons for common queries
echo    • Advanced search ^& filtering options
echo    • Follow-up question suggestions
echo    • Source exploration tools
echo    • Real-time session analytics
echo    • Consistent professional styling
echo.
echo 🌐 Opening Interactive Demo: file:///c:/Users/harin/OneDrive/Documents/Python/StudyMate/demo.html
echo 🌐 Opening Streamlit App: http://localhost:8511
echo.
timeout /t 2 /nobreak >nul
start file:///c:/Users/harin/OneDrive/Documents/Python/StudyMate/demo.html
timeout /t 1 /nobreak >nul
start http://localhost:8511
echo.
echo 🚀 Starting StudyMate Professional server...
echo.
python -c "import streamlit.web.cli as stcli; import sys; sys.argv = ['streamlit', 'run', 'studymate_working.py', '--server.port', '8511']; stcli.main()"
echo.
echo StudyMate has stopped. Press any key to exit.
pause >nul
