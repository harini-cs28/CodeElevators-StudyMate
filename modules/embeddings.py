"""
Embedding & Vector Indexing Module for StudyMate.
Handles text embedding generation and FAISS vector search.
"""

import streamlit as st
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Tuple, Optional
import pickle
import os
from config import Config


class EmbeddingManager:
    """Manages text embeddings and vector search using SentenceTransformers and FAISS."""
    
    def __init__(self):
        self.model_name = Config.EMBEDDING_MODEL
        self.model = None
        self.index = None
        self.chunks = []
        self.chunk_metadata = {}
        
    @st.cache_resource
    def load_embedding_model(_self):
        """
        Load the SentenceTransformer model.
        Uses Streamlit caching to avoid reloading.
        """
        try:
            model = SentenceTransformer(_self.model_name)
            return model
        except Exception as e:
            st.error(f"Error loading embedding model: {str(e)}")
            return None
    
    def initialize_model(self):
        """Initialize the embedding model."""
        if self.model is None:
            with st.spinner("Loading embedding model..."):
                self.model = self.load_embedding_model()
                
        if self.model is None:
            st.error("Failed to load embedding model. Please check your internet connection.")
            return False
        return True
    
    def generate_embeddings(self, texts: List[str]) -> np.ndarray:
        """
        Generate embeddings for a list of texts.
        
        Args:
            texts: List of text strings to embed
            
        Returns:
            NumPy array of embeddings
        """
        if not self.initialize_model():
            return np.array([])
        
        try:
            with st.spinner(f"Generating embeddings for {len(texts)} text chunks..."):
                embeddings = self.model.encode(texts, show_progress_bar=True)
            return embeddings
        except Exception as e:
            st.error(f"Error generating embeddings: {str(e)}")
            return np.array([])
    
    def build_faiss_index(self, chunks: List[Dict]) -> bool:
        """
        Build FAISS index from text chunks.
        
        Args:
            chunks: List of text chunks with metadata
            
        Returns:
            True if successful, False otherwise
        """
        if not chunks:
            st.warning("No chunks provided for indexing.")
            return False
        
        # Extract texts for embedding
        texts = [chunk['text'] for chunk in chunks]
        
        # Generate embeddings
        embeddings = self.generate_embeddings(texts)
        
        if embeddings.size == 0:
            return False
        
        # Build FAISS index
        try:
            dimension = embeddings.shape[1]
            
            # Use IndexFlatIP for cosine similarity (after normalization)
            self.index = faiss.IndexFlatIP(dimension)
            
            # Normalize embeddings for cosine similarity
            faiss.normalize_L2(embeddings)
            
            # Add embeddings to index
            self.index.add(embeddings.astype('float32'))
            
            # Store chunks and metadata
            self.chunks = chunks
            self.chunk_metadata = {i: chunk for i, chunk in enumerate(chunks)}
            
            st.success(f"Successfully built FAISS index with {len(chunks)} chunks.")
            return True
            
        except Exception as e:
            st.error(f"Error building FAISS index: {str(e)}")
            return False
    
    def search_similar_chunks(self, query: str, k: int = None) -> List[Dict]:
        """
        Search for similar chunks using the query.
        
        Args:
            query: Search query string
            k: Number of similar chunks to retrieve
            
        Returns:
            List of similar chunks with scores
        """
        if k is None:
            k = Config.MAX_CHUNKS_RETRIEVED
            
        if self.index is None or not self.chunks:
            st.warning("No index available. Please upload and process documents first.")
            return []
        
        if not self.initialize_model():
            return []
        
        try:
            # Generate query embedding
            query_embedding = self.model.encode([query])
            
            # Normalize for cosine similarity
            faiss.normalize_L2(query_embedding)
            
            # Search in FAISS index
            scores, indices = self.index.search(query_embedding.astype('float32'), k)
            
            # Prepare results
            results = []
            for i, (score, idx) in enumerate(zip(scores[0], indices[0])):
                if idx < len(self.chunks):  # Valid index
                    chunk = self.chunks[idx].copy()
                    chunk['similarity_score'] = float(score)
                    chunk['rank'] = i + 1
                    results.append(chunk)
            
            return results
            
        except Exception as e:
            st.error(f"Error searching similar chunks: {str(e)}")
            return []
    
    def get_index_stats(self) -> Dict:
        """
        Get statistics about the current index.
        
        Returns:
            Dictionary with index statistics
        """
        if self.index is None:
            return {'status': 'No index available'}
        
        return {
            'status': 'Index ready',
            'total_chunks': self.index.ntotal,
            'dimension': self.index.d,
            'index_type': type(self.index).__name__,
            'chunks_loaded': len(self.chunks)
        }
    
    def save_index(self, filepath: str) -> bool:
        """
        Save the FAISS index and metadata to disk.
        
        Args:
            filepath: Path to save the index
            
        Returns:
            True if successful, False otherwise
        """
        if self.index is None:
            st.warning("No index to save.")
            return False
        
        try:
            # Save FAISS index
            faiss.write_index(self.index, f"{filepath}.faiss")
            
            # Save metadata
            with open(f"{filepath}_metadata.pkl", 'wb') as f:
                pickle.dump({
                    'chunks': self.chunks,
                    'chunk_metadata': self.chunk_metadata,
                    'model_name': self.model_name
                }, f)
            
            return True
            
        except Exception as e:
            st.error(f"Error saving index: {str(e)}")
            return False
    
    def load_index(self, filepath: str) -> bool:
        """
        Load a previously saved FAISS index and metadata.
        
        Args:
            filepath: Path to the saved index
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Check if files exist
            if not (os.path.exists(f"{filepath}.faiss") and 
                   os.path.exists(f"{filepath}_metadata.pkl")):
                return False
            
            # Load FAISS index
            self.index = faiss.read_index(f"{filepath}.faiss")
            
            # Load metadata
            with open(f"{filepath}_metadata.pkl", 'rb') as f:
                data = pickle.load(f)
                self.chunks = data['chunks']
                self.chunk_metadata = data['chunk_metadata']
                
                # Check if model matches
                if data.get('model_name') != self.model_name:
                    st.warning("Loaded index was created with a different model.")
            
            return True
            
        except Exception as e:
            st.error(f"Error loading index: {str(e)}")
            return False
    
    def clear_index(self):
        """Clear the current index and reset state."""
        self.index = None
        self.chunks = []
        self.chunk_metadata = {}
        st.info("Index cleared successfully.")
