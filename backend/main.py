from fastapi import FastAPI, UploadFile, File, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import uuid
import json
import os
import logging
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from services.resume_parser import ResumeParser
from services.job_parser import JobDescriptionParser
from services.vector_store import VectorStore
from services.interview_agent import InterviewAgent
from services.interview_manager import InterviewManager

app = FastAPI(title="AI Interview Agent API")

# Pre-load embedding model at startup to avoid request timeouts
@app.on_event("startup")
async def startup_event():
    try:
        logger.info("Pre-loading embedding model...")
        VectorStore.get_embeddings()
        logger.info("Embedding model loaded successfully")
    except Exception as e:
        logger.error(f"Failed to pre-load embedding model: {e}")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage (in production, use Redis or database)
resume_storage: Dict[str, str] = {}
jd_storage: Dict[str, str] = {}
vector_stores: Dict[str, VectorStore] = {}
interview_sessions: Dict[str, InterviewManager] = {}


class JobDescriptionInput(BaseModel):
    job_description: str
    company_name: Optional[str] = None
    role_title: Optional[str] = None


class AnswerInput(BaseModel):
    session_id: str
    answer: str


class StartInterviewInput(BaseModel):
    session_id: str


@app.post("/upload_resume")
async def upload_resume(file: UploadFile = File(...)):
    """Upload and parse resume"""
    try:
        print(f"\n[UPLOAD] Received: {file.filename}")
        session_id = str(uuid.uuid4())
        
        # Validate filename
        if not file.filename:
            print("[UPLOAD] Error: Filename missing")
            raise HTTPException(status_code=400, detail="Filename is required")
        
        # Read file content
        content = await file.read()
        print(f"[UPLOAD] Read {len(content)} bytes")
        
        if len(content) == 0:
            print("[UPLOAD] Error: Empty file")
            raise HTTPException(status_code=400, detail="File is empty")
        
        # Parse resume
        print("[UPLOAD] Starting ResumeParser...")
        parser = ResumeParser()
        resume_text = parser.parse(content, file.filename)
        print(f"[UPLOAD] Parsed text length: {len(resume_text)}")
        
        if not resume_text or len(resume_text.strip()) == 0:
            print("[UPLOAD] Error: No text extracted")
            raise HTTPException(status_code=400, detail="Could not extract text from resume.")
        
        # Store resume
        resume_storage[session_id] = resume_text
        
        # Create vector store for this session
        try:
            print("[UPLOAD] Syncing with VectorStore...")
            vector_store = VectorStore(session_id)
            vector_store.add_document(resume_text, "resume")
            vector_stores[session_id] = vector_store
            print("[UPLOAD] VectorStore completed")
        except Exception as vec_error:
            print(f"[UPLOAD] VectorStore warning: {vec_error}")
            # Continue anyway
        
        print(f"[UPLOAD] SUCCESS: {session_id}")
        
        return {
            "session_id": session_id,
            "message": "Resume uploaded and parsed successfully",
            "resume_preview": resume_text[:500] + "..." if len(resume_text) > 500 else resume_text
        }
    except HTTPException:
        raise
    except ValueError as ve:
        logger.error(f"ValueError: {ve}")
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        logger.error(f"Error parsing resume: {error_details}")
        raise HTTPException(status_code=500, detail=f"Error parsing resume: {str(e)}")


@app.post("/upload_jd")
async def upload_jd(jd_input: JobDescriptionInput, session_id: str):
    """Upload job description"""
    try:
        if session_id not in resume_storage:
            raise HTTPException(status_code=404, detail="Resume not found. Upload resume first.")
        
        jd_text = jd_input.job_description
        jd_storage[session_id] = jd_text
        
        # Add JD to vector store
        if session_id in vector_stores:
            vector_stores[session_id].add_document(jd_text, "job_description")
        
        return {
            "session_id": session_id,
            "message": "Job description uploaded successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing job description: {str(e)}")


@app.post("/start_interview")
async def start_interview(input_data: StartInterviewInput):
    """Start a new interview session"""
    try:
        session_id = input_data.session_id
        
        if session_id not in resume_storage:
            raise HTTPException(status_code=404, detail="Resume not found")
        if session_id not in jd_storage:
            raise HTTPException(status_code=404, detail="Job description not found")
        
        resume_text = resume_storage[session_id]
        jd_text = jd_storage[session_id]
        vector_store = vector_stores[session_id]
        
        # Create interview agent
        agent = InterviewAgent(vector_store, resume_text, jd_text)
        
        # Create interview manager
        manager = InterviewManager(session_id, agent, resume_text, jd_text)
        interview_sessions[session_id] = manager
        
        # Get first question
        first_question = await manager.get_next_question()
        
        return {
            "session_id": session_id,
            "question": first_question,
            "status": "started"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error starting interview: {str(e)}")


@app.post("/answer")
async def submit_answer(answer_input: AnswerInput):
    """Submit an answer and get next question"""
    try:
        session_id = answer_input.session_id
        print(f"\n[ANSWER] Session: {session_id}, Answer: {answer_input.answer[:50]}...")
        
        if session_id not in interview_sessions:
            print(f"[ANSWER] Error: Session {session_id} not found")
            raise HTTPException(status_code=404, detail="Interview session not found")
        
        manager = interview_sessions[session_id]
        print("[ANSWER] Calling manager.process_answer...")
        
        # Process answer
        result = await manager.process_answer(answer_input.answer)
        print("[ANSWER] Processed successfully")
        
        return result
    except Exception as e:
        import traceback
        print(f"[ANSWER] CRASH: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error processing answer: {str(e)}")


@app.websocket("/ws/{session_id}")
async def websocket_interview(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for real-time interview"""
    await websocket.accept()
    
    try:
        if session_id not in interview_sessions:
            await websocket.send_json({
                "type": "error",
                "message": "Interview session not found"
            })
            await websocket.close()
            return
        
        manager = interview_sessions[session_id]
        
        # Send initial question if available
        if not manager.current_question:
            question = await manager.get_next_question()
            await websocket.send_json({
                "type": "question",
                "content": question
            })
        
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("type") == "answer":
                result = await manager.process_answer(message.get("content", ""))
                
                await websocket.send_json({
                    "type": "response",
                    "data": result
                })
                
                # Check if interview is complete
                if result.get("interview_complete"):
                    await websocket.send_json({
                        "type": "complete",
                        "message": "Interview completed"
                    })
                    break
            
            elif message.get("type") == "get_question":
                question = await manager.get_next_question()
                await websocket.send_json({
                    "type": "question",
                    "content": question
                })
    
    except WebSocketDisconnect:
        pass
    except Exception as e:
        await websocket.send_json({
            "type": "error",
            "message": str(e)
        })


@app.get("/report/{session_id}")
async def get_report(session_id: str):
    """Get final interview report"""
    try:
        if session_id not in interview_sessions:
            raise HTTPException(status_code=404, detail="Interview session not found")
        
        manager = interview_sessions[session_id]
        report = await manager.generate_report()
        
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating report: {str(e)}")


@app.get("/health")
async def health():
    """Health check"""
    return {
        "status": "healthy",
        "openai_configured": bool(os.getenv("OPENAI_API_KEY")),
        "resume_storage_count": len(resume_storage),
        "jd_storage_count": len(jd_storage)
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

