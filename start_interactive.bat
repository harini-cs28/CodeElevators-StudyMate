@echo off
cls
echo.
echo ========================================
echo    StudyMate - Interactive Version
echo ========================================
echo.
echo 🚀 Starting Enhanced Interactive StudyMate:
echo.
echo ✅ PDF Upload ^& Text Extraction
echo ✅ Text Chunking ^& Embeddings  
echo ✅ Semantic Search
echo ✅ Answer Generation
echo ✅ Interactive Chat Interface
echo ✅ Session History ^& Export
echo.
echo 🎯 NEW INTERACTIVE FEATURES:
echo    • Live Chat Interface with typing indicators
echo    • Quick question buttons
echo    • Interactive feature demos
echo    • Enhanced Q^&A history with filters
echo    • Follow-up question suggestions
echo    • Source exploration tools
echo    • Consistent sizing ^& modern UI
echo.
echo 🎨 Modern Academic Theme:
echo    • Vibrant Blue (#2563EB)
echo    • Fresh Green (#22C55E)
echo    • Soft Grey Background (#F9FAFB)
echo    • Pure White Cards (#FFFFFF)
echo.
echo 🌐 Opening Interactive Demo: file:///c:/Users/harin/OneDrive/Documents/Python/StudyMate/demo.html
echo 🌐 Opening Streamlit App: http://localhost:8510
echo.
timeout /t 2 /nobreak >nul
start file:///c:/Users/harin/OneDrive/Documents/Python/StudyMate/demo.html
timeout /t 1 /nobreak >nul
start http://localhost:8510
echo.
echo 🚀 Starting StudyMate Interactive server...
echo.
python -c "import streamlit.web.cli as stcli; import sys; sys.argv = ['streamlit', 'run', 'studymate_working.py', '--server.port', '8510']; stcli.main()"
echo.
echo StudyMate has stopped. Press any key to exit.
pause >nul
