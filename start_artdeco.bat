@echo off
cls
echo.
echo ========================================
echo    StudyMate - Art Deco Elegance
echo ========================================
echo.
echo ✨ Starting Elegant StudyMate:
echo.
echo ✅ PDF Upload ^& Text Extraction
echo ✅ Text Chunking ^& Embeddings  
echo ✅ Semantic Search
echo ✅ Answer Generation
echo ✅ Interactive Chat Interface
echo ✅ Session History ^& Export
echo.
echo 🎨 ART DECO ELEGANCE COLOR SCHEME:
echo    • Wild Sand Background (#F4F4F0)
echo    • Everglade Headers (#2C4A3B)
echo    • Starship Accents (#8B9DC3)
echo    • Perano Highlights (#DFB52C)
echo    • Sophisticated ^& Timeless Design
echo.
echo 🌟 ELEGANT FEATURES:
echo    • Art Deco inspired borders ^& gradients
echo    • Sophisticated color transitions
echo    • Vintage-modern hybrid styling
echo    • Interactive chat with elegant animations
echo    • Professional academic appearance
echo    • Consistent elegant typography
echo    • Refined visual hierarchy
echo.
echo 🎭 DESIGN PHILOSOPHY:
echo    • Timeless elegance meets modern functionality
echo    • Sophisticated color palette for academic work
echo    • Vintage charm with contemporary usability
echo    • Professional appearance for all environments
echo.
echo 🔤 ENHANCED VISIBILITY:
echo    • Vibrant dark text (#1A1A1A) for maximum readability
echo    • Bold headers with improved contrast
echo    • Clear typography throughout interface
echo    • Professional font weights for better visibility
echo.
echo 🌐 Opening Interactive Demo: file:///c:/Users/harin/OneDrive/Documents/Python/StudyMate/demo.html
echo 🌐 Opening Streamlit App: http://localhost:8513
echo.
timeout /t 2 /nobreak >nul
start file:///c:/Users/harin/OneDrive/Documents/Python/StudyMate/demo.html
timeout /t 1 /nobreak >nul
start http://localhost:8513
echo.
echo ✨ Starting StudyMate Art Deco server with enhanced visibility...
echo.
python -c "import streamlit.web.cli as stcli; import sys; sys.argv = ['streamlit', 'run', 'studymate_working.py', '--server.port', '8513']; stcli.main()"
echo.
echo StudyMate has stopped. Press any key to exit.
pause >nul
