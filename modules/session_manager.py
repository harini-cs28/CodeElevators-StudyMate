"""
Session History & Export Module for StudyMate.
Manages Q&A session history and provides export functionality.
"""

import streamlit as st
import json
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional
import io


class SessionManager:
    """Manages session history and export functionality."""
    
    def __init__(self):
        # Initialize session state for Q&A history
        if 'qa_history' not in st.session_state:
            st.session_state.qa_history = []
        
        if 'session_start_time' not in st.session_state:
            st.session_state.session_start_time = datetime.now()
    
    def add_qa_pair(self, question: str, answer_result: Dict):
        """
        Add a Q&A pair to the session history.
        
        Args:
            question: User's question
            answer_result: Result from QA engine
        """
        qa_entry = {
            'timestamp': datetime.now().isoformat(),
            'question': question,
            'answer': answer_result.get('answer', ''),
            'sources': answer_result.get('sources', []),
            'mode': answer_result.get('mode', 'concept'),
            'status': answer_result.get('status', 'unknown'),
            'context_chunks': len(answer_result.get('context_used', []))
        }
        
        st.session_state.qa_history.append(qa_entry)
    
    def get_session_stats(self) -> Dict:
        """
        Get statistics about the current session.
        
        Returns:
            Dictionary with session statistics
        """
        history = st.session_state.qa_history
        
        if not history:
            return {
                'total_questions': 0,
                'session_duration': '0 minutes',
                'successful_answers': 0,
                'unique_sources': 0,
                'modes_used': []
            }
        
        # Calculate session duration
        duration = datetime.now() - st.session_state.session_start_time
        duration_minutes = int(duration.total_seconds() / 60)
        
        # Count successful answers
        successful = sum(1 for qa in history if qa['status'] == 'success')
        
        # Get unique sources
        all_sources = set()
        for qa in history:
            all_sources.update(qa['sources'])
        
        # Get modes used
        modes_used = list(set(qa['mode'] for qa in history))
        
        return {
            'total_questions': len(history),
            'session_duration': f"{duration_minutes} minutes",
            'successful_answers': successful,
            'unique_sources': len(all_sources),
            'modes_used': modes_used
        }
    
    def display_session_history(self):
        """Display session history in the Streamlit interface."""
        history = st.session_state.qa_history
        
        if not history:
            st.info("No questions asked yet in this session.")
            return
        
        st.markdown("### 📋 Session History")
        
        # Display stats
        stats = self.get_session_stats()
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Questions Asked", stats['total_questions'])
        with col2:
            st.metric("Successful Answers", stats['successful_answers'])
        with col3:
            st.metric("Session Duration", stats['session_duration'])
        with col4:
            st.metric("Sources Used", stats['unique_sources'])
        
        # Display Q&A pairs
        for i, qa in enumerate(reversed(history), 1):
            with st.expander(f"Q{len(history) - i + 1}: {qa['question'][:60]}...", expanded=False):
                st.markdown(f"**Question:** {qa['question']}")
                st.markdown(f"**Mode:** {qa['mode'].title()}")
                st.markdown(f"**Time:** {datetime.fromisoformat(qa['timestamp']).strftime('%H:%M:%S')}")
                
                if qa['status'] == 'success':
                    st.markdown(f"**Answer:** {qa['answer']}")
                    if qa['sources']:
                        st.markdown("**Sources:**")
                        for source in qa['sources']:
                            st.markdown(f"• {source}")
                else:
                    st.warning(f"Answer generation failed: {qa['answer']}")
    
    def export_to_text(self) -> str:
        """
        Export session history to formatted text.
        
        Returns:
            Formatted text string
        """
        history = st.session_state.qa_history
        
        if not history:
            return "No Q&A history to export."
        
        # Header
        stats = self.get_session_stats()
        export_text = f"""StudyMate Q&A Session Export
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Session Duration: {stats['session_duration']}
Total Questions: {stats['total_questions']}
Successful Answers: {stats['successful_answers']}

{'='*60}

"""
        
        # Q&A pairs
        for i, qa in enumerate(history, 1):
            export_text += f"""Question {i}:
Time: {datetime.fromisoformat(qa['timestamp']).strftime('%Y-%m-%d %H:%M:%S')}
Mode: {qa['mode'].title()}
Q: {qa['question']}

A: {qa['answer']}

Sources: {', '.join(qa['sources']) if qa['sources'] else 'None'}

{'-'*40}

"""
        
        return export_text
    
    def export_to_json(self) -> str:
        """
        Export session history to JSON format.
        
        Returns:
            JSON string
        """
        history = st.session_state.qa_history
        stats = self.get_session_stats()
        
        export_data = {
            'export_info': {
                'generated_at': datetime.now().isoformat(),
                'session_stats': stats
            },
            'qa_history': history
        }
        
        return json.dumps(export_data, indent=2, ensure_ascii=False)
    
    def export_to_csv(self) -> str:
        """
        Export session history to CSV format.
        
        Returns:
            CSV string
        """
        history = st.session_state.qa_history
        
        if not history:
            return "timestamp,question,answer,mode,sources,status\n"
        
        # Prepare data for CSV
        csv_data = []
        for qa in history:
            csv_data.append({
                'timestamp': qa['timestamp'],
                'question': qa['question'],
                'answer': qa['answer'],
                'mode': qa['mode'],
                'sources': '; '.join(qa['sources']),
                'status': qa['status']
            })
        
        # Convert to DataFrame and then CSV
        df = pd.DataFrame(csv_data)
        return df.to_csv(index=False)
    
    def display_export_options(self):
        """Display export options in the Streamlit interface."""
        if not st.session_state.qa_history:
            st.info("No Q&A history to export. Ask some questions first!")
            return
        
        st.markdown("### 📥 Export Session")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📄 Export as Text", use_container_width=True):
                text_content = self.export_to_text()
                st.download_button(
                    label="Download Text File",
                    data=text_content,
                    file_name=f"studymate_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain"
                )
        
        with col2:
            if st.button("📊 Export as CSV", use_container_width=True):
                csv_content = self.export_to_csv()
                st.download_button(
                    label="Download CSV File",
                    data=csv_content,
                    file_name=f"studymate_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
        
        with col3:
            if st.button("🔧 Export as JSON", use_container_width=True):
                json_content = self.export_to_json()
                st.download_button(
                    label="Download JSON File",
                    data=json_content,
                    file_name=f"studymate_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
    
    def clear_session(self):
        """Clear the current session history."""
        st.session_state.qa_history = []
        st.session_state.session_start_time = datetime.now()
        st.success("Session history cleared!")
    
    def display_clear_option(self):
        """Display option to clear session history."""
        if st.session_state.qa_history:
            if st.button("🗑️ Clear Session History", type="secondary"):
                if st.button("⚠️ Confirm Clear", type="primary"):
                    self.clear_session()
    
    def get_recent_questions(self, limit: int = 5) -> List[str]:
        """
        Get recent questions for quick access.
        
        Args:
            limit: Maximum number of recent questions to return
            
        Returns:
            List of recent questions
        """
        history = st.session_state.qa_history
        if not history:
            return []
        
        recent = history[-limit:]
        return [qa['question'] for qa in reversed(recent)]
