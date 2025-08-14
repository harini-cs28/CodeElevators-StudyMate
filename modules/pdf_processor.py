"""
PDF Upload & Preprocessing Module for StudyMate.
Handles PDF upload, text extraction, and text chunking.
"""

import fitz  # PyMuPDF
import streamlit as st
from typing import List, Dict, Tuple
import re
from config import Config


class PDFProcessor:
    """Handles PDF processing operations including upload, extraction, and chunking."""
    
    def __init__(self):
        self.chunk_size = Config.CHUNK_SIZE
        self.chunk_overlap = Config.CHUNK_OVERLAP
    
    def upload_pdfs(self) -> List[Dict]:
        """
        Handle PDF file uploads through Streamlit interface.
        
        Returns:
            List of dictionaries containing file info and content
        """
        uploaded_files = st.file_uploader(
            "Upload PDF files",
            type=['pdf'],
            accept_multiple_files=True,
            help="Upload one or more PDF files to analyze"
        )
        
        processed_files = []
        
        if uploaded_files:
            for uploaded_file in uploaded_files:
                try:
                    # Extract text from PDF
                    text_content = self.extract_text_from_pdf(uploaded_file)
                    
                    if text_content.strip():
                        processed_files.append({
                            'filename': uploaded_file.name,
                            'size': uploaded_file.size,
                            'content': text_content,
                            'status': 'success'
                        })
                    else:
                        processed_files.append({
                            'filename': uploaded_file.name,
                            'size': uploaded_file.size,
                            'content': '',
                            'status': 'empty'
                        })
                        
                except Exception as e:
                    processed_files.append({
                        'filename': uploaded_file.name,
                        'size': uploaded_file.size,
                        'content': '',
                        'status': 'error',
                        'error': str(e)
                    })
        
        return processed_files
    
    def extract_text_from_pdf(self, pdf_file) -> str:
        """
        Extract text from a PDF file using PyMuPDF.
        
        Args:
            pdf_file: Uploaded PDF file object
            
        Returns:
            Extracted text content
        """
        try:
            # Read PDF content
            pdf_bytes = pdf_file.read()
            
            # Open PDF with PyMuPDF
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            
            text_content = ""
            
            # Extract text from each page
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text = page.get_text()
                
                # Clean and format text
                cleaned_text = self.clean_text(text)
                text_content += f"\n\n--- Page {page_num + 1} ---\n\n{cleaned_text}"
            
            doc.close()
            return text_content.strip()
            
        except Exception as e:
            st.error(f"Error extracting text from PDF: {str(e)}")
            return ""
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize extracted text.
        
        Args:
            text: Raw text from PDF
            
        Returns:
            Cleaned text
        """
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters that might interfere
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)\[\]\{\}\"\'\/]', '', text)
        
        # Normalize line breaks
        text = re.sub(r'\n+', '\n', text)
        
        return text.strip()
    
    def chunk_text(self, text: str, filename: str) -> List[Dict]:
        """
        Split text into overlapping chunks for better retrieval.
        
        Args:
            text: Text content to chunk
            filename: Source filename for reference
            
        Returns:
            List of text chunks with metadata
        """
        # Split text into words
        words = text.split()
        
        if len(words) <= self.chunk_size:
            # If text is smaller than chunk size, return as single chunk
            return [{
                'text': text,
                'source': filename,
                'chunk_id': f"{filename}_chunk_0",
                'word_count': len(words)
            }]
        
        chunks = []
        chunk_id = 0
        
        for i in range(0, len(words), self.chunk_size - self.chunk_overlap):
            # Get chunk words
            chunk_words = words[i:i + self.chunk_size]
            chunk_text = ' '.join(chunk_words)
            
            chunks.append({
                'text': chunk_text,
                'source': filename,
                'chunk_id': f"{filename}_chunk_{chunk_id}",
                'word_count': len(chunk_words),
                'start_word': i,
                'end_word': i + len(chunk_words)
            })
            
            chunk_id += 1
            
            # Break if we've reached the end
            if i + self.chunk_size >= len(words):
                break
        
        return chunks
    
    def process_uploaded_files(self, uploaded_files: List[Dict]) -> Tuple[List[Dict], Dict]:
        """
        Process all uploaded files and create chunks.
        
        Args:
            uploaded_files: List of processed file dictionaries
            
        Returns:
            Tuple of (all_chunks, processing_stats)
        """
        all_chunks = []
        stats = {
            'total_files': len(uploaded_files),
            'successful_files': 0,
            'total_chunks': 0,
            'total_words': 0,
            'failed_files': []
        }
        
        for file_info in uploaded_files:
            if file_info['status'] == 'success' and file_info['content']:
                # Create chunks for this file
                chunks = self.chunk_text(file_info['content'], file_info['filename'])
                all_chunks.extend(chunks)
                
                stats['successful_files'] += 1
                stats['total_chunks'] += len(chunks)
                stats['total_words'] += sum(chunk['word_count'] for chunk in chunks)
                
            else:
                stats['failed_files'].append({
                    'filename': file_info['filename'],
                    'reason': file_info.get('error', 'No content extracted')
                })
        
        return all_chunks, stats
