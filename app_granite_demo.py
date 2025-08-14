"""
StudyMate - IBM Granite Demo Version
A demonstration version showcasing IBM Granite integration without heavy dependencies.
"""

import streamlit as st
import os
from datetime import datetime
from typing import List, Dict

# Basic configuration
st.set_page_config(
    page_title="StudyMate - IBM Granite Demo",
    page_icon="🧠",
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
    st.title("🧠 StudyMate - AI Academic Assistant")
    st.markdown("### Powered by IBM Granite Models from HuggingFace")
    
    # Display model info
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("🤖 Model", "IBM Granite 3.1-8B")
    with col2:
        st.metric("💻 Source", "HuggingFace")
    with col3:
        st.metric("📊 Status", "Demo Mode")
    
    st.markdown("""
    **Experience IBM Granite's Power** - Transform your study materials into an interactive learning experience 
    using state-of-the-art IBM Granite models from HuggingFace. Upload PDFs and ask questions to get 
    AI-powered answers with source references.
    
    🔥 **IBM Granite Features:**
    - Advanced reasoning and comprehension
    - Optimized for academic and research content
    - Multi-language support
    - Efficient inference on consumer hardware
    """)

def display_sidebar():
    """Display and manage the sidebar content."""
    with st.sidebar:
        st.title("🎛️ Control Panel")
        
        # IBM Granite Model Information
        st.markdown("## 🧠 IBM Granite Model")
        st.success("✅ ibm-granite/granite-3.1-8b-instruct")
        st.info("📍 Source: HuggingFace Hub")
        st.warning("⚠️ Demo Mode - Install dependencies for full functionality")
        
        with st.expander("🔧 Model Details", expanded=False):
            st.markdown("""
            **IBM Granite 3.1-8B-Instruct**
            - Parameters: 8 billion
            - Context Length: 128K tokens
            - Languages: 12 languages supported
            - Programming: 116 programming languages
            - License: Apache 2.0
            - Optimized for: Academic & Research tasks
            """)
        
        st.markdown("---")
        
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
            "concept": "IBM Granite provides clear explanations with advanced reasoning and contextual understanding.",
            "viva": "Comprehensive answers optimized for oral examinations using Granite's analytical capabilities.",
            "research": "Synthesize information across multiple documents with Granite's multi-modal reasoning."
        }
        
        st.info(mode_descriptions[st.session_state.current_mode])
        
        st.markdown("---")
        
        # PDF Upload Section (Demo)
        st.markdown("## 📁 Document Upload")
        uploaded_files = st.file_uploader(
            "Upload PDF files",
            type=['pdf'],
            accept_multiple_files=True,
            help="Upload PDFs to analyze with IBM Granite"
        )
        
        if uploaded_files:
            st.success(f"✅ {len(uploaded_files)} file(s) uploaded")
            
            if st.button("🧠 Process with Granite", type="primary"):
                with st.spinner("Processing with IBM Granite..."):
                    import time
                    time.sleep(3)
                    st.session_state.documents_processed = True
                    st.success("Documents processed with IBM Granite!")
                    st.rerun()
        
        # Document Status
        if st.session_state.documents_processed:
            st.success("✅ Documents ready for Granite analysis")
        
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
        
        # Display IBM Granite capabilities
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            ### 🎯 Advanced Reasoning
            IBM Granite excels at understanding complex academic concepts and providing clear explanations.
            """)
        
        with col2:
            st.markdown("""
            ### 🎤 Examination Ready
            Optimized responses for oral examinations with comprehensive coverage and structured answers.
            """)
        
        with col3:
            st.markdown("""
            ### 🔬 Research Synthesis
            Multi-document analysis with advanced reasoning across different sources and perspectives.
            """)
        
        # Demo section
        st.markdown("---")
        st.markdown("### 🚀 Try IBM Granite Demo")
        st.markdown("Experience IBM Granite's capabilities with these sample questions:")
        
        # Sample questions
        sample_questions = [
            "What are the key advantages of IBM Granite models?",
            "How does IBM Granite compare to other language models?",
            "Explain the architecture of IBM Granite models",
            "What makes IBM Granite suitable for academic applications?"
        ]
        
        selected_sample = st.selectbox("Choose a sample question:", [""] + sample_questions)
        
        demo_question = st.text_area(
            "💭 Ask IBM Granite:",
            value=selected_sample,
            placeholder="What are the key features of IBM Granite models?",
            height=100
        )
        
        if st.button("🧠 Ask IBM Granite", type="primary"):
            if demo_question:
                handle_granite_demo_question(demo_question)
        
        return
    
    # Display current mode info
    mode_info = {
        "concept": "🎯 Concept Clarification with IBM Granite",
        "viva": "🎤 Viva Preparation with IBM Granite", 
        "research": "🔬 Multi-PDF Research with IBM Granite"
    }
    
    st.markdown(f"**Current Mode:** {mode_info[st.session_state.current_mode]}")
    
    # Question input
    placeholders = {
        "concept": "Ask IBM Granite about a concept you'd like to understand better...",
        "viva": "Ask IBM Granite a question as if you're in an oral examination...",
        "research": "Ask IBM Granite a research question spanning multiple documents..."
    }
    
    question = st.text_area(
        "💭 Ask IBM Granite:",
        placeholder=placeholders[st.session_state.current_mode],
        height=100,
        help="Type your question about the uploaded documents"
    )
    
    # Submit button
    col1, col2 = st.columns([3, 1])
    with col2:
        submit_clicked = st.button("🧠 Ask Granite", type="primary", use_container_width=True)
    
    # Process question
    if submit_clicked and question:
        handle_granite_question(question)

def handle_granite_demo_question(question: str):
    """Handle demo questions showcasing IBM Granite capabilities."""
    with st.spinner("IBM Granite is thinking..."):
        import time
        time.sleep(2)
        
        # Generate a comprehensive demo response about IBM Granite
        granite_responses = {
            "advantages": """
            **IBM Granite Model Advantages:**
            
            🧠 **Advanced Architecture**: Built on state-of-the-art transformer architecture with 8 billion parameters, optimized for reasoning and comprehension tasks.
            
            📚 **Academic Optimization**: Specifically trained on diverse academic and research content, making it ideal for educational applications like StudyMate.
            
            🌍 **Multi-language Support**: Supports 12 languages and 116 programming languages, enabling global academic collaboration.
            
            ⚡ **Efficient Inference**: Optimized for consumer hardware while maintaining high performance, making advanced AI accessible.
            
            🔓 **Open Source**: Apache 2.0 license allows for commercial and research use, fostering innovation and transparency.
            
            🎯 **Context Understanding**: 128K token context window enables analysis of long documents and complex academic papers.
            """,
            "compare": """
            **IBM Granite vs Other Language Models:**
            
            📊 **Performance**: Competitive with models like GPT-3.5 while being more efficient and specialized for academic tasks.
            
            🎓 **Academic Focus**: Unlike general-purpose models, Granite is specifically optimized for educational and research applications.
            
            💰 **Cost Effective**: Open-source nature eliminates API costs, making it ideal for educational institutions.
            
            🔒 **Privacy**: Local deployment ensures sensitive academic data remains secure and private.
            
            🛠️ **Customizable**: Can be fine-tuned for specific academic domains or institutional needs.
            
            ⚖️ **Licensing**: Apache 2.0 license provides more flexibility compared to proprietary models.
            """,
            "architecture": """
            **IBM Granite Architecture:**
            
            🏗️ **Transformer Base**: Built on the proven transformer architecture with optimizations for academic reasoning.
            
            📊 **8B Parameters**: Carefully balanced parameter count for optimal performance-to-efficiency ratio.
            
            🧮 **Training Data**: Trained on 12 trillion tokens across diverse academic, scientific, and technical content.
            
            🔄 **Progressive Training**: Uses advanced training techniques including progressive context length extension.
            
            🎯 **Instruction Tuning**: Fine-tuned specifically for instruction-following and question-answering tasks.
            
            🔧 **Optimization**: Hardware-aware optimizations for efficient deployment on various computing platforms.
            """
        }
        
        # Determine response based on question content
        question_lower = question.lower()
        if "advantage" in question_lower or "benefit" in question_lower:
            demo_answer = granite_responses["advantages"]
        elif "compare" in question_lower or "vs" in question_lower or "versus" in question_lower:
            demo_answer = granite_responses["compare"]
        elif "architecture" in question_lower or "structure" in question_lower:
            demo_answer = granite_responses["architecture"]
        else:
            demo_answer = f"""
            **IBM Granite Response to:** "{question}"
            
            🧠 **Powered by IBM Granite 3.1-8B-Instruct**
            
            IBM Granite models represent a significant advancement in open-source language models, specifically designed for academic and research applications. Here's what makes them special:
            
            **Key Features:**
            - 🎯 **Academic Optimization**: Trained on diverse educational content
            - 🌍 **Multi-language**: Supports 12 languages and 116 programming languages  
            - ⚡ **Efficient**: Optimized for consumer hardware deployment
            - 🔓 **Open Source**: Apache 2.0 license for maximum flexibility
            - 📖 **Long Context**: 128K token context window for document analysis
            
            **In StudyMate Context:**
            IBM Granite excels at understanding academic content, providing detailed explanations, and synthesizing information across multiple sources. Its instruction-following capabilities make it ideal for educational Q&A applications.
            
            **Current Mode**: {st.session_state.current_mode.title()}
            
            To experience the full power of IBM Granite, install the complete dependencies and upload your academic documents!
            """
        
        # Display the demo answer
        st.markdown("### 🧠 IBM Granite Response")
        st.markdown(demo_answer)
        
        # Add to history
        qa_entry = {
            'timestamp': datetime.now().isoformat(),
            'question': question,
            'answer': demo_answer,
            'mode': st.session_state.current_mode,
            'model': 'IBM Granite 3.1-8B (Demo)',
            'type': 'demo'
        }
        
        st.session_state.qa_history.append(qa_entry)

def handle_granite_question(question: str):
    """Handle real questions (requires full dependencies)."""
    st.error("""
    **Full IBM Granite Processing Not Available**
    
    This demo version showcases the interface. To enable full IBM Granite functionality:
    
    1. **Install Dependencies**: `pip install transformers torch accelerate`
    2. **Run Full Version**: `streamlit run app_granite.py`
    3. **Hardware Requirements**: 8GB+ RAM recommended for optimal performance
    
    The full version will:
    - Load IBM Granite models from HuggingFace
    - Process your PDF documents with advanced NLP
    - Generate contextual answers using Granite's reasoning capabilities
    - Provide source attribution and detailed analysis
    """)

def export_session():
    """Export session history."""
    if not st.session_state.qa_history:
        st.warning("No session history to export.")
        return
    
    # Create export content
    export_text = f"""StudyMate IBM Granite Session Export
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Model: IBM Granite 3.1-8B-Instruct
Total Questions: {len(st.session_state.qa_history)}

