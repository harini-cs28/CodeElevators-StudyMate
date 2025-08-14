"""
Study Modes Module for StudyMate.
Implements different study modes with specialized behaviors.
"""

import streamlit as st
from typing import Dict, List, Optional
from enum import Enum


class StudyMode(Enum):
    """Enumeration of available study modes."""
    CONCEPT = "concept"
    VIVA = "viva"
    RESEARCH = "research"


class StudyModeManager:
    """Manages different study modes and their specific behaviors."""
    
    def __init__(self):
        self.current_mode = StudyMode.CONCEPT
        self.mode_descriptions = {
            StudyMode.CONCEPT: {
                "title": "🎯 Concept Clarification",
                "description": "Get clear explanations of concepts, definitions, and basic understanding",
                "features": [
                    "Simple, clear explanations",
                    "Focus on understanding core concepts",
                    "Educational tone",
                    "Examples and analogies when helpful"
                ],
                "prompt_style": "educational",
                "retrieval_focus": "conceptual"
            },
            StudyMode.VIVA: {
                "title": "🎤 Viva Preparation",
                "description": "Comprehensive answers for oral examination preparation",
                "features": [
                    "Detailed, examination-ready answers",
                    "Key points and follow-up topics",
                    "Structured responses",
                    "Anticipates examiner questions"
                ],
                "prompt_style": "comprehensive",
                "retrieval_focus": "detailed"
            },
            StudyMode.RESEARCH: {
                "title": "🔬 Multi-PDF Research",
                "description": "Synthesize information across multiple documents for research",
                "features": [
                    "Cross-document analysis",
                    "Comparative insights",
                    "Synthesis of multiple sources",
                    "Research-oriented responses"
                ],
                "prompt_style": "analytical",
                "retrieval_focus": "comprehensive"
            }
        }
    
    def display_mode_selector(self) -> StudyMode:
        """
        Display study mode selector in Streamlit sidebar.
        
        Returns:
            Selected study mode
        """
        st.sidebar.markdown("## 📚 Study Mode")
        
        # Create mode options
        mode_options = {}
        for mode in StudyMode:
            info = self.mode_descriptions[mode]
            mode_options[info["title"]] = mode
        
        # Mode selection
        selected_title = st.sidebar.selectbox(
            "Choose your study approach:",
            options=list(mode_options.keys()),
            index=0,
            help="Different modes optimize the AI responses for different study needs"
        )
        
        selected_mode = mode_options[selected_title]
        
        # Display mode description
        mode_info = self.mode_descriptions[selected_mode]
        
        with st.sidebar.expander("ℹ️ About this mode", expanded=False):
            st.markdown(f"**{mode_info['title']}**")
            st.markdown(mode_info['description'])
            st.markdown("**Features:**")
            for feature in mode_info['features']:
                st.markdown(f"• {feature}")
        
        self.current_mode = selected_mode
        return selected_mode
    
    def get_mode_config(self, mode: StudyMode) -> Dict:
        """
        Get configuration for a specific study mode.
        
        Args:
            mode: Study mode to get config for
            
        Returns:
            Configuration dictionary
        """
        base_config = self.mode_descriptions[mode].copy()
        
        # Add mode-specific retrieval parameters
        if mode == StudyMode.CONCEPT:
            base_config.update({
                "max_chunks": 3,
                "similarity_threshold": 0.7,
                "context_window": "focused"
            })
        elif mode == StudyMode.VIVA:
            base_config.update({
                "max_chunks": 5,
                "similarity_threshold": 0.6,
                "context_window": "comprehensive"
            })
        elif mode == StudyMode.RESEARCH:
            base_config.update({
                "max_chunks": 7,
                "similarity_threshold": 0.5,
                "context_window": "extensive"
            })
        
        return base_config
    
    def customize_retrieval(self, mode: StudyMode, base_chunks: List[Dict]) -> List[Dict]:
        """
        Customize chunk retrieval based on study mode.
        
        Args:
            mode: Current study mode
            base_chunks: Retrieved chunks from vector search
            
        Returns:
            Filtered and customized chunks
        """
        config = self.get_mode_config(mode)
        max_chunks = config["max_chunks"]
        threshold = config["similarity_threshold"]
        
        # Filter by similarity threshold
        filtered_chunks = [
            chunk for chunk in base_chunks 
            if chunk.get('similarity_score', 0) >= threshold
        ]
        
        # Limit number of chunks
        filtered_chunks = filtered_chunks[:max_chunks]
        
        # Mode-specific processing
        if mode == StudyMode.RESEARCH:
            # For research mode, try to include chunks from different sources
            filtered_chunks = self._diversify_sources(filtered_chunks)
        
        elif mode == StudyMode.VIVA:
            # For viva mode, prioritize comprehensive coverage
            filtered_chunks = self._prioritize_comprehensive_chunks(filtered_chunks)
        
        return filtered_chunks
    
    def _diversify_sources(self, chunks: List[Dict]) -> List[Dict]:
        """
        Ensure chunks come from diverse sources for research mode.
        
        Args:
            chunks: List of chunks to diversify
            
        Returns:
            Diversified chunk list
        """
        if len(chunks) <= 3:
            return chunks
        
        # Group chunks by source
        source_groups = {}
        for chunk in chunks:
            source = chunk['source']
            if source not in source_groups:
                source_groups[source] = []
            source_groups[source].append(chunk)
        
        # Select chunks to maximize source diversity
        diversified = []
        max_per_source = max(1, len(chunks) // len(source_groups))
        
        for source, source_chunks in source_groups.items():
            # Take top chunks from each source
            diversified.extend(source_chunks[:max_per_source])
        
        # Sort by similarity score and return top chunks
        diversified.sort(key=lambda x: x.get('similarity_score', 0), reverse=True)
        return diversified[:len(chunks)]
    
    def _prioritize_comprehensive_chunks(self, chunks: List[Dict]) -> List[Dict]:
        """
        Prioritize chunks that provide comprehensive information for viva mode.
        
        Args:
            chunks: List of chunks to prioritize
            
        Returns:
            Prioritized chunk list
        """
        # For viva mode, prefer longer chunks with more content
        def chunk_score(chunk):
            similarity = chunk.get('similarity_score', 0)
            length_bonus = min(chunk.get('word_count', 0) / 1000, 0.1)  # Small bonus for longer chunks
            return similarity + length_bonus
        
        chunks.sort(key=chunk_score, reverse=True)
        return chunks
    
    def get_mode_prompt_additions(self, mode: StudyMode) -> str:
        """
        Get additional prompt instructions specific to the study mode.
        
        Args:
            mode: Current study mode
            
        Returns:
            Additional prompt text
        """
        additions = {
            StudyMode.CONCEPT: """
- Focus on clear, simple explanations
- Use analogies or examples when helpful
- Break down complex concepts into understandable parts
- Maintain an educational, supportive tone""",
            
            StudyMode.VIVA: """
- Provide comprehensive, examination-ready answers
- Structure your response with clear key points
- Anticipate potential follow-up questions
- Include important details that an examiner might ask about
- Use formal, academic language appropriate for oral examination""",
            
            StudyMode.RESEARCH: """
- Synthesize information from multiple sources when available
- Provide analytical insights and comparisons
- Highlight connections between different pieces of information
- Use a scholarly, research-oriented tone
- Note any contradictions or different perspectives in the sources"""
        }
        
        return additions.get(mode, "")
    
    def display_mode_info(self):
        """Display current mode information in the main interface."""
        mode_info = self.mode_descriptions[self.current_mode]
        
        st.markdown(f"**Current Mode:** {mode_info['title']}")
        st.caption(mode_info['description'])
    
    def get_question_placeholder(self, mode: StudyMode) -> str:
        """
        Get placeholder text for question input based on mode.
        
        Args:
            mode: Current study mode
            
        Returns:
            Placeholder text
        """
        placeholders = {
            StudyMode.CONCEPT: "Ask about a concept you'd like to understand better...",
            StudyMode.VIVA: "Ask a question as if you're in an oral examination...",
            StudyMode.RESEARCH: "Ask a research question that might span multiple documents..."
        }
        
        return placeholders.get(mode, "Enter your question here...")
