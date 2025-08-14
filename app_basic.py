"""
StudyMate - Basic Version (without heavy dependencies)
A simplified version that demonstrates the UI and basic functionality.
"""

import streamlit as st
import os
from datetime import datetime
from typing import List, Dict

# Basic configuration
st.set_page_config(
    page_title="StudyMate - AI Academic Assistant",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

def initialize_session_state():
    """Initialize session state variables."""
    if 'qa_history' not in st.session_state:
        st.session_state.qa_history = []
    
    if 'session_start_time' not in st.session_state:
        st.session_state.session_start_time = datetime.now()
    
    if 'documents_processed' not in st.session_state:
        st.session_state.documents_processed = False
    
    if 'current_mode' not in st.session_state:
        st.session_state.current_mode = "concept"

def display_header():
    """Display the main application header."""
    st.title("📚 StudyMate - AI Academic Assistant")
    st.markdown("""
    **Demo Version** - Transform your study materials into an interactive learning experience. 
    Upload PDFs and ask questions to get AI-powered answers with source references.
    
    ⚠️ *This is a basic demo version. Full functionality requires additional dependencies.*
    """)

def display_sidebar():
    """Display and manage the sidebar content."""
    with st.sidebar:
        st.title("🎛️ Control Panel")
        
        # Study Mode Selection
        st.markdown("## 📚 Study Mode")
        mode_options = {
            "🎯 Concept Clarification": "concept",
            "🎤 Viva Preparation": "viva", 
            "🔬 Multi-PDF Research": "research"
        }
        
        selected_mode = st.selectbox(
            "Choose your study approach:",
            options=list(mode_options.keys()),
            index=0
        )
        
        st.session_state.current_mode = mode_options[selected_mode]
        
        # Mode description
        mode_descriptions = {
            "concept": "Get clear explanations of concepts and definitions with educational examples.",
            "viva": "Comprehensive answers structured for oral examination preparation.",
            "research": "Synthesize information across multiple documents for research insights."
        }
        
        st.info(mode_descriptions[st.session_state.current_mode])
        
        st.markdown("---")
        
        # PDF Upload Section (Demo)
        st.markdown("## 📁 Document Upload")
        uploaded_files = st.file_uploader(
            "Upload PDF files",
            type=['pdf'],
            accept_multiple_files=True,
            help="Upload one or more PDF files to analyze"
        )
        
        if uploaded_files:
            st.success(f"✅ {len(uploaded_files)} file(s) uploaded")
            
            if st.button("🔄 Process Documents", type="primary"):
                with st.spinner("Processing documents..."):
                    # Simulate processing
                    import time
                    time.sleep(2)
                    st.session_state.documents_processed = True
                    st.success("Documents processed successfully!")
                    st.rerun()
        
        # Document Status
        if st.session_state.documents_processed:
            st.success("✅ Documents ready for questions")
        
        st.markdown("---")
        
        # Session Management
        st.markdown("## 📋 Session")
        if st.session_state.qa_history:
            st.metric("Questions Asked", len(st.session_state.qa_history))
            
            if st.button("📥 Export Session"):
                export_session()
            
            if st.button("🗑️ Clear Session"):
                st.session_state.qa_history = []
                st.session_state.documents_processed = False
                st.success("Session cleared!")
                st.rerun()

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
        
        # Demo section
        st.markdown("---")
        st.markdown("### 🚀 Try the Demo")
        st.markdown("Even without documents, you can try asking questions to see how the interface works:")
        
        demo_question = st.text_area(
            "💭 Ask a demo question:",
            placeholder="What is machine learning?",
            height=100
        )
        
        if st.button("🚀 Ask Demo Question", type="primary"):
            if demo_question:
                handle_demo_question(demo_question)
        
        return
    
    # Display current mode info
    mode_info = {
        "concept": "🎯 Concept Clarification Mode",
        "viva": "🎤 Viva Preparation Mode", 
        "research": "🔬 Multi-PDF Research Mode"
    }
    
    st.markdown(f"**Current Mode:** {mode_info[st.session_state.current_mode]}")
    
    # Question input
    placeholders = {
        "concept": "Ask about a concept you'd like to understand better...",
        "viva": "Ask a question as if you're in an oral examination...",
        "research": "Ask a research question that might span multiple documents..."
    }
    
    question = st.text_area(
        "💭 Ask your question:",
        placeholder=placeholders[st.session_state.current_mode],
        height=100,
        help="Type your question about the uploaded documents"
    )
    
    # Submit button
    col1, col2 = st.columns([3, 1])
    with col2:
        submit_clicked = st.button("🚀 Ask", type="primary", use_container_width=True)
    
    # Process question
    if submit_clicked and question:
        handle_question(question)

def handle_demo_question(question: str):
    """Handle demo questions without actual processing."""
    with st.spinner("Generating demo answer..."):
        import time
        time.sleep(1)
        
        # Generate a demo response
        demo_answer = f"""
        **Demo Response for:** "{question}"
        
        This is a demonstration of how StudyMate would respond to your question. In the full version with all dependencies installed:
        
        1. **Document Analysis**: Your uploaded PDFs would be processed and chunked into searchable segments
        2. **Semantic Search**: The system would find the most relevant content using AI embeddings
        3. **AI Generation**: IBM Watsonx would generate a comprehensive answer based on your documents
        4. **Source Attribution**: You'd see exactly which documents and pages the answer came from
        
        **Current Mode**: {st.session_state.current_mode.title()}
        
        To experience the full functionality, please install the required dependencies and configure your IBM Watsonx credentials.
        """
        
        # Display the demo answer
        st.markdown("### 📝 Demo Answer")
        st.markdown(demo_answer)
        
        # Add to history
        qa_entry = {
            'timestamp': datetime.now().isoformat(),
            'question': question,
            'answer': demo_answer,
            'mode': st.session_state.current_mode,
            'type': 'demo'
        }
        
        st.session_state.qa_history.append(qa_entry)

def handle_question(question: str):
    """Handle real questions (requires full dependencies)."""
    st.error("""
    **Full Processing Not Available**
    
    This demo version cannot process real documents. To enable full functionality:
    
    1. Install all dependencies: `pip install -r requirements.txt`
    2. Configure IBM Watsonx credentials in `.env` file
    3. Run the full version: `python app.py`
    """)

def export_session():
    """Export session history."""
    if not st.session_state.qa_history:
        st.warning("No session history to export.")
        return
    
    # Create export content
    export_text = f"""StudyMate Session Export
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Total Questions: {len(st.session_state.qa_history)}

{'='*60}

"""
    
    for i, qa in enumerate(st.session_state.qa_history, 1):
        export_text += f"""Question {i}:
Time: {datetime.fromisoformat(qa['timestamp']).strftime('%Y-%m-%d %H:%M:%S')}
Mode: {qa['mode'].title()}
Type: {qa.get('type', 'normal')}

Q: {qa['question']}

A: {qa['answer']}

{'-'*40}

"""
    
    # Download button
    st.download_button(
        label="📄 Download Session",
        data=export_text,
        file_name=f"studymate_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
        mime="text/plain"
    )

def display_session_history():
    """Display session history."""
    if st.session_state.qa_history:
        with st.expander("📋 View Session History", expanded=False):
            for i, qa in enumerate(reversed(st.session_state.qa_history), 1):
                st.markdown(f"**Q{len(st.session_state.qa_history) - i + 1}:** {qa['question']}")
                st.markdown(f"**Mode:** {qa['mode'].title()}")
                st.markdown(f"**Time:** {datetime.fromisoformat(qa['timestamp']).strftime('%H:%M:%S')}")
                
                with st.expander("View Answer", expanded=False):
                    st.markdown(qa['answer'])
                
                st.markdown("---")

def main():
    """Main application function."""
    initialize_session_state()
    display_header()
    display_sidebar()
    display_main_interface()
    display_session_history()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    **StudyMate Demo Version** | Built with Streamlit | 
    [Install Full Version](README.md) for complete functionality
    """)

if __name__ == "__main__":
    main()
