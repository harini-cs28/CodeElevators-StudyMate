"""
StudyMate - AI Academic Assistant
Interactive study platform for academic PDF analysis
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
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch

# Configure Streamlit page
st.set_page_config(
    page_title="StudyMate - AI Academic Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for interactive UI
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        margin-bottom: 2rem;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    .feature-card {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 5px solid #667eea;
        margin: 1rem 0;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        transition: transform 0.2s;
    }
    .feature-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 20px rgba(0,0,0,0.1);
    }
    .chat-message {
        background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%);
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
        border-left: 4px solid #2196f3;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    .ai-response {
        background: linear-gradient(135deg, #f3e5f5 0%, #e1bee7 100%);
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
        border-left: 4px solid #9c27b0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    .source-reference {
        background: linear-gradient(135deg, #fff8e1 0%, #ffecb3 100%);
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #ff9800;
        margin: 0.5rem 0;
        font-size: 0.9em;
        box-shadow: 0 1px 5px rgba(0,0,0,0.05);
    }
    .status-card {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        border-top: 3px solid #4caf50;
    }
    .upload-area {
        border: 2px dashed #667eea;
        border-radius: 10px;
        padding: 2rem;
        text-align: center;
        background: #f8f9ff;
        margin: 1rem 0;
    }
    .sidebar-section {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 4px solid #667eea;
    }
</style>
""", unsafe_allow_html=True)

