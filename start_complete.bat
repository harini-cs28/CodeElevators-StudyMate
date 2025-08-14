@echo off
cls
echo.
echo ========================================
echo    StudyMate - Complete AI Assistant
echo ========================================
echo.
echo 🧠 Starting your complete study platform...
echo.
echo ✅ ALL FEATURES INCLUDED:
echo.
echo 📄 PDF Upload ^& Text Extraction
echo    • Multiple PDF support
echo    • Fast text extraction using PyMuPDF
echo    • Page-by-page processing
echo.
echo ✂️ Text Chunking ^& Embeddings  
echo    • Smart text chunking with overlap
echo    • SentenceTransformers embeddings
echo    • Context preservation
echo.
echo 🔍 Semantic Search
echo    • FAISS vector search
echo    • Relevance scoring
echo    • Multi-document queries
echo.
echo 🤖 Answer Generation
echo    • Context-based responses
echo    • Source transparency
echo    • Grounded answers
echo.
echo 💬 Interactive UI
echo    • Modern web interface
echo    • Real-time Q^&A
echo    • Visual feedback
echo.
echo 📊 Session History ^& Export
echo    • Complete Q^&A tracking
echo    • Export to text files
echo    • Study progress monitoring
echo.
echo 🌐 Opening browser...
timeout /t 3 /nobreak >nul
start http://localhost:8503
echo.
echo 🚀 Starting StudyMate Complete...
echo.
streamlit run studymate_complete.py --server.port 8503 --server.headless true
echo.
echo StudyMate has stopped. Press any key to exit.
pause >nul
