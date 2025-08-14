"""
StudyMate - AI Academic Assistant with IBM Granite Models
Main Streamlit Application using IBM Granite models from HuggingFace

A comprehensive AI-powered study companion that enables students to interact
with their academic materials through conversational Q&A using IBM Granite models.
"""

import streamlit as st
import sys
import os

# Add the current directory to Python path for module imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import Config
from modules.pdf_processor import PDFProcessor
from modules.embeddings import EmbeddingManager
from modules.qa_engine_granite import GraniteQAEngine
from modules.study_modes import StudyModeManager, StudyMode
from modules.session_manager import SessionManager


def initialize_app():
    """Initialize the Streamlit app configuration."""
    st.set_page_config(
        page_title="StudyMate - AI Academic Assistant (IBM Granite)",
        page_icon="🧠",
        layout=Config.LAYOUT,
        initial_sidebar_state="expanded"
    )


def initialize_session_state():
    """Initialize session state variables."""
    if 'pdf_processor' not in st.session_state:
        st.session_state.pdf_processor = PDFProcessor()
    
    if 'embedding_manager' not in st.session_state:
        st.session_state.embedding_manager = EmbeddingManager()
    
    if 'granite_qa_engine' not in st.session_state:
        st.session_state.granite_qa_engine = GraniteQAEngine()
    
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
    st.title("🧠 StudyMate - AI Academic Assistant")
    st.markdown("### Powered by IBM Granite Models from HuggingFace")
    
    # Display model info
    model_info = st.session_state.granite_qa_engine.get_model_info()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("🤖 Model", model_info['model_name'].split('/')[-1])
    with col2:
        st.metric("💻 Device", model_info['device'].upper())
    with col3:
        status = "✅ Loaded" if model_info['loaded'] else "⚠️ Demo Mode"
        st.metric("📊 Status", status)
    
    st.markdown("""
    Transform your study materials into an interactive learning experience using **IBM Granite models**. 
    Upload PDFs and ask questions to get AI-powered answers with source references.
    """)


def display_sidebar():
    """Display and manage the sidebar content."""
    with st.sidebar:
        st.title("🎛️ Control Panel")
        
        # Model Information
        st.markdown("## 🧠 IBM Granite Model")
        model_info = st.session_state.granite_qa_engine.get_model_info()
        
        if model_info['loaded']:
            st.success(f"✅ {model_info['model_name']}")
            st.info(f"Running on: {model_info['device']}")
        else:
            st.warning("⚠️ Demo Mode - Install dependencies for full functionality")
        
        st.markdown("---")
        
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
                    - Ready for IBM Granite analysis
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
            Get clear explanations using IBM Granite's advanced language understanding.
            """)
        
        with col2:
            st.markdown("""
            ### 🎤 Viva Preparation
            Comprehensive answers optimized for oral examinations with Granite's reasoning.
            """)
        
        with col3:
            st.markdown("""
            ### 🔬 Multi-PDF Research
            Synthesize information across documents using Granite's analytical capabilities.
            """)
        
        # Demo section
        st.markdown("---")
        st.markdown("### 🚀 Try IBM Granite Demo")
        st.markdown("Experience IBM Granite's capabilities even without documents:")
        
        demo_question = st.text_area(
            "💭 Ask a demo question:",
            placeholder="What are the key features of IBM Granite models?",
            height=100
        )
        
        if st.button("🧠 Ask IBM Granite", type="primary"):
            if demo_question:
                handle_demo_question(demo_question)
        
        return
    
    # Display current mode info
    st.session_state.study_mode_manager.display_mode_info()
    
    # Question input
    current_mode = st.session_state.study_mode_manager.current_mode
    placeholder = st.session_state.study_mode_manager.get_question_placeholder(current_mode)
    
    question = st.text_area(
        "💭 Ask IBM Granite:",
        placeholder=placeholder,
        height=100,
        help="Type your question about the uploaded documents"
    )
    
    # Submit button
    col1, col2 = st.columns([3, 1])
    with col2:
        submit_clicked = st.button("🧠 Ask Granite", type="primary", use_container_width=True)
    
    # Process question
    if submit_clicked and question:
        if st.session_state.granite_qa_engine.validate_question(question):
            answer_question(question, current_mode)


def handle_demo_question(question: str):
    """Handle demo questions using IBM Granite."""
    # Create empty context for demo
    demo_chunks = []
    
    # Use Granite QA engine for demo
    qa_result = st.session_state.granite_qa_engine.answer_question(
        question, demo_chunks, "concept"
    )
    
    # Display the answer
    st.session_state.granite_qa_engine.format_answer_display(qa_result)
    
    # Add to session history
    st.session_state.session_manager.add_qa_pair(question, qa_result)


def answer_question(question: str, mode: StudyMode):
    """Process and answer a user question using IBM Granite."""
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
        
        # Generate answer using IBM Granite
        qa_result = st.session_state.granite_qa_engine.answer_question(
            question, filtered_chunks, mode.value
        )
        
        # Display answer
        st.session_state.granite_qa_engine.format_answer_display(qa_result)
        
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
    
    # Display UI
    display_header()
    display_sidebar()
    display_main_interface()
    display_export_section()
    display_session_history()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    **StudyMate with IBM Granite** | Powered by HuggingFace Transformers | 
    Built with ❤️ for Academic Excellence
    """)


if __name__ == "__main__":
    main()
