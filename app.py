"""
StudyMate - AI Academic Assistant
Main Streamlit Application

A comprehensive AI-powered study companion that enables students to interact
with their academic materials through conversational Q&A.
"""

import streamlit as st
import sys
import os

# Add the current directory to Python path for module imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import Config
from modules.pdf_processor import PDFProcessor
from modules.embeddings import EmbeddingManager
from modules.qa_engine import QAEngine
from modules.study_modes import StudyModeManager, StudyMode
from modules.session_manager import SessionManager


def initialize_app():
    """Initialize the Streamlit app configuration."""
    st.set_page_config(
        page_title=Config.PAGE_TITLE,
        page_icon=Config.PAGE_ICON,
        layout=Config.LAYOUT,
        initial_sidebar_state="expanded"
    )


def initialize_session_state():
    """Initialize session state variables."""
    if 'pdf_processor' not in st.session_state:
        st.session_state.pdf_processor = PDFProcessor()
    
    if 'embedding_manager' not in st.session_state:
        st.session_state.embedding_manager = EmbeddingManager()
    
    if 'qa_engine' not in st.session_state:
        st.session_state.qa_engine = QAEngine()
    
    if 'study_mode_manager' not in st.session_state:
        st.session_state.study_mode_manager = StudyModeManager()
    
    if 'session_manager' not in st.session_state:
        st.session_state.session_manager = SessionManager()
    
    if 'documents_processed' not in st.session_state:
        st.session_state.documents_processed = False
    
    if 'current_chunks' not in st.session_state:
        st.session_state.current_chunks = []


def display_header():
    """Display the main application header."""
    st.title("📚 StudyMate - AI Academic Assistant")
    st.markdown("""
    Transform your study materials into an interactive learning experience. 
    Upload PDFs and ask questions to get AI-powered answers with source references.
    """)


def display_sidebar():
    """Display and manage the sidebar content."""
    with st.sidebar:
        st.title("🎛️ Control Panel")
        
        # Study Mode Selection
        current_mode = st.session_state.study_mode_manager.display_mode_selector()
        
        st.markdown("---")
        
        # PDF Upload Section
        st.markdown("## 📁 Document Upload")
        uploaded_files = st.session_state.pdf_processor.upload_pdfs()
        
        if uploaded_files:
            if st.button("🔄 Process Documents", type="primary", use_container_width=True):
                process_documents(uploaded_files)
        
        # Document Status
        if st.session_state.documents_processed:
            st.success(f"✅ {len(st.session_state.current_chunks)} chunks ready")
            
            # Index statistics
            stats = st.session_state.embedding_manager.get_index_stats()
            if stats.get('status') == 'Index ready':
                st.info(f"📊 Index: {stats['total_chunks']} chunks")
        
        st.markdown("---")
        
        # Session Management
        st.markdown("## 📋 Session")
        session_stats = st.session_state.session_manager.get_session_stats()
        
        if session_stats['total_questions'] > 0:
            st.metric("Questions Asked", session_stats['total_questions'])
            st.metric("Session Time", session_stats['session_duration'])
        
        # Export and Clear Options
        if st.button("📥 Export Session", use_container_width=True):
            st.session_state.show_export = True
        
        if st.button("🗑️ Clear Session", use_container_width=True):
            st.session_state.session_manager.clear_session()
            st.rerun()


def process_documents(uploaded_files):
    """Process uploaded PDF documents."""
    with st.spinner("Processing documents..."):
        try:
            # Process PDFs and create chunks
            chunks, stats = st.session_state.pdf_processor.process_uploaded_files(uploaded_files)
            
            if chunks:
                # Build FAISS index
                success = st.session_state.embedding_manager.build_faiss_index(chunks)
                
                if success:
                    st.session_state.current_chunks = chunks
                    st.session_state.documents_processed = True
                    
                    st.success(f"""
                    ✅ Successfully processed {stats['successful_files']} files!
                    - Created {stats['total_chunks']} text chunks
                    - Total words: {stats['total_words']:,}
                    """)
                else:
                    st.error("Failed to build search index. Please try again.")
            else:
                st.error("No content could be extracted from the uploaded files.")
                
        except Exception as e:
            st.error(f"Error processing documents: {str(e)}")


