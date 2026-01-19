"""
Quick test script to verify backend setup
Run this after installing dependencies to check if everything is configured correctly
"""
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_imports():
    """Test if all required packages can be imported"""
    print("Testing imports...")
    try:
        import fastapi
        print("[OK] FastAPI imported")
    except ImportError as e:
        print(f"[FAIL] FastAPI import failed: {e}")
        return False
    
    try:
        import langchain
        print("[OK] LangChain imported")
    except ImportError as e:
        print(f"[FAIL] LangChain import failed: {e}")
        return False
    
    try:
        import chromadb
        print("[OK] ChromaDB imported")
    except ImportError as e:
        print(f"[FAIL] ChromaDB import failed: {e}")
        return False
    
    try:
        import openai
        print("[OK] OpenAI imported")
    except ImportError as e:
        print(f"[FAIL] OpenAI import failed: {e}")
        return False
    
    return True

def test_env():
    """Test if environment variables are set"""
    print("\nTesting environment variables...")
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        if api_key.startswith("sk-"):
            print(f"[OK] OPENAI_API_KEY is set (length: {len(api_key)})")
            return True
        else:
            print("[FAIL] OPENAI_API_KEY doesn't look valid (should start with 'sk-')")
            return False
    else:
        print("[FAIL] OPENAI_API_KEY not set")
        print("  Create a .env file in the backend directory with:")
        print("  OPENAI_API_KEY=your_key_here")
        return False

def test_services():
    """Test if service modules can be imported"""
    print("\nTesting service modules...")
    try:
        from services.resume_parser import ResumeParser
        print("[OK] ResumeParser imported")
    except Exception as e:
        print(f"[FAIL] ResumeParser import failed: {e}")
        return False
    
    try:
        from services.vector_store import VectorStore
        print("[OK] VectorStore imported")
    except Exception as e:
        print(f"[FAIL] VectorStore import failed: {e}")
        return False
    
    try:
        from services.interview_agent import InterviewAgent
        print("[OK] InterviewAgent imported")
    except Exception as e:
        print(f"[FAIL] InterviewAgent import failed: {e}")
        return False
    
    return True

def main():
    print("=" * 50)
    print("AI Interview Agent - Setup Verification")
    print("=" * 50)
    
    all_passed = True
    
    # Test imports
    if not test_imports():
        all_passed = False
    
    # Test environment
    if not test_env():
        all_passed = False
    
    # Test services
    if not test_services():
        all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("[OK] All tests passed! Backend is ready to run.")
        print("\nStart the backend with: python main.py")
    else:
        print("[FAIL] Some tests failed. Please fix the issues above.")
        sys.exit(1)
    print("=" * 50)

if __name__ == "__main__":
    main()


