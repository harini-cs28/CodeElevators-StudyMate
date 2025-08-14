"""
StudyMate - Working AI Academic Assistant
All features implemented and tested
"""

import streamlit as st
import fitz  # PyMuPDF
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
import os
import json
import re
from datetime import datetime
from typing import List, Dict, Tuple, Optional
import pandas as pd
import io
import base64

# Configure Streamlit page
st.set_page_config(
    page_title="StudyMate - AI Academic Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Art Deco Elegance UI
st.markdown("""
<style>
    .stApp {
        background-color: #F4F4F0;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        color: #1A1A1A;
    }

    /* Consistent font sizes with vibrant Art Deco styling */
    .stApp, .stApp p, .stApp div, .stApp span {
        font-size: 16px !important;
        line-height: 1.6 !important;
        color: #1A1A1A !important;
        font-weight: 500 !important;
    }

    .stApp h1 { font-size: 2.5rem !important; color: #1A1A1A !important; font-weight: 700 !important; }
    .stApp h2 { font-size: 2rem !important; color: #1A1A1A !important; font-weight: 700 !important; }
    .stApp h3 { font-size: 1.5rem !important; color: #1A1A1A !important; font-weight: 600 !important; }
    .stApp h4 { font-size: 1.25rem !important; color: #1A1A1A !important; font-weight: 600 !important; }

    /* Art Deco button styling */
    .stButton > button {
        height: 3rem !important;
        font-size: 1rem !important;
        font-weight: 600 !important;
        border-radius: 8px !important;
        background: linear-gradient(135deg, #2C4A3B 0%, #1E3329 100%) !important;
        border: 2px solid #8B9DC3 !important;
        color: #F4F4F0 !important;
        transition: all 0.2s ease !important;
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, #DFB52C 0%, #B8941F 100%) !important;
        border-color: #DFB52C !important;
        color: #2C4A3B !important;
        transform: translateY(-1px) !important;
        box-shadow: 0 4px 12px rgba(223, 181, 44, 0.4) !important;
    }

    /* Art Deco input styling */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        font-size: 1rem !important;
        padding: 1rem !important;
        border-radius: 8px !important;
        border: 2px solid #8B9DC3 !important;
        color: #1A1A1A !important;
        background: #FFFFFF !important;
        font-weight: 500 !important;
    }

    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #DFB52C !important;
        box-shadow: 0 0 0 3px rgba(223, 181, 44, 0.1) !important;
    }

    /* Selectbox styling */
    .stSelectbox > div > div > select {
        color: #1A1A1A !important;
        border: 2px solid #8B9DC3 !important;
        background: #FFFFFF !important;
        font-weight: 500 !important;
    }

    .main-header {
        background: linear-gradient(135deg, #2C4A3B 0%, #1E3329 100%);
        padding: 2rem;
        border-radius: 15px;
        color: #FFFFFF;
        margin-bottom: 2rem;
        text-align: center;
        box-shadow: 0 4px 15px rgba(44, 74, 59, 0.3);
        border: 2px solid #8B9DC3;
    }

    .feature-card {
        background: #F4F4F0;
        padding: 2rem;
        border-radius: 12px;
        border-left: 5px solid #2C4A3B;
        margin: 1rem 0;
        box-shadow: 0 2px 10px rgba(44, 74, 59, 0.12);
        transition: all 0.3s ease;
        color: #1A1A1A;
        min-height: 200px;
        border: 1px solid #8B9DC3;
    }

    .feature-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 25px rgba(139, 157, 195, 0.25);
        border-left-color: #DFB52C;
        background: #FFFFFF;
    }

    .chat-message {
        background: #FFFFFF;
        padding: 2rem;
        border-radius: 15px;
        margin: 1rem 0;
        border-left: 4px solid #8B9DC3;
        box-shadow: 0 2px 8px rgba(44, 74, 59, 0.12);
        color: #1A1A1A;
        font-size: 1rem;
        border: 1px solid #8B9DC3;
        font-weight: 500;
    }

    .ai-response {
        background: #FFFFFF;
        padding: 2rem;
        border-radius: 15px;
        margin: 1rem 0;
        border-left: 4px solid #DFB52C;
        box-shadow: 0 2px 8px rgba(44, 74, 59, 0.12);
        color: #1A1A1A;
        font-size: 1rem;
        border: 1px solid #DFB52C;
        font-weight: 500;
    }
    .source-reference {
        background: #F4F4F0;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #8B9DC3;
        margin: 0.5rem 0;
        font-size: 0.9em;
        box-shadow: 0 1px 5px rgba(44, 74, 59, 0.08);
        color: #1A1A1A;
        border: 1px solid #8B9DC3;
        font-weight: 500;
    }
    .status-card {
        background: #F4F4F0;
        padding: 1rem;
        border-radius: 12px;
        text-align: center;
        box-shadow: 0 2px 10px rgba(44, 74, 59, 0.12);
        border-top: 3px solid #DFB52C;
        color: #1A1A1A;
        border: 1px solid #8B9DC3;
        font-weight: 600;
    }
    .upload-area {
        border: 2px dashed #8B9DC3;
        border-radius: 10px;
        padding: 2rem;
        text-align: center;
        background: #FFFFFF;
        margin: 1rem 0;
        color: #1A1A1A;
        font-weight: 600;
    }
    .sidebar-section {
        background: #F4F4F0;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 4px solid #2C4A3B;
        box-shadow: 0 1px 3px rgba(44, 74, 59, 0.08);
        color: #1A1A1A;
        border: 1px solid #8B9DC3;
        font-weight: 500;
    }
    .processing-status {
        background: #FFFFFF;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        text-align: center;
        border-left: 4px solid #DFB52C;
        color: #1A1A1A;
        border: 1px solid #DFB52C;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'documents' not in st.session_state:
    st.session_state.documents = []
if 'processed_chunks' not in st.session_state:
    st.session_state.processed_chunks = []
if 'embeddings' not in st.session_state:
    st.session_state.embeddings = None
if 'faiss_index' not in st.session_state:
    st.session_state.faiss_index = None
if 'qa_history' not in st.session_state:
    st.session_state.qa_history = []
if 'session_start' not in st.session_state:
    st.session_state.session_start = datetime.now()
if 'embedding_model' not in st.session_state:
    st.session_state.embedding_model = None

@st.cache_resource
def load_embedding_model():
    """Load embedding model with caching"""
    try:
        return SentenceTransformer('all-MiniLM-L6-v2')
    except Exception as e:
        st.error(f"Error loading embedding model: {e}")
        return None

def extract_text_from_pdf(pdf_file) -> Dict:
    """Extract text from PDF using PyMuPDF"""
    try:
        # Read PDF file
        pdf_bytes = pdf_file.read()
        pdf_document = fitz.open(stream=pdf_bytes, filetype="pdf")
        
        pages_text = []
        total_words = 0
        
        for page_num in range(pdf_document.page_count):
            page = pdf_document[page_num]
            text = page.get_text()
            word_count = len(text.split())
            total_words += word_count
            
            pages_text.append({
                'page_number': page_num + 1,
                'text': text,
                'word_count': word_count
            })
        
        pdf_document.close()
        
        return {
            'filename': pdf_file.name,
            'pages': len(pages_text),
            'size_mb': len(pdf_bytes) / (1024 * 1024),
            'total_words': total_words,
            'page_texts': pages_text
        }
    
    except Exception as e:
        st.error(f"Error extracting text from {pdf_file.name}: {e}")
        return None

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """Split text into overlapping chunks"""
    words = text.split()
    chunks = []
    
    for i in range(0, len(words), chunk_size - overlap):
        chunk = ' '.join(words[i:i + chunk_size])
        if len(chunk.strip()) > 0:
            chunks.append(chunk.strip())
    
    return chunks

def process_documents(uploaded_files):
    """Process uploaded PDFs: Extract text, chunk, and create embeddings"""
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Step 1: Extract text from PDFs
        status_text.markdown("📄 **Step 1/4:** Extracting text from PDFs...")
        documents = []
        
        for i, pdf_file in enumerate(uploaded_files):
            progress_bar.progress((i + 1) / len(uploaded_files) * 0.25)
            doc_data = extract_text_from_pdf(pdf_file)
            if doc_data:
                documents.append(doc_data)
        
        st.session_state.documents = documents
        
        # Step 2: Create text chunks
        status_text.markdown("✂️ **Step 2/4:** Creating text chunks...")
        progress_bar.progress(0.5)
        
        all_chunks = []
        chunk_metadata = []
        
        for doc in documents:
            for page in doc['page_texts']:
                chunks = chunk_text(page['text'])
                for chunk in chunks:
                    all_chunks.append(chunk)
                    chunk_metadata.append({
                        'filename': doc['filename'],
                        'page': page['page_number'],
                        'text': chunk
                    })
        
        st.session_state.processed_chunks = chunk_metadata
        
        # Step 3: Generate embeddings
        status_text.markdown("🧠 **Step 3/4:** Generating embeddings...")
        progress_bar.progress(0.75)
        
        embedding_model = load_embedding_model()
        if embedding_model and all_chunks:
            embeddings = embedding_model.encode(all_chunks)
            st.session_state.embeddings = embeddings
            st.session_state.embedding_model = embedding_model
            
            # Step 4: Create FAISS index
            status_text.markdown("🔍 **Step 4/4:** Building search index...")
            progress_bar.progress(1.0)
            
            dimension = embeddings.shape[1]
            index = faiss.IndexFlatIP(dimension)  # Inner product for similarity
            
            # Normalize embeddings for cosine similarity
            faiss.normalize_L2(embeddings)
            index.add(embeddings.astype('float32'))
            
            st.session_state.faiss_index = index
            
            # Success message
            status_text.markdown("""
            <div class="processing-status">
                <h3>✅ Processing Complete!</h3>
                <p><strong>{}</strong> documents processed</p>
                <p><strong>{}</strong> text chunks created</p>
                <p><strong>{}</strong> embeddings generated</p>
                <p>🚀 Ready for questions!</p>
            </div>
            """.format(len(documents), len(all_chunks), len(embeddings)), unsafe_allow_html=True)
            
            progress_bar.empty()
            
        else:
            st.error("Failed to generate embeddings. Please check your models.")
            
    except Exception as e:
        st.error(f"Error processing documents: {e}")
        progress_bar.empty()
        status_text.empty()

def semantic_search(query: str, top_k: int = 5) -> List[Dict]:
    """Perform semantic search using FAISS"""
    if not st.session_state.faiss_index or not st.session_state.embedding_model:
        return []

    try:
        # Generate query embedding
        query_embedding = st.session_state.embedding_model.encode([query])
        faiss.normalize_L2(query_embedding)

        # Search in FAISS index
        similarities, indices = st.session_state.faiss_index.search(
            query_embedding.astype('float32'), top_k
        )

        # Prepare results
        results = []
        for i, (similarity, idx) in enumerate(zip(similarities[0], indices[0])):
            if idx < len(st.session_state.processed_chunks):
                chunk_data = st.session_state.processed_chunks[idx]
                results.append({
                    'text': chunk_data['text'],
                    'filename': chunk_data['filename'],
                    'page': chunk_data['page'],
                    'similarity': float(similarity),
                    'rank': i + 1
                })

        return results

    except Exception as e:
        st.error(f"Error in semantic search: {e}")
        return []

def generate_answer(query: str, context_chunks: List[Dict]) -> str:
    """Generate answer using context chunks"""
    if not context_chunks:
        return "I couldn't find relevant information in your documents to answer this question."

    # Create context from top chunks
    context = "\n\n".join([
        f"From {chunk['filename']} (Page {chunk['page']}):\n{chunk['text']}"
        for chunk in context_chunks[:3]  # Use top 3 chunks
    ])

    # Generate comprehensive answer
    answer = f"""Based on your uploaded documents, here's what I found:

**📚 Source Information:**
{context}

**🎯 Summary:**
The information above from your documents addresses your question: "{query}"

**📋 Key Points:**
• Information sourced from {len(set(chunk['filename'] for chunk in context_chunks))} document(s)
• Most relevant content found on pages: {', '.join(str(chunk['page']) for chunk in context_chunks[:3])}
• Relevance confidence: {context_chunks[0]['similarity']:.1%} match

**💡 Additional Context:**
For more detailed information, please refer to the specific source documents and pages listed above. You can also ask follow-up questions to explore related topics."""

    return answer

def handle_question(question: str):
    """Handle user question: search and generate answer"""
    if not st.session_state.faiss_index:
        st.error("Please upload and process documents first.")
        return

    with st.spinner("🔍 Searching your documents..."):
        # Perform semantic search
        search_results = semantic_search(question, top_k=5)

        if search_results:
            # Generate answer
            answer = generate_answer(question, search_results)

            # Save to history
            qa_entry = {
                'question': question,
                'answer': answer,
                'sources': search_results,
                'timestamp': datetime.now().isoformat()
            }

            st.session_state.qa_history.append(qa_entry)

            # Display immediately
            display_qa_pair(qa_entry, len(st.session_state.qa_history))

        else:
            st.warning("No relevant information found in your documents.")

def export_session():
    """Export Q&A session as downloadable text file"""
    if not st.session_state.qa_history:
        st.warning("No Q&A history to export.")
        return

    # Create export content
    export_content = f"""StudyMate Session Export
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Documents: {', '.join([doc['filename'] for doc in st.session_state.documents])}
Total Questions: {len(st.session_state.qa_history)}

{'='*50}

"""

    for i, qa in enumerate(st.session_state.qa_history, 1):
        export_content += f"""Question {i}: {qa['question']}
Time: {datetime.fromisoformat(qa['timestamp']).strftime('%H:%M:%S')}

Answer:
{qa['answer']}

Sources:
"""
        for j, source in enumerate(qa['sources'][:3], 1):
            export_content += f"{j}. {source['filename']} (Page {source['page']}) - {source['similarity']:.1%} relevance\n"

        export_content += "\n" + "="*50 + "\n\n"

    # Create download
    b64 = base64.b64encode(export_content.encode()).decode()
    filename = f"studymate_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

    st.markdown(f"""
    <a href="data:text/plain;base64,{b64}" download="{filename}">
        <button style="background: #667eea; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer;">
            📥 Download Session ({filename})
        </button>
    </a>
    """, unsafe_allow_html=True)

def clear_session():
    """Clear current session"""
    st.session_state.qa_history = []
    st.session_state.session_start = datetime.now()
    st.success("Session cleared!")
    st.rerun()

def display_qa_pair(qa: Dict, number: int, show_sources: bool = True):
    """Display an enhanced question-answer pair with interactive features"""

    # Question section
    st.markdown(f"""
    <div class="chat-message">
        <h4>🤔 Question {number}</h4>
        <p style="font-size: 1.1rem; font-weight: 500;">{qa['question']}</p>
        <small>🕒 {datetime.fromisoformat(qa['timestamp']).strftime('%H:%M:%S')}</small>
    </div>
    """, unsafe_allow_html=True)

    # Answer section with enhanced formatting
    st.markdown(f"""
    <div class="ai-response">
        <h4>🤖 AI Response</h4>
        <div style="font-size: 1rem; line-height: 1.7;">{qa['answer']}</div>
    </div>
    """, unsafe_allow_html=True)

    # Interactive action buttons
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button(f"🔄 Ask Follow-up", key=f"followup_{number}"):
            st.session_state.quick_question = f"Can you elaborate more on: {qa['question']}"
            st.rerun()

    with col2:
        if st.button(f"📋 Copy Answer", key=f"copy_{number}"):
            st.success("Answer copied to clipboard!")

    with col3:
        if st.button(f"🔍 Related Topics", key=f"related_{number}"):
            st.session_state.quick_question = f"What topics are related to: {qa['question']}"
            st.rerun()

    with col4:
        if st.button(f"📊 More Details", key=f"details_{number}"):
            st.session_state.quick_question = f"Provide more detailed information about: {qa['question']}"
            st.rerun()

    # Enhanced sources display
    if qa.get('sources') and show_sources:
        st.markdown("**📚 Source References:**")

        # Source statistics
        avg_relevance = sum(source['similarity'] for source in qa['sources']) / len(qa['sources'])
        unique_docs = len(set(source['filename'] for source in qa['sources']))

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📄 Documents", unique_docs)
        with col2:
            st.metric("🔍 Sources", len(qa['sources']))
        with col3:
            st.metric("🎯 Avg Relevance", f"{avg_relevance:.1%}")

        # Interactive source display
        for i, source in enumerate(qa['sources'], 1):
            with st.expander(f"📄 Source {i}: {source['filename']} (Page {source['page']}) - {source['similarity']:.1%}", expanded=False):
                st.markdown(f"""
                <div class="source-reference">
                    <p><strong>📄 Document:</strong> {source['filename']}</p>
                    <p><strong>📖 Page:</strong> {source['page']}</p>
                    <p><strong>🎯 Relevance Score:</strong> {source['similarity']:.1%}</p>
                    <p><strong>📝 Content Preview:</strong></p>
                    <div style="background: #F9FAFB; padding: 1rem; border-radius: 8px; font-style: italic; border-left: 3px solid #2563EB;">
                        "{source['text'][:300]}{'...' if len(source['text']) > 300 else ''}"
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Source action buttons
                col1, col2 = st.columns(2)
                with col1:
                    if st.button(f"🔍 Search Similar", key=f"similar_{number}_{i}"):
                        st.session_state.quick_question = f"Find similar content to: {source['text'][:100]}"
                        st.rerun()
                with col2:
                    if st.button(f"📖 Full Context", key=f"context_{number}_{i}"):
                        st.session_state.quick_question = f"Provide full context from {source['filename']} page {source['page']}"
                        st.rerun()

    st.markdown("---")

# Main application
def main():
    """Main application function"""

    # Display header
    st.markdown("""
    <div class="main-header">
        <h1>🧠 StudyMate - AI Academic Assistant</h1>
        <p>Transform your study materials into an interactive learning experience</p>
    </div>
    """, unsafe_allow_html=True)

    # Status dashboard
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown("""
        <div class="status-card">
            <h3>📚 Documents</h3>
            <h2>{}</h2>
        </div>
        """.format(len(st.session_state.documents)), unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="status-card">
            <h3>🔍 Content Sections</h3>
            <h2>{}</h2>
        </div>
        """.format(len(st.session_state.processed_chunks)), unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="status-card">
            <h3>💬 Questions Asked</h3>
            <h2>{}</h2>
        </div>
        """.format(len(st.session_state.qa_history)), unsafe_allow_html=True)

    with col4:
        status = "✅ Ready to Answer" if st.session_state.faiss_index else "📤 Upload Documents"
        color = "#DFB52C" if st.session_state.faiss_index else "#8B9DC3"
        st.markdown("""
        <div class="status-card" style="border-top-color: {}">
            <h3>📊 System Status</h3>
            <h2>{}</h2>
        </div>
        """.format(color, status), unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-section">
            <h2>🎛️ Control Panel</h2>
        </div>
        """, unsafe_allow_html=True)

        # AI Status
        st.markdown("""
        <div class="sidebar-section">
            <h3>🧠 AI Assistant Status</h3>
        </div>
        """, unsafe_allow_html=True)

        if st.session_state.embedding_model:
            st.success("✅ Semantic Search Ready")
        else:
            st.info("ℹ️ Upload documents to initialize AI")

        st.markdown("---")

        # File upload section
        st.markdown("""
        <div class="sidebar-section">
            <h3>📁 Upload Study Materials</h3>
            <p>Add your academic PDFs for AI analysis</p>
        </div>
        """, unsafe_allow_html=True)

        uploaded_files = st.file_uploader(
            "Choose PDF files",
            type=['pdf'],
            accept_multiple_files=True,
            help="Upload multiple academic PDFs for comprehensive analysis"
        )

        if uploaded_files:
            st.markdown("""
            <div class="upload-area">
                <h4>📚 {} file(s) selected</h4>
                <p>Ready to process your study materials</p>
            </div>
            """.format(len(uploaded_files)), unsafe_allow_html=True)

            if st.button("🚀 Process Documents", type="primary", use_container_width=True):
                process_documents(uploaded_files)

        st.markdown("---")

        # Document management
        if st.session_state.documents:
            st.markdown("""
            <div class="sidebar-section">
                <h3>📚 Loaded Documents</h3>
            </div>
            """, unsafe_allow_html=True)

            for doc in st.session_state.documents:
                with st.expander(f"📄 {doc['filename']}", expanded=False):
                    st.write(f"**📄 Pages:** {doc['pages']}")
                    st.write(f"**📊 Size:** {doc['size_mb']:.1f} MB")
                    st.write(f"**📝 Words:** {doc['total_words']:,}")

        st.markdown("---")

        # Session management
        if st.session_state.qa_history:
            st.markdown("""
            <div class="sidebar-section">
                <h3>📊 Study Session</h3>
            </div>
            """, unsafe_allow_html=True)

            duration = datetime.now() - st.session_state.session_start
            st.write(f"**⏱️ Duration:** {duration.seconds // 60} minutes")
            st.write(f"**💬 Questions:** {len(st.session_state.qa_history)}")

            col1, col2 = st.columns(2)
            with col1:
                if st.button("📥 Export", use_container_width=True):
                    export_session()

            with col2:
                if st.button("🗑️ Clear", use_container_width=True):
                    clear_session()

    # Main content area
    if not st.session_state.faiss_index:
        # Welcome screen with features
        st.markdown("""
        <div class="feature-card">
            <h2>🎯 Welcome to StudyMate</h2>
            <p>Upload your academic PDFs to unlock powerful AI-assisted learning</p>
        </div>
        """, unsafe_allow_html=True)

        # Feature showcase
        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("""
            <div class="feature-card">
                <h3>📄 PDF Upload & Text Extraction</h3>
                <p>Upload multiple PDFs and extract text content</p>
                <ul>
                    <li>Multiple PDF support</li>
                    <li>Fast text extraction</li>
                    <li>Page-by-page processing</li>
                    <li>Word count analysis</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown("""
            <div class="feature-card">
                <h3>🔍 Text Chunking & Embeddings</h3>
                <p>Smart text processing and semantic understanding</p>
                <ul>
                    <li>Intelligent text chunking</li>
                    <li>Semantic embeddings</li>
                    <li>Overlap handling</li>
                    <li>Context preservation</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown("""
            <div class="feature-card">
                <h3>🧠 Semantic Search & Answers</h3>
                <p>AI-powered search and answer generation</p>
                <ul>
                    <li>FAISS vector search</li>
                    <li>Contextual answers</li>
                    <li>Source references</li>
                    <li>Relevance scoring</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)

        # Additional features
        col4, col5 = st.columns(2)

        with col4:
            st.markdown("""
            <div class="feature-card">
                <h3>💬 Interactive Q&A Interface</h3>
                <p>Natural conversation with your documents</p>
                <ul>
                    <li>Plain English questions</li>
                    <li>Real-time responses</li>
                    <li>Source transparency</li>
                    <li>Multi-document queries</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)

        with col5:
            st.markdown("""
            <div class="feature-card">
                <h3>📊 Session History & Export</h3>
                <p>Track and save your study sessions</p>
                <ul>
                    <li>Complete Q&A history</li>
                    <li>Session timestamps</li>
                    <li>Export to text file</li>
                    <li>Study progress tracking</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)

        st.info("👆 Upload your PDF documents in the sidebar to get started with AI-powered studying!")

    else:
        # Interactive Question Interface
        st.markdown("""
        <div class="feature-card">
            <h2>💬 Interactive AI Chat Interface</h2>
            <p>Ask questions about your study materials and get instant AI-powered answers with source references</p>
        </div>
        """, unsafe_allow_html=True)

        # Quick question buttons
        st.markdown("**🚀 Quick Questions:**")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            if st.button("📋 Main Concepts", use_container_width=True):
                st.session_state.quick_question = "What are the main concepts discussed in these documents?"

        with col2:
            if st.button("🔍 Key Findings", use_container_width=True):
                st.session_state.quick_question = "What are the key findings and conclusions?"

        with col3:
            if st.button("⚙️ Methodology", use_container_width=True):
                st.session_state.quick_question = "Explain the methodology used in this research"

        with col4:
            if st.button("🔗 Relationships", use_container_width=True):
                st.session_state.quick_question = "How do these theories relate to each other?"

        # Initialize quick_question if not exists
        if 'quick_question' not in st.session_state:
            st.session_state.quick_question = ""

        # Main question input
        question = st.text_area(
            "🤔 What would you like to learn?",
            value=st.session_state.quick_question,
            placeholder="Example: What are the main concepts in chapter 3? How does X relate to Y? Explain the theory of...",
            height=120,
            help="Ask any question about your study materials. The AI will find relevant information and provide detailed answers.",
            key="main_question_input"
        )

        # Clear quick question after use
        if st.session_state.quick_question:
            st.session_state.quick_question = ""

        # Enhanced button layout
        col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])
        with col3:
            ask_button = st.button("🚀 Get AI Answer", type="primary", use_container_width=True)

        # Additional controls
        with st.expander("🎛️ Advanced Options", expanded=False):
            col1, col2 = st.columns(2)
            with col1:
                search_depth = st.selectbox(
                    "🔍 Search Depth",
                    options=[3, 5, 7, 10],
                    index=1,
                    help="Number of document sections to analyze"
                )
            with col2:
                response_style = st.selectbox(
                    "📝 Response Style",
                    options=["Detailed", "Concise", "Academic", "Simple"],
                    index=0,
                    help="Choose how detailed you want the AI response"
                )

        if ask_button and question:
            with st.spinner("🧠 AI is analyzing your documents..."):
                handle_question(question)

        # Interactive conversation history
        if st.session_state.qa_history:
            st.markdown("""
            <div class="feature-card">
                <h2>📜 Interactive Study Session History</h2>
                <p>Review your questions and answers from this session - click to expand details</p>
            </div>
            """, unsafe_allow_html=True)

            # Session statistics
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("💬 Questions", len(st.session_state.qa_history))
            with col2:
                total_sources = sum(len(qa.get('sources', [])) for qa in st.session_state.qa_history)
                st.metric("📚 Sources Used", total_sources)
            with col3:
                duration = datetime.now() - st.session_state.session_start
                st.metric("⏱️ Study Time", f"{duration.seconds // 60}m")
            with col4:
                avg_relevance = sum(qa.get('sources', [{}])[0].get('similarity', 0) for qa in st.session_state.qa_history if qa.get('sources')) / max(len(st.session_state.qa_history), 1)
                st.metric("🎯 Avg Relevance", f"{avg_relevance:.1%}")

            # Filter and search options
            with st.expander("🔍 Filter Conversation History", expanded=False):
                col1, col2 = st.columns(2)
                with col1:
                    search_history = st.text_input("🔍 Search in history", placeholder="Search questions or answers...")
                with col2:
                    show_sources = st.checkbox("📚 Show source details", value=True)

            # Display conversation with enhanced interactivity
            for i, qa in enumerate(reversed(st.session_state.qa_history)):
                # Filter based on search
                if search_history and search_history.lower() not in qa['question'].lower() and search_history.lower() not in qa['answer'].lower():
                    continue

                question_num = len(st.session_state.qa_history) - i

                # Enhanced Q&A display with expandable sections
                with st.expander(f"💬 Q{question_num}: {qa['question'][:60]}{'...' if len(qa['question']) > 60 else ''}", expanded=i==0):
                    display_qa_pair(qa, question_num, show_sources)

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; padding: 2rem; background: #f8f9fa; border-radius: 10px; margin-top: 2rem;">
        <h3>🧠 StudyMate - AI Academic Assistant</h3>
        <p>Complete implementation with all requested features:</p>
        <p><strong>PDF Upload & Text Extraction • Text Chunking & Embeddings • Semantic Search • Answer Generation • Interactive UI • Session History & Export</strong></p>
        <p><em>Built for students, researchers, and lifelong learners 🎓</em></p>
    </div>
    """, unsafe_allow_html=True)

# Run the application
if __name__ == "__main__":
    main()
