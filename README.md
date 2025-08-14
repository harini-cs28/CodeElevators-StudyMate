# StudyMate - AI Academic Assistant

StudyMate is an AI-powered academic assistant that enables students to interact with their study materials through conversational Q&A. Upload PDFs and ask natural-language questions to get contextual answers with source references.

## Features

- **PDF Upload & Processing**: Multi-file PDF upload with text extraction
- **Semantic Search**: Vector-based search using embeddings and FAISS
- **AI-Powered Answers**: IBM Watsonx (Mistral) for generating contextual responses
- **Study Modes**: Concept clarification, viva prep, and multi-PDF research
- **Session History**: Track and export Q&A sessions
- **Interactive UI**: Clean Streamlit interface

## Technology Stack

- **Python**: Core logic and backend processing
- **Streamlit**: Interactive web interface
- **PyMuPDF**: PDF text extraction
- **SentenceTransformers**: Text embeddings
- **FAISS**: Vector similarity search
- **IBM Watsonx**: Large language model (Mistral)

## Setup Instructions

### Quick Start (Windows)
1. **Run the installer**:
   ```cmd
   install.bat
   ```
2. **Edit .env file** with your IBM Watsonx credentials
3. **Start StudyMate**:
   ```cmd
   python run_studymate.py
   ```

### Manual Setup
1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment**:
   - Copy `.env.template` to `.env`
   - Add your IBM Watsonx API credentials:
     ```
     IBM_API_KEY=your_api_key_here
     IBM_PROJECT_ID=your_project_id_here
     IBM_URL=https://us-south.ml.cloud.ibm.com
     ```

3. **Run the Application**:
   ```bash
   # Using the startup script (recommended)
   python run_studymate.py

   # Or directly with Streamlit
   streamlit run app.py
   ```

### Getting IBM Watsonx Credentials
1. Sign up for IBM Cloud at [cloud.ibm.com](https://cloud.ibm.com)
2. Create a Watson Machine Learning service instance
3. Get your API key from IBM Cloud IAM
4. Create a project and get the project ID
5. Add these to your `.env` file

## Usage

1. Upload one or more PDF files
2. Select your study mode
3. Ask questions about your documents
4. Get AI-generated answers with source references
5. Export your Q&A session for later review

## Project Structure

```
StudyMate/
├── app.py                 # Main Streamlit application
├── config.py             # Configuration and security management
├── utils.py              # Utility functions
├── run_studymate.py      # Startup script with dependency checking
├── install.bat           # Windows installation script
├── modules/
│   ├── __init__.py       # Package initialization
│   ├── pdf_processor.py  # PDF upload and text extraction
│   ├── embeddings.py     # Embedding generation and FAISS indexing
│   ├── qa_engine.py      # Question answering with IBM Watsonx
│   ├── study_modes.py    # Different study mode implementations
│   └── session_manager.py # Session history and export
├── requirements.txt      # Python dependencies
├── .env.template        # Environment variables template
└── README.md           # This file
```

## Features in Detail

### 🎯 Study Modes
- **Concept Clarification**: Simple, educational explanations with examples
- **Viva Preparation**: Comprehensive answers for oral examinations
- **Multi-PDF Research**: Cross-document analysis and synthesis

### 📁 Document Processing
- Drag-and-drop PDF upload
- Automatic text extraction and cleaning
- Intelligent text chunking with overlap
- Support for multiple documents simultaneously

### 🔍 Smart Search
- Semantic similarity search using embeddings
- FAISS vector indexing for fast retrieval
- Context-aware chunk selection
- Relevance scoring and filtering

### 🤖 AI Integration
- IBM Watsonx integration with Mistral model
- Retrieval-Augmented Generation (RAG)
- Mode-specific prompt optimization
- Source attribution and references

### 📊 Session Management
- Real-time Q&A history tracking
- Export to multiple formats (TXT, CSV, JSON)
- Session statistics and analytics
- Automatic session timeout handling

### 🔒 Security Features
- Secure API key management
- File size and type validation
- Session isolation
- Privacy-conscious logging

## Troubleshooting

### Common Issues

1. **Missing Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **IBM Watsonx Authentication Error**:
   - Verify your API key and project ID in `.env`
   - Check that your IBM Cloud account has Watson Machine Learning access
   - Ensure the IBM_URL is correct for your region

3. **PDF Processing Errors**:
   - Ensure PDFs are not password-protected
   - Check file size limits (default: 50MB per file)
   - Verify PDF contains extractable text (not just images)

4. **Memory Issues**:
   - Reduce chunk size in `.env` (CHUNK_SIZE=300)
   - Process fewer files at once
   - Restart the application periodically

### Performance Tips

- **For better accuracy**: Use smaller chunk sizes (300-400 words)
- **For faster processing**: Use larger chunk sizes (600-800 words)
- **For research mode**: Upload related documents together
- **For viva prep**: Focus on comprehensive textbooks

## Configuration Options

Edit `.env` file to customize:

```env
# Model settings
EMBEDDING_MODEL=all-MiniLM-L6-v2
LLM_MODEL=mistralai/mixtral-8x7b-instruct-v01

# Processing settings
CHUNK_SIZE=500
CHUNK_OVERLAP=100
MAX_CHUNKS_RETRIEVED=5

# Security settings
MAX_FILE_SIZE_MB=50
MAX_FILES_PER_SESSION=10
SESSION_TIMEOUT_HOURS=24
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions:
- Check the troubleshooting section above
- Review the configuration options
- Ensure all dependencies are properly installed
- Verify IBM Watsonx credentials are correct

## Acknowledgments

- **IBM Watsonx** for providing the LLM capabilities
- **Streamlit** for the excellent web framework
- **Sentence Transformers** for embedding models
- **FAISS** for efficient vector search
- **PyMuPDF** for PDF processing
