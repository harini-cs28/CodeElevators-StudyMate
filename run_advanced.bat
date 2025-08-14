@echo off
echo ========================================
echo StudyMate Advanced - Academic Study Platform
echo ========================================
echo.

echo 🧠 Starting StudyMate Advanced with all features:
echo ✅ Conversational Q&A from Academic PDFs
echo ✅ Accurate Text Extraction and Preprocessing  
echo ✅ Semantic Search Using FAISS and Embeddings
echo ✅ LLM-Based Answer Generation
echo ✅ User-Friendly Local Interface
echo.

echo 🚀 Opening browser to http://localhost:8501
start http://localhost:8501

echo.
echo 📚 Starting Streamlit server...
streamlit run studymate_advanced.py --server.port 8501

pause
