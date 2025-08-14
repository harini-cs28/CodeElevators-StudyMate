#!/usr/bin/env python3
"""
StudyMate Startup Script
Provides easy startup with dependency checking and configuration validation.
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path


def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required.")
        print(f"Current version: {sys.version}")
        return False
    return True


def check_dependencies():
    """Check if required packages are installed."""
    required_packages = [
        'streamlit',
        'PyMuPDF',
        'sentence-transformers',
        'faiss-cpu',
        'ibm-watsonx-ai',
        'python-dotenv',
        'pandas',
        'numpy'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'PyMuPDF':
                import fitz
            elif package == 'faiss-cpu':
                import faiss
            elif package == 'sentence-transformers':
                import sentence_transformers
            elif package == 'ibm-watsonx-ai':
                import ibm_watsonx_ai
            elif package == 'python-dotenv':
                import dotenv
            else:
                __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    return missing_packages


def install_dependencies():
    """Install missing dependencies."""
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies.")
        return False


def check_env_file():
    """Check if .env file exists and has required variables."""
    env_path = Path('.env')
    
    if not env_path.exists():
        print("⚠️  .env file not found.")
        print("Creating .env file from template...")
        
        template_path = Path('.env.template')
        if template_path.exists():
            # Copy template to .env
            with open(template_path, 'r') as template:
                content = template.read()
            
            with open(env_path, 'w') as env_file:
                env_file.write(content)
            
            print("✅ .env file created from template.")
            print("⚠️  Please edit .env file and add your IBM Watsonx credentials.")
            return False
        else:
            print("❌ .env.template not found. Please create .env file manually.")
            return False
    
    # Check if required variables are set
    from dotenv import load_dotenv
    load_dotenv()
    
    required_vars = ['IBM_API_KEY', 'IBM_PROJECT_ID']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"⚠️  Missing environment variables: {', '.join(missing_vars)}")
        print("Please edit .env file and add the missing variables.")
        return False
    
    return True


def run_streamlit():
    """Run the Streamlit application."""
    print("🚀 Starting StudyMate...")
    try:
        subprocess.run([sys.executable, '-m', 'streamlit', 'run', 'app.py'])
    except KeyboardInterrupt:
        print("\n👋 StudyMate stopped.")
    except Exception as e:
        print(f"❌ Error running StudyMate: {e}")


def main():
    """Main startup function."""
    parser = argparse.ArgumentParser(description='StudyMate - AI Academic Assistant')
    parser.add_argument('--install-deps', action='store_true', 
                       help='Install dependencies and exit')
    parser.add_argument('--check-only', action='store_true',
                       help='Check dependencies and configuration without running')
    parser.add_argument('--port', type=int, default=8501,
                       help='Port to run Streamlit on (default: 8501)')
    
    args = parser.parse_args()
    
    print("📚 StudyMate - AI Academic Assistant")
    print("=" * 40)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Check dependencies
    missing_deps = check_dependencies()
    
    if missing_deps:
        print(f"❌ Missing dependencies: {', '.join(missing_deps)}")
        
        if args.install_deps or input("Install missing dependencies? (y/n): ").lower() == 'y':
            if not install_dependencies():
                sys.exit(1)
        else:
            print("Please install dependencies manually:")
            print("pip install -r requirements.txt")
            sys.exit(1)
    else:
        print("✅ All dependencies are installed.")
    
    # Check environment configuration
    if not check_env_file():
        if not args.check_only:
            print("\nPlease configure your .env file and run again.")
        sys.exit(1)
    else:
        print("✅ Environment configuration is valid.")
    
    if args.check_only:
        print("\n✅ All checks passed! StudyMate is ready to run.")
        return
    
    # Set Streamlit port if specified
    if args.port != 8501:
        os.environ['STREAMLIT_SERVER_PORT'] = str(args.port)
    
    # Run the application
    print("\n🎯 All checks passed! Starting StudyMate...")
    print(f"📱 Open your browser to: http://localhost:{args.port}")
    print("Press Ctrl+C to stop the application.\n")
    
    run_streamlit()


if __name__ == "__main__":
    main()