class AdvancedStudyMate:
    """Advanced StudyMate with all requested features"""
    
    def __init__(self):
        self.initialize_session_state()
        self.load_models()
    
    def initialize_session_state(self):
        """Initialize all session state variables"""
        if 'documents' not in st.session_state:
            st.session_state.documents = []
        if 'processed_chunks' not in st.session_state:
            st.session_state.processed_chunks = []
        if 'faiss_index' not in st.session_state:
            st.session_state.faiss_index = None
        if 'embeddings_model' not in st.session_state:
            st.session_state.embeddings_model = None
        if 'qa_history' not in st.session_state:
            st.session_state.qa_history = []
        if 'session_start' not in st.session_state:
            st.session_state.session_start = datetime.now()
        if 'processing_status' not in st.session_state:
            st.session_state.processing_status = "Ready"
    
    @st.cache_resource
    def load_models(_self):
        """Load AI models with caching"""
        try:
            # Load embedding model for semantic search
            embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

            # Try to load language model (fallback to demo if not available)
            try:
                tokenizer = AutoTokenizer.from_pretrained("ibm-granite/granite-3.1-8b-instruct")
                model = AutoModelForCausalLM.from_pretrained(
                    "ibm-granite/granite-3.1-8b-instruct",
                    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                    device_map="auto" if torch.cuda.is_available() else None,
                    low_cpu_mem_usage=True
                )
                llm_pipeline = pipeline(
                    "text-generation",
                    model=model,
                    tokenizer=tokenizer,
                    max_new_tokens=1000,
                    temperature=0.1,
                    do_sample=True
                )
                return embedding_model, llm_pipeline, True
            except:
                return embedding_model, None, False
        except Exception as e:
            return None, None, False
    
    def load_models(self):
        """Initialize AI models"""
        with st.spinner("🧠 Initializing AI capabilities..."):
            self.embedding_model, self.llm_pipeline, self.llm_available = self.load_models()
            st.session_state.embeddings_model = self.embedding_model
    
    def extract_text_from_pdf(self, pdf_file) -> Tuple[str, Dict]:
        """Extract text from PDF with metadata preservation"""
        try:
            pdf_bytes = pdf_file.read()
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            
            full_text = ""
            metadata = {
                'filename': pdf_file.name,
                'pages': len(doc),
                'size_mb': len(pdf_bytes) / (1024 * 1024),
                'page_texts': []
            }
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text = page.get_text()
                
                # Preserve formatting
                text = self.preserve_formatting(text)
                
                metadata['page_texts'].append({
                    'page': page_num + 1,
                    'text': text,
                    'word_count': len(text.split())
                })
                
                full_text += f"\n\n--- Page {page_num + 1} ---\n\n{text}"
            
            doc.close()
            return full_text, metadata
            
        except Exception as e:
            st.error(f"Error extracting text from {pdf_file.name}: {str(e)}")
            return "", {}
    
    def preserve_formatting(self, text: str) -> str:
        """Preserve important formatting elements"""
        # Clean excessive whitespace but preserve structure
        text = re.sub(r'\n\s*\n\s*\n', '\n\n', text)
        text = re.sub(r' +', ' ', text)
        
        # Preserve bullet points and numbering
        text = re.sub(r'•\s*', '• ', text)
        text = re.sub(r'(\d+)\.\s*', r'\1. ', text)
        
        return text.strip()
    
    def create_smart_chunks(self, text: str, filename: str, chunk_size: int = 500, overlap: int = 100) -> List[Dict]:
        """Create overlapping text chunks with smart boundaries"""
        words = text.split()
        chunks = []
        
        if len(words) <= chunk_size:
            return [{
                'text': text,
                'source': filename,
                'chunk_id': f"{filename}_chunk_0",
                'word_count': len(words),
                'start_word': 0,
                'end_word': len(words)
            }]
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk_words = words[i:i + chunk_size]
            chunk_text = ' '.join(chunk_words)
            
            # Try to end at sentence boundaries
            if i + chunk_size < len(words):
                sentences = chunk_text.split('.')
                if len(sentences) > 1:
                    chunk_text = '.'.join(sentences[:-1]) + '.'
            
            chunks.append({
                'text': chunk_text,
                'source': filename,
                'chunk_id': f"{filename}_chunk_{len(chunks)}",
                'word_count': len(chunk_words),
                'start_word': i,
                'end_word': i + len(chunk_words)
            })
            
            if i + chunk_size >= len(words):
                break
        
        return chunks
    
    def build_faiss_index(self, chunks: List[Dict]) -> bool:
        """Build FAISS index for semantic search"""
        if not chunks or not self.embedding_model:
            return False
        
        try:
            texts = [chunk['text'] for chunk in chunks]
            
            with st.spinner("🔍 Building semantic search index..."):
                embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
            
            # Create FAISS index
            dimension = embeddings.shape[1]
            index = faiss.IndexFlatIP(dimension)
            
            # Normalize for cosine similarity
            faiss.normalize_L2(embeddings)
            index.add(embeddings.astype('float32'))
            
            st.session_state.faiss_index = index
            st.session_state.processed_chunks = chunks
            
            return True
            
        except Exception as e:
            st.error(f"Error building search index: {str(e)}")
            return False
    
    def semantic_search(self, query: str, k: int = 5) -> List[Dict]:
        """Perform semantic search using FAISS"""
        if not st.session_state.faiss_index or not self.embedding_model:
            return []
        
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode([query])
            faiss.normalize_L2(query_embedding)
            
            # Search
            scores, indices = st.session_state.faiss_index.search(
                query_embedding.astype('float32'), k
            )
            
            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx < len(st.session_state.processed_chunks):
                    chunk = st.session_state.processed_chunks[idx].copy()
                    chunk['similarity_score'] = float(score)
                    results.append(chunk)
            
            return results
            
        except Exception as e:
            st.error(f"Error in semantic search: {str(e)}")
            return []
    
    def generate_answer(self, question: str, context_chunks: List[Dict]) -> Dict:
        """Generate answer using LLM with context"""
        if not context_chunks:
            return {
                'answer': "I couldn't find relevant information in your uploaded documents to answer this question.",
                'sources': [],
                'confidence': 0.0
            }
        
        # Build context
        context_text = ""
        sources = []
        
        for i, chunk in enumerate(context_chunks, 1):
            context_text += f"\n[Source {i}: {chunk['source']}]\n{chunk['text']}\n"
            sources.append({
                'filename': chunk['source'],
                'text': chunk['text'][:200] + "..." if len(chunk['text']) > 200 else chunk['text'],
                'similarity': chunk['similarity_score']
            })
        
        # Create prompt
        prompt = f"""Based on the following academic content, answer the question accurately and comprehensively.

CONTEXT:
{context_text}

QUESTION: {question}

INSTRUCTIONS:
- Provide a detailed, academic-level answer
- Base your response strictly on the provided context
- If the context doesn't contain enough information, clearly state this
- Include specific references to the sources when relevant
- Use clear, educational language

ANSWER:"""
        
        # Generate answer
        if self.llm_available and self.llm_pipeline:
            try:
                response = self.llm_pipeline(
                    prompt,
                    max_new_tokens=800,
                    temperature=0.1,
                    do_sample=True,
                    return_full_text=False
                )
                answer = response[0]['generated_text'].strip()
            except Exception as e:
                answer = f"Error generating answer: {str(e)}"
        else:
            # Fallback demo answer
            answer = f"""Based on the uploaded documents, here's what I found regarding your question: "{question}"

The relevant content from your PDFs suggests several key points:

1. **Main Concept**: The documents contain information related to your query, though a full AI analysis would provide more detailed insights.

2. **Context Analysis**: The semantic search found {len(context_chunks)} relevant sections across your uploaded materials.

3. **Source References**: Information was found in {len(set(chunk['source'] for chunk in context_chunks))} different documents.

*Note: This is a demo response. The full version with IBM Granite would provide detailed, contextual answers based on your specific document content.*"""
        
        return {
            'answer': answer,
            'sources': sources,
            'confidence': sum(chunk['similarity_score'] for chunk in context_chunks) / len(context_chunks)
        }
    
    def display_header(self):
        """Display main header"""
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
            color = "#4caf50" if st.session_state.faiss_index else "#ff9800"
            st.markdown("""
            <div class="status-card" style="border-top-color: {}">
                <h3>📊 System Status</h3>
                <h2>{}</h2>
            </div>
            """.format(color, status), unsafe_allow_html=True)
    
    def display_sidebar(self):
        """Display enhanced sidebar"""
        with st.sidebar:
            st.markdown("""
            <div class="sidebar-section">
                <h2>🎛️ Control Panel</h2>
            </div>
            """, unsafe_allow_html=True)

            # AI Status
            st.markdown("""
            <div class="sidebar-section">
                <h3>🧠 AI Assistant</h3>
            </div>
            """, unsafe_allow_html=True)

            if self.embedding_model:
                st.success("✅ Semantic Search Ready")

            if self.llm_available:
                st.success("✅ Advanced AI Responses")
            else:
                st.info("ℹ️ Demo Mode Active")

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

                if st.button("🚀 Analyze Documents", type="primary", use_container_width=True):
                    self.process_documents(uploaded_files)
            
            # Document management
            if st.session_state.documents:
                st.markdown("""
                <div class="sidebar-section">
                    <h3>📚 Study Materials</h3>
                </div>
                """, unsafe_allow_html=True)

                for doc in st.session_state.documents:
                    with st.expander(f"📄 {doc['filename']}", expanded=False):
                        st.write(f"**📄 Pages:** {doc['pages']}")
                        st.write(f"**📊 Size:** {doc['size_mb']:.1f} MB")
                        st.write(f"**📝 Words:** {sum(p['word_count'] for p in doc['page_texts']):,}")

            st.markdown("---")

            # Study modes
            st.markdown("""
            <div class="sidebar-section">
                <h3>📚 Study Modes</h3>
            </div>
            """, unsafe_allow_html=True)

            study_mode = st.selectbox(
                "Choose your study approach:",
                ["🎯 Concept Clarification", "🎤 Exam Preparation", "🔬 Research Analysis"],
                help="Select the type of study assistance you need"
            )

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

                col1, col2 = st.columns(2)
                with col1:
                    if st.button("📥 Export", use_container_width=True):
                        self.export_session()

                with col2:
                    if st.button("🗑️ Clear", use_container_width=True):
                        self.clear_session()
    
    def process_documents(self, uploaded_files):
        """Process uploaded PDF documents"""
        st.session_state.processing_status = "Processing"
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        all_chunks = []
        processed_docs = []
        
        for i, file in enumerate(uploaded_files):
            status_text.text(f"Processing {file.name}...")
            progress_bar.progress((i + 1) / len(uploaded_files))
            
            # Extract text
            text, metadata = self.extract_text_from_pdf(file)
            
            if text:
                # Create chunks
                chunks = self.create_smart_chunks(text, file.name)
                all_chunks.extend(chunks)
                processed_docs.append(metadata)
        
        if all_chunks:
            status_text.text("Building search index...")
            
            # Build FAISS index
            if self.build_faiss_index(all_chunks):
                st.session_state.documents = processed_docs
                st.session_state.processing_status = "Ready"
                
                st.success(f"""
                ✅ Successfully processed {len(uploaded_files)} documents!
                - **Total chunks:** {len(all_chunks)}
                - **Total words:** {sum(chunk['word_count'] for chunk in all_chunks):,}
                - **Search index:** Ready for questions
                """)
            else:
                st.error("Failed to build search index")
        else:
            st.error("No text could be extracted from the uploaded files")
        
        progress_bar.empty()
        status_text.empty()
    
    def display_chat_interface(self):
        """Display conversational Q&A interface"""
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
                    <h3>💬 Conversational Q&A</h3>
                    <p>Ask questions in plain English and get contextual answers from your documents</p>
                    <ul>
                        <li>Natural language questions</li>
                        <li>Context-based responses</li>
                        <li>Source transparency</li>
                        <li>Multi-document support</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown("""
                <div class="feature-card">
                    <h3>🔍 Smart Document Analysis</h3>
                    <p>Advanced text processing and semantic search capabilities</p>
                    <ul>
                        <li>Fast PDF extraction</li>
                        <li>Smart text chunking</li>
                        <li>Semantic search</li>
                        <li>Cross-document reasoning</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)

            with col3:
                st.markdown("""
                <div class="feature-card">
                    <h3>🎓 Study-Focused Features</h3>
                    <p>Tools designed specifically for academic learning</p>
                    <ul>
                        <li>Session history</li>
                        <li>Export capabilities</li>
                        <li>Study mode selection</li>
                        <li>Real-time feedback</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)

            st.info("👆 Upload your PDF documents in the sidebar to get started with AI-powered studying!")
            return

        # Question input interface
        st.markdown("""
        <div class="feature-card">
            <h2>💬 Ask Your Study Questions</h2>
            <p>Type any question about your uploaded documents in plain English</p>
        </div>
        """, unsafe_allow_html=True)

        question = st.text_area(
            "🤔 What would you like to learn?",
            placeholder="Example: What are the main concepts in chapter 3? How does X relate to Y? Explain the theory of...",
            height=120,
            help="Ask any question about your study materials. The AI will find relevant information and provide detailed answers."
        )

        col1, col2, col3 = st.columns([2, 1, 2])
        with col2:
            ask_button = st.button("🚀 Get Answer", type="primary", use_container_width=True)

        if ask_button and question:
            self.handle_question(question)

        # Display conversation history
        if st.session_state.qa_history:
            st.markdown("""
            <div class="feature-card">
                <h2>📜 Study Session History</h2>
                <p>Review your questions and answers from this session</p>
            </div>
            """, unsafe_allow_html=True)

            for i, qa in enumerate(reversed(st.session_state.qa_history)):
                self.display_qa_pair(qa, len(st.session_state.qa_history) - i)
    
    def handle_question(self, question: str):
        """Handle user question with full pipeline"""
        with st.spinner("🔍 Searching through your documents..."):
            # Semantic search
            relevant_chunks = self.semantic_search(question, k=5)
        
        if relevant_chunks:
            with st.spinner("🧠 Generating answer..."):
                # Generate answer
                result = self.generate_answer(question, relevant_chunks)
            
            # Add to history
            qa_entry = {
                'timestamp': datetime.now().isoformat(),
                'question': question,
                'answer': result['answer'],
                'sources': result['sources'],
                'confidence': result['confidence']
            }
            
            st.session_state.qa_history.append(qa_entry)
            
            # Display immediately
            self.display_qa_pair(qa_entry, len(st.session_state.qa_history))
        else:
            st.warning("No relevant content found in your documents for this question.")
    
    def display_qa_pair(self, qa: Dict, number: int):
        """Display a question-answer pair with sources"""
        with st.container():
            # Question
            st.markdown(f"""
            <div class="chat-message">
                <h4>🤔 Question {number}</h4>
                <p><strong>{qa['question']}</strong></p>
                <small>🕒 {datetime.fromisoformat(qa['timestamp']).strftime('%H:%M:%S')}</small>
            </div>
            """, unsafe_allow_html=True)

            # Answer
            st.markdown(f"""
            <div class="ai-response">
                <h4>🤖 AI Response</h4>
                <p>{qa['answer']}</p>
            </div>
            """, unsafe_allow_html=True)

            # Sources
            if qa.get('sources'):
                with st.expander(f"📚 View Source References ({len(qa['sources'])} found)", expanded=False):
                    for i, source in enumerate(qa['sources'], 1):
                        st.markdown(f"""
                        <div class="source-reference">
                            <h5>📄 Source {i}: {source['filename']}</h5>
                            <p><strong>Relevance Score:</strong> {source['similarity']:.1%}</p>
                            <p><em>"{source['text']}"</em></p>
                        </div>
                        """, unsafe_allow_html=True)

            st.markdown("---")
    
    def export_session(self):
        """Export Q&A session"""
        if not st.session_state.qa_history:
            st.warning("No session history to export.")
            return
        
        # Create export content
        export_data = {
            'session_info': {
                'start_time': st.session_state.session_start.isoformat(),
                'export_time': datetime.now().isoformat(),
                'total_questions': len(st.session_state.qa_history),
                'documents': [doc['filename'] for doc in st.session_state.documents]
            },
            'qa_history': st.session_state.qa_history
        }
        
        # Text format
        text_export = f"""StudyMate - Academic Q&A Session Export
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Documents: {', '.join(doc['filename'] for doc in st.session_state.documents)}
Total Questions: {len(st.session_state.qa_history)}

{'='*60}

"""
        
        for i, qa in enumerate(st.session_state.qa_history, 1):
            text_export += f"""Question {i}:
Time: {datetime.fromisoformat(qa['timestamp']).strftime('%Y-%m-%d %H:%M:%S')}
Q: {qa['question']}

A: {qa['answer']}

Sources: {len(qa.get('sources', []))} references
Confidence: {qa.get('confidence', 0):.3f}

{'-'*40}

"""
        
        # Download buttons
        col1, col2 = st.columns(2)
        
        with col1:
            st.download_button(
                label="📄 Download as Text",
                data=text_export,
                file_name=f"studymate_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )
        
        with col2:
            st.download_button(
                label="📊 Download as JSON",
                data=json.dumps(export_data, indent=2),
                file_name=f"studymate_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
    
    def clear_session(self):
        """Clear current session"""
        st.session_state.qa_history = []
        st.session_state.documents = []
        st.session_state.processed_chunks = []
        st.session_state.faiss_index = None
        st.session_state.session_start = datetime.now()
        st.success("Session cleared successfully!")
        st.rerun()
    
    def run(self):
        """Main application runner"""
        self.display_header()
        self.display_sidebar()
        self.display_chat_interface()
        
        # Footer
        st.markdown("---")
        st.markdown("""
        <div style="text-align: center; padding: 2rem; background: #f8f9fa; border-radius: 10px; margin-top: 2rem;">
            <h3>🧠 StudyMate - AI Academic Assistant</h3>
            <p>Transforming academic study through intelligent document analysis</p>
            <p><em>Built for students, researchers, and lifelong learners 🎓</em></p>
        </div>
        """, unsafe_allow_html=True)

# Run the application
if __name__ == "__main__":
    app = AdvancedStudyMate()
    app.run()
