@echo off
cls
echo.
echo ========================================
echo    StudyMate - Final Complete Version
echo ========================================
echo.
echo 🧠 Starting StudyMate with ALL FEATURES:
echo.
echo ✅ PDF Upload ^& Text Extraction (PyMuPDF)
echo ✅ Text Chunking ^& Embeddings (SentenceTransformers)  
echo ✅ Semantic Search (FAISS)
echo ✅ Answer Generation
echo ✅ Interactive UI (Streamlit)
echo ✅ Session History ^& Export
echo.
echo 🌐 Opening browser at http://localhost:8504
echo.
timeout /t 3 /nobreak >nul
start http://localhost:8504
echo.
echo 🚀 Starting StudyMate server...
echo.
streamlit run studymate_final.py --server.port 8504
echo.
echo StudyMate has stopped. Press any key to exit.
pause >nul