def display_main_interface():
    """Display the main Q&A interface."""
    if not st.session_state.documents_processed:
        st.info("👆 Please upload and process PDF documents in the sidebar to get started.")
        
        # Display welcome information
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            ### 🎯 Concept Clarification
            Get clear explanations of concepts and definitions with educational examples.
            """)
        
        with col2:
            st.markdown("""
            ### 🎤 Viva Preparation
            Comprehensive answers structured for oral examination preparation.
            """)
        
        with col3:
            st.markdown("""
            ### 🔬 Multi-PDF Research
            Synthesize information across multiple documents for research insights.
            """)
        
        return
    
    # Display current mode info
    st.session_state.study_mode_manager.display_mode_info()
    
    # Question input
    current_mode = st.session_state.study_mode_manager.current_mode
    placeholder = st.session_state.study_mode_manager.get_question_placeholder(current_mode)
    
    question = st.text_area(
        "💭 Ask your question:",
        placeholder=placeholder,
        height=100,
        help="Type your question about the uploaded documents"
    )
    
    # Submit button
    col1, col2 = st.columns([3, 1])
    with col2:
        submit_clicked = st.button("🚀 Ask", type="primary", use_container_width=True)
    
    # Process question
    if submit_clicked and question:
        if st.session_state.qa_engine.validate_question(question):
            answer_question(question, current_mode)
    
    # Display recent questions for quick access
    recent_questions = st.session_state.session_manager.get_recent_questions(3)
    if recent_questions:
        st.markdown("### 🕒 Recent Questions")
        for i, recent_q in enumerate(recent_questions):
            if st.button(f"↻ {recent_q[:80]}...", key=f"recent_{i}"):
                answer_question(recent_q, current_mode)


def answer_question(question: str, mode: StudyMode):
    """Process and answer a user question."""
    try:
        # Retrieve relevant chunks
        similar_chunks = st.session_state.embedding_manager.search_similar_chunks(
            question, 
            k=Config.MAX_CHUNKS_RETRIEVED
        )
        
        # Customize retrieval based on study mode
        filtered_chunks = st.session_state.study_mode_manager.customize_retrieval(
            mode, similar_chunks
        )
        
        # Generate answer
        qa_result = st.session_state.qa_engine.answer_question(
            question, filtered_chunks, mode.value
        )
        
        # Display answer
        st.session_state.qa_engine.format_answer_display(qa_result)
        
        # Add to session history
        st.session_state.session_manager.add_qa_pair(question, qa_result)
        
    except Exception as e:
        st.error(f"Error processing question: {str(e)}")


def display_export_section():
    """Display export options when requested."""
    if st.session_state.get('show_export', False):
        st.markdown("---")
        st.session_state.session_manager.display_export_options()
        
        if st.button("❌ Close Export"):
            st.session_state.show_export = False
            st.rerun()


def display_session_history():
    """Display session history in an expander."""
    if st.session_state.session_manager.get_session_stats()['total_questions'] > 0:
        with st.expander("📋 View Session History", expanded=False):
            st.session_state.session_manager.display_session_history()


def main():
    """Main application function."""
    # Initialize app
    initialize_app()
    initialize_session_state()
    
    # Check configuration
    if not Config.validate_config():
        st.error("⚠️ Configuration Error")
        st.markdown("""
        Missing required environment variables. Please:
        1. Copy `.env.template` to `.env`
        2. Add your IBM Watsonx credentials
        3. Restart the application
        """)
        st.stop()
    
    # Display UI
    display_header()
    display_sidebar()
    display_main_interface()
    display_export_section()
    display_session_history()


if __name__ == "__main__":
    main()
