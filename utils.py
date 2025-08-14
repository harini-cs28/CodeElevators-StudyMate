"""
Utility functions for StudyMate application.
"""

import os
import hashlib
import streamlit as st
from typing import List, Dict, Any
import time
from datetime import datetime, timedelta


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted size string
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"


def generate_file_hash(content: str) -> str:
    """
    Generate MD5 hash for file content.
    
    Args:
        content: File content string
        
    Returns:
        MD5 hash string
    """
    return hashlib.md5(content.encode()).hexdigest()


def safe_filename(filename: str) -> str:
    """
    Create a safe filename by removing/replacing problematic characters.
    
    Args:
        filename: Original filename
        
    Returns:
        Safe filename
    """
    # Remove or replace problematic characters
    safe_chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_."
    safe_name = "".join(c if c in safe_chars else "_" for c in filename)
    
    # Ensure it doesn't start with a dot
    if safe_name.startswith('.'):
        safe_name = "file" + safe_name
    
    return safe_name


def display_processing_stats(stats: Dict[str, Any]):
    """
    Display processing statistics in a formatted way.
    
    Args:
        stats: Statistics dictionary
    """
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Files Processed", stats.get('successful_files', 0))
    
    with col2:
        st.metric("Total Chunks", stats.get('total_chunks', 0))
    
    with col3:
        st.metric("Total Words", f"{stats.get('total_words', 0):,}")
    
    with col4:
        failed_count = len(stats.get('failed_files', []))
        st.metric("Failed Files", failed_count)
    
    # Show failed files if any
    if stats.get('failed_files'):
        with st.expander("⚠️ Failed Files", expanded=False):
            for failed in stats['failed_files']:
                st.error(f"**{failed['filename']}**: {failed['reason']}")


def create_download_link(content: str, filename: str, mime_type: str = "text/plain") -> str:
    """
    Create a download link for content.
    
    Args:
        content: Content to download
        filename: Suggested filename
        mime_type: MIME type of content
        
    Returns:
        Download link HTML
    """
    import base64
    
    b64_content = base64.b64encode(content.encode()).decode()
    href = f'<a href="data:{mime_type};base64,{b64_content}" download="{filename}">Download {filename}</a>'
    return href


def validate_session_timeout():
    """Check if session has timed out and clear if necessary."""
    from config import Config
    
    if 'session_start_time' in st.session_state:
        session_start = st.session_state.session_start_time
        timeout_hours = Config.SESSION_TIMEOUT_HOURS
        
        if datetime.now() - session_start > timedelta(hours=timeout_hours):
            # Session has timed out
            st.warning(f"Session timed out after {timeout_hours} hours. Starting fresh session.")
            
            # Clear session state
            for key in list(st.session_state.keys()):
                if key not in ['session_start_time']:  # Keep some keys
                    del st.session_state[key]
            
            st.session_state.session_start_time = datetime.now()
            st.rerun()


def display_system_info():
    """Display system information for debugging."""
    import sys
    import platform
    
    with st.expander("🔧 System Information", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Python Environment:**")
            st.text(f"Python Version: {sys.version}")
            st.text(f"Platform: {platform.platform()}")
            
        with col2:
            st.markdown("**Application Info:**")
            st.text(f"Streamlit Version: {st.__version__}")
            
            # Memory usage (if psutil is available)
            try:
                import psutil
                process = psutil.Process()
                memory_mb = process.memory_info().rss / 1024 / 1024
                st.text(f"Memory Usage: {memory_mb:.1f} MB")
            except ImportError:
                st.text("Memory info not available")


def log_user_action(action: str, details: Dict[str, Any] = None):
    """
    Log user actions for analytics (privacy-conscious).
    
    Args:
        action: Action name
        details: Additional details (non-sensitive)
    """
    import logging
    
    logger = logging.getLogger("studymate.user_actions")
    
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "action": action,
        "session_id": st.session_state.get("session_id", "unknown")
    }
    
    if details:
        # Only log non-sensitive information
        safe_details = {k: v for k, v in details.items() 
                       if k not in ['content', 'api_key', 'question_text']}
        log_entry.update(safe_details)
    
    logger.info(f"User action: {log_entry}")


def estimate_processing_time(file_count: int, total_size_mb: float) -> str:
    """
    Estimate processing time based on file count and size.
    
    Args:
        file_count: Number of files
        total_size_mb: Total size in MB
        
    Returns:
        Estimated time string
    """
    # Rough estimates based on typical performance
    base_time = file_count * 5  # 5 seconds per file base
    size_time = total_size_mb * 2  # 2 seconds per MB
    
    total_seconds = base_time + size_time
    
    if total_seconds < 60:
        return f"~{int(total_seconds)} seconds"
    else:
        minutes = int(total_seconds / 60)
        return f"~{minutes} minute{'s' if minutes > 1 else ''}"


def check_dependencies():
    """
    Check if all required dependencies are available.
    
    Returns:
        Dictionary with dependency status
    """
    dependencies = {
        'streamlit': True,
        'fitz': False,  # PyMuPDF
        'sentence_transformers': False,
        'faiss': False,
        'ibm_watsonx_ai': False,
        'dotenv': False
    }
    
    # Check each dependency
    try:
        import fitz
        dependencies['fitz'] = True
    except ImportError:
        pass
    
    try:
        import sentence_transformers
        dependencies['sentence_transformers'] = True
    except ImportError:
        pass
    
    try:
        import faiss
        dependencies['faiss'] = True
    except ImportError:
        pass
    
    try:
        import ibm_watsonx_ai
        dependencies['ibm_watsonx_ai'] = True
    except ImportError:
        pass
    
    try:
        import dotenv
        dependencies['dotenv'] = True
    except ImportError:
        pass
    
    return dependencies


def display_dependency_status():
    """Display dependency status for troubleshooting."""
    deps = check_dependencies()
    
    st.markdown("### 📦 Dependencies Status")
    
    for dep, available in deps.items():
        status = "✅" if available else "❌"
        st.markdown(f"{status} {dep}")
    
    missing = [dep for dep, available in deps.items() if not available]
    
    if missing:
        st.error(f"Missing dependencies: {', '.join(missing)}")
        st.markdown("Install missing dependencies with:")
        st.code("pip install -r requirements.txt")
    else:
        st.success("All dependencies are available!")


def cleanup_temp_files():
    """Clean up temporary files if any."""
    # This could be expanded to clean up any temporary files
    # created during processing
    pass
