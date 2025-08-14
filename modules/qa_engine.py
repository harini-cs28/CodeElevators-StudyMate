"""
Question Answering Module for StudyMate.
Handles retrieval of relevant chunks and answer generation using IBM Watsonx.
"""

import streamlit as st
from typing import List, Dict, Optional
from ibm_watsonx_ai.foundation_models import Model
from ibm_watsonx_ai.credentials import Credentials
from config import Config


class QAEngine:
    """Handles question answering using retrieval and IBM Watsonx LLM."""
    
    def __init__(self):
        self.model = None
        self.credentials = None
        self.initialize_watsonx()
    
    def initialize_watsonx(self):
        """Initialize IBM Watsonx model and credentials."""
        try:
            if not Config.validate_config():
                missing_vars = Config.get_missing_vars()
                st.error(f"Missing required environment variables: {', '.join(missing_vars)}")
                st.info("Please check your .env file and ensure all IBM Watsonx credentials are set.")
                return False
            
            # Set up credentials
            self.credentials = Credentials(
                url=Config.IBM_URL,
                api_key=Config.IBM_API_KEY
            )
            
            # Initialize model
            self.model = Model(
                model_id=Config.LLM_MODEL,
                credentials=self.credentials,
                project_id=Config.IBM_PROJECT_ID,
                params={
                    "decoding_method": "greedy",
                    "max_new_tokens": 1000,
                    "temperature": 0.1,
                    "repetition_penalty": 1.1
                }
            )
            
            return True
            
        except Exception as e:
            st.error(f"Error initializing Watsonx: {str(e)}")
            return False
    
    def create_prompt(self, question: str, context_chunks: List[Dict], mode: str = "concept") -> str:
        """
        Create a prompt for the LLM based on question and retrieved context.
        
        Args:
            question: User's question
            context_chunks: Retrieved relevant text chunks
            mode: Study mode (concept, viva, research)
            
        Returns:
            Formatted prompt string
        """
        # Build context from chunks
        context_text = ""
        sources = []
        
        for i, chunk in enumerate(context_chunks, 1):
            context_text += f"\n[Source {i}: {chunk['source']}]\n{chunk['text']}\n"
            sources.append(chunk['source'])
        
        # Mode-specific instructions
        mode_instructions = {
            "concept": "Provide a clear, educational explanation that helps with understanding the concept.",
            "viva": "Provide a comprehensive answer suitable for oral examination preparation. Include key points and potential follow-up topics.",
            "research": "Provide a detailed, analytical response that synthesizes information from multiple sources when available."
        }
        
        instruction = mode_instructions.get(mode, mode_instructions["concept"])
        
        prompt = f"""You are StudyMate, an AI academic assistant. Your task is to answer questions based on the provided academic content.

CONTEXT FROM UPLOADED DOCUMENTS:
{context_text}

QUESTION: {question}

INSTRUCTIONS:
- {instruction}
- Base your answer primarily on the provided context
- If the context doesn't contain enough information, clearly state this limitation
- Cite sources when referencing specific information
- Keep your answer focused and relevant to the question
- Use clear, academic language appropriate for students

ANSWER:"""

        return prompt
    
    def generate_answer(self, prompt: str) -> Optional[str]:
        """
        Generate answer using IBM Watsonx model.
        
        Args:
            prompt: Formatted prompt for the LLM
            
        Returns:
            Generated answer or None if error
        """
        if self.model is None:
            st.error("Watsonx model not initialized. Please check your configuration.")
            return None
        
        try:
            with st.spinner("Generating answer..."):
                response = self.model.generate_text(prompt=prompt)
                return response.strip()
                
        except Exception as e:
            st.error(f"Error generating answer: {str(e)}")
            return None
    
    def answer_question(self, question: str, context_chunks: List[Dict], mode: str = "concept") -> Dict:
        """
        Complete question answering pipeline.
        
        Args:
            question: User's question
            context_chunks: Retrieved relevant chunks
            mode: Study mode
            
        Returns:
            Dictionary with answer and metadata
        """
        if not context_chunks:
            return {
                'answer': "I couldn't find relevant information in the uploaded documents to answer your question. Please try rephrasing your question or upload more relevant documents.",
                'sources': [],
                'context_used': [],
                'status': 'no_context'
            }
        
        # Create prompt
        prompt = self.create_prompt(question, context_chunks, mode)
        
        # Generate answer
        answer = self.generate_answer(prompt)
        
        if answer is None:
            return {
                'answer': "I encountered an error while generating the answer. Please try again.",
                'sources': [],
                'context_used': [],
                'status': 'error'
            }
        
        # Extract sources and prepare response
        sources = list(set([chunk['source'] for chunk in context_chunks]))
        
        return {
            'answer': answer,
            'sources': sources,
            'context_used': context_chunks,
            'status': 'success',
            'mode': mode,
            'question': question
        }
    
    def format_answer_display(self, qa_result: Dict) -> None:
        """
        Display the answer in Streamlit with proper formatting.
        
        Args:
            qa_result: Result dictionary from answer_question
        """
        if qa_result['status'] == 'success':
            # Display answer
            st.markdown("### 📝 Answer")
            st.markdown(qa_result['answer'])
            
            # Display sources
            if qa_result['sources']:
                st.markdown("### 📚 Sources")
                for i, source in enumerate(qa_result['sources'], 1):
                    st.markdown(f"**{i}.** {source}")
            
            # Display context chunks in expander
            if qa_result['context_used']:
                with st.expander("🔍 View Retrieved Context", expanded=False):
                    for i, chunk in enumerate(qa_result['context_used'], 1):
                        st.markdown(f"**Chunk {i} from {chunk['source']}** (Similarity: {chunk.get('similarity_score', 0):.3f})")
                        st.text(chunk['text'][:500] + "..." if len(chunk['text']) > 500 else chunk['text'])
                        st.markdown("---")
        
        elif qa_result['status'] == 'no_context':
            st.warning(qa_result['answer'])
            
        else:
            st.error(qa_result['answer'])
    
    def validate_question(self, question: str) -> bool:
        """
        Validate if the question is appropriate and not empty.
        
        Args:
            question: User's question
            
        Returns:
            True if valid, False otherwise
        """
        if not question or not question.strip():
            st.warning("Please enter a question.")
            return False
        
        if len(question.strip()) < 3:
            st.warning("Please enter a more detailed question.")
            return False
        
        return True