{'='*60}

"""
    
    for i, qa in enumerate(st.session_state.qa_history, 1):
        export_text += f"""Question {i}:
Time: {datetime.fromisoformat(qa['timestamp']).strftime('%Y-%m-%d %H:%M:%S')}
Mode: {qa['mode'].title()}
Model: {qa.get('model', 'IBM Granite')}

Q: {qa['question']}

A: {qa['answer']}

{'-'*40}

"""
    
    # Download button
    st.download_button(
        label="📄 Download IBM Granite Session",
        data=export_text,
        file_name=f"studymate_granite_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
        mime="text/plain"
    )

def display_session_history():
    """Display session history."""
    if st.session_state.qa_history:
        with st.expander("📋 View IBM Granite Session History", expanded=False):
            for i, qa in enumerate(reversed(st.session_state.qa_history), 1):
                st.markdown(f"**Q{len(st.session_state.qa_history) - i + 1}:** {qa['question']}")
                st.markdown(f"**Mode:** {qa['mode'].title()}")
                st.markdown(f"**Model:** {qa.get('model', 'IBM Granite')}")
                st.markdown(f"**Time:** {datetime.fromisoformat(qa['timestamp']).strftime('%H:%M:%S')}")
                
                with st.expander("View IBM Granite Answer", expanded=False):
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
    **StudyMate with IBM Granite Demo** | 
    🤖 Powered by IBM Granite 3.1-8B-Instruct from HuggingFace | 
    Built with ❤️ for Academic Excellence
    """)

if __name__ == "__main__":
    main()
