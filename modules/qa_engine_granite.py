"""
Question Answering Module for StudyMate using IBM Granite models from HuggingFace.
Handles retrieval of relevant chunks and answer generation using IBM Granite models.
"""

import streamlit as st
import torch
from typing import List, Dict, Optional
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
from config import Config
import os


class GraniteQAEngine:
    """Handles question answering using retrieval and IBM Granite models from HuggingFace."""
    
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.pipeline = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model_name = Config.LLM_MODEL
        self.initialize_granite_model()
    
    @st.cache_resource
    def load_granite_model(_self):
        """
        Load IBM Granite model from HuggingFace.
        Uses Streamlit caching to avoid reloading.
        """
        try:
            # Set HuggingFace token if provided
            hf_token = os.getenv("HUGGINGFACE_TOKEN")
            
            st.info(f"Loading IBM Granite model: {_self.model_name}")
            
            # Load tokenizer
            tokenizer = AutoTokenizer.from_pretrained(
                _self.model_name,
                token=hf_token,
                trust_remote_code=True
            )
            
            # Load model with appropriate settings
            model = AutoModelForCausalLM.from_pretrained(
                _self.model_name,
                token=hf_token,
                torch_dtype=torch.float16 if _self.device == "cuda" else torch.float32,
                device_map="auto" if _self.device == "cuda" else None,
                trust_remote_code=True,
                low_cpu_mem_usage=True
            )
            
            # Create text generation pipeline
            text_pipeline = pipeline(
                "text-generation",
                model=model,
                tokenizer=tokenizer,
                device_map="auto" if _self.device == "cuda" else None,
                torch_dtype=torch.float16 if _self.device == "cuda" else torch.float32,
                max_new_tokens=1000,
                temperature=0.1,
                do_sample=True,
                pad_token_id=tokenizer.eos_token_id
            )
            
            return model, tokenizer, text_pipeline
            
        except Exception as e:
            st.error(f"Error loading Granite model: {str(e)}")
            st.info("Falling back to a smaller model or demo mode...")
            return None, None, None
    
    def initialize_granite_model(self):
        """Initialize the IBM Granite model."""
        try:
            with st.spinner(f"Loading IBM Granite model ({self.model_name})..."):
                self.model, self.tokenizer, self.pipeline = self.load_granite_model()
                
            if self.pipeline is not None:
                st.success(f"✅ IBM Granite model loaded successfully on {self.device}")
            else:
                st.warning("⚠️ Could not load Granite model. Using demo mode.")
                
        except Exception as e:
            st.error(f"Error initializing Granite model: {str(e)}")
            self.model = None
            self.tokenizer = None
            self.pipeline = None
    
    def create_granite_prompt(self, question: str, context_chunks: List[Dict], mode: str = "concept") -> str:
        """
        Create a prompt optimized for IBM Granite models.
        
        Args:
            question: User's question
            context_chunks: Retrieved relevant text chunks
            mode: Study mode (concept, viva, research)
            
        Returns:
            Formatted prompt string for Granite
        """
        # Build context from chunks
        context_text = ""
        sources = []
        
        for i, chunk in enumerate(context_chunks, 1):
            context_text += f"\n[Document {i}: {chunk['source']}]\n{chunk['text']}\n"
            sources.append(chunk['source'])
        
        # Mode-specific instructions
        mode_instructions = {
            "concept": "Provide a clear, educational explanation that helps with understanding the concept. Use simple language and examples when helpful.",
            "viva": "Provide a comprehensive answer suitable for oral examination preparation. Include key points, definitions, and potential follow-up topics.",
            "research": "Provide a detailed, analytical response that synthesizes information from multiple sources. Compare different perspectives when available."
        }
        
        instruction = mode_instructions.get(mode, mode_instructions["concept"])
        
        # Granite-optimized prompt format
        prompt = f"""<|system|>
You are StudyMate, an AI academic assistant specialized in helping students learn from their study materials. You provide accurate, well-structured answers based on the provided context.

<|user|>
Context from uploaded documents:
{context_text}

Question: {question}

Instructions: {instruction}

Please provide a helpful answer based on the context above. If the context doesn't contain enough information, clearly state this limitation. Cite sources when referencing specific information.

<|assistant|>
"""
        
        return prompt
    
    def generate_granite_answer(self, prompt: str) -> Optional[str]:
        """
        Generate answer using IBM Granite model.
        
        Args:
            prompt: Formatted prompt for the model
            
        Returns:
            Generated answer or None if error
        """
        if self.pipeline is None:
            return self._generate_demo_answer(prompt)
        
        try:
            with st.spinner("Generating answer with IBM Granite..."):
                # Generate response
                response = self.pipeline(
                    prompt,
                    max_new_tokens=800,
                    temperature=0.1,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id,
                    eos_token_id=self.tokenizer.eos_token_id,
                    return_full_text=False
                )
                
                # Extract the generated text
                generated_text = response[0]['generated_text']
                
                # Clean up the response
                answer = self._clean_granite_response(generated_text)
                
                return answer
                
        except Exception as e:
            st.error(f"Error generating answer with Granite: {str(e)}")
            return self._generate_demo_answer(prompt)
    
    def _clean_granite_response(self, response: str) -> str:
        """Clean and format the Granite model response."""
        # Remove any system tokens or artifacts
        response = response.replace("<|assistant|>", "").replace("<|user|>", "").replace("<|system|>", "")
        
        # Remove excessive whitespace
        response = " ".join(response.split())
        
        # Ensure proper formatting
        response = response.strip()
        
        return response
    
    def _generate_demo_answer(self, prompt: str) -> str:
        """Generate a demo answer when the model is not available."""
        return """
        **Demo Response - IBM Granite Model Not Available**
        
        This is a demonstration of how StudyMate would respond using IBM Granite models from HuggingFace. 
        
        In the full version with IBM Granite models loaded:
        
        1. **Advanced Language Understanding**: IBM Granite models provide state-of-the-art comprehension of academic content
        2. **Contextual Responses**: The model analyzes your uploaded documents and generates precise, contextual answers
        3. **Multi-modal Reasoning**: Granite models excel at synthesizing information across multiple sources
        4. **Academic Optimization**: These models are particularly well-suited for educational and research applications
        
        **To enable full IBM Granite functionality:**
        - Install required dependencies: `pip install transformers torch accelerate`
        - Ensure sufficient system resources (8GB+ RAM recommended)
        - The model will be automatically downloaded from HuggingFace on first use
        
        **Current Model**: IBM Granite 3.1 8B Instruct (ibm-granite/granite-3.1-8b-instruct)
        """
    
    def answer_question(self, question: str, context_chunks: List[Dict], mode: str = "concept") -> Dict:
        """
        Complete question answering pipeline using IBM Granite.
        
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
                'status': 'no_context',
                'model': 'IBM Granite (No Context)'
            }
        
        # Create Granite-optimized prompt
        prompt = self.create_granite_prompt(question, context_chunks, mode)
        
        # Generate answer using Granite
        answer = self.generate_granite_answer(prompt)
        
        if answer is None:
            return {
                'answer': "I encountered an error while generating the answer. Please try again.",
                'sources': [],
                'context_used': [],
                'status': 'error',
                'model': 'IBM Granite (Error)'
            }
        
        # Extract sources and prepare response
        sources = list(set([chunk['source'] for chunk in context_chunks]))
        
        return {
            'answer': answer,
            'sources': sources,
            'context_used': context_chunks,
            'status': 'success',
            'mode': mode,
            'question': question,
            'model': f'IBM Granite ({self.model_name})'
        }
    
    def format_answer_display(self, qa_result: Dict) -> None:
        """
        Display the answer in Streamlit with proper formatting.
        
        Args:
            qa_result: Result dictionary from answer_question
        """
        if qa_result['status'] == 'success':
            # Display model info
            st.markdown(f"**🤖 Model:** {qa_result['model']}")
            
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
    
    def get_model_info(self) -> Dict:
        """Get information about the loaded model."""
        return {
            'model_name': self.model_name,
            'device': self.device,
            'loaded': self.pipeline is not None,
            'type': 'IBM Granite from HuggingFace'
        }
