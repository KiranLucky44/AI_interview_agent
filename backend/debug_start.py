
import os
import sys
from dotenv import load_dotenv

load_dotenv()

try:
    from services.vector_store import VectorStore
    from services.interview_agent import InterviewAgent
    from services.interview_manager import InterviewManager
    print("Imports success")
except Exception as e:
    print(f"Import error: {e}")
    sys.exit(1)

def test_start_flow():
    session_id = "test_session"
    resume_text = "Experienced Python Developer with 5 years experience."
    jd_text = "Looking for Python Engineer."
    
    print("Initializing VectorStore...")
    try:
        vs = VectorStore(session_id)
        vs.add_document(resume_text, "resume")
        vs.add_document(jd_text, "job_description")
        print("VectorStore initialized")
    except Exception as e:
        print(f"VectorStore error: {e}")
        import traceback
        traceback.print_exc()
        return

    print("Initializing InterviewAgent...")
    try:
        agent = InterviewAgent(vs, resume_text, jd_text)
        print("InterviewAgent initialized")
    except Exception as e:
        print(f"InterviewAgent init error: {e}")
        import traceback
        traceback.print_exc()
        return

    print("Initializing InterviewManager...")
    try:
        manager = InterviewManager(session_id, agent, resume_text, jd_text)
        print("InterviewManager initialized")
    except Exception as e:
        print(f"InterviewManager init error: {e}")
        import traceback
        traceback.print_exc()
        return

    print("Getting next question...")
    try:
        # This is likely where it fails if the LLM call fails
        import asyncio
        question = asyncio.run(manager.get_next_question())
        print(f"Question generated: {question}")
    except Exception as e:
        print(f"get_next_question error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_start_flow()
