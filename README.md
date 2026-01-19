# AI Interview Agent

A production-grade proof-of-concept for a personalized AI interview agent that simulates intelligent, adaptive interviews. The system uses RAG (Retrieval-Augmented Generation) to personalize questions based on candidate resumes and job descriptions.

## Features

- **Resume Parsing**: Supports PDF and DOCX formats
- **Job Description Analysis**: Parses and understands job requirements
- **RAG-based Personalization**: Uses vector search to ground questions in resume and JD context
- **Adaptive Interviewing**: Adjusts difficulty based on candidate performance
- **Real-time Chat Interface**: Interactive interview experience
- **Comprehensive Reporting**: Detailed evaluation with scores, strengths, weaknesses, and recommendations

## Architecture

### Backend
- **FastAPI**: RESTful API and WebSocket support
- **LangChain**: Agent framework (used for local state management)
- **Local Mock LLM**: Rule-based system for question generation and evaluation (No API key required)
- **ChromaDB**: Vector database with **HuggingFace Embeddings** (`all-MiniLM-L6-v2`)

### Frontend
- **React + Vite**: Modern frontend framework
- **Tailwind CSS**: Styling
- **Axios**: HTTP client

## Prerequisites

- Python 3.9+
- Node.js 18+
- (Optional) OpenAI API key for enhanced AI performance

## Setup Instructions

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:
- Windows:
```bash
venv\Scripts\activate
```
- Linux/Mac:
```bash
source venv/bin/activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Set up environment variables (Optional):
```bash
# Copy the example file
copy .env.example .env  # Windows
# or
cp .env.example .env    # Linux/Mac

# OpenAI API key is optional. The app runs in Local Mode by default.
OPENAI_API_KEY=your_actual_api_key_here
```

6. Run the backend server:
```bash
python main.py
```

The backend will start on `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will start on `http://localhost:5173`

## Usage

1. **Upload Resume**: 
   - Go to `http://localhost:5173`
   - Upload your resume (PDF or DOCX format)
   - The system will parse and store your resume

2. **Enter Job Description**:
   - Paste the job description
   - Optionally add company name and role title
   - Click "Submit & Start Interview"

3. **Conduct Interview**:
   - Click "Start Interview" to begin
   - Answer questions as they appear
   - The AI will adapt difficulty based on your responses
   - Interview typically lasts 8-12 questions

4. **View Report**:
   - After completion, view your comprehensive report
   - Includes scores, strengths, weaknesses, and hiring recommendation

## API Endpoints

### POST `/upload_resume`
Upload and parse a resume file.

**Request**: Multipart form data with `file` field

**Response**:
```json
{
  "session_id": "uuid",
  "message": "Resume uploaded and parsed successfully",
  "resume_preview": "..."
}
```

### POST `/upload_jd?session_id={session_id}`
Upload job description.

**Request Body**:
```json
{
  "job_description": "string",
  "company_name": "string (optional)",
  "role_title": "string (optional)"
}
```

### POST `/start_interview`
Start a new interview session.

**Request Body**:
```json
{
  "session_id": "uuid"
}
```

**Response**:
```json
{
  "session_id": "uuid",
  "question": "First question...",
  "status": "started"
}
```

### POST `/answer`
Submit an answer and get next question.

**Request Body**:
```json
{
  "session_id": "uuid",
  "answer": "Candidate's answer..."
}
```

**Response**:
```json
{
  "answer_evaluated": true,
  "score": 7.5,
  "evaluation": {...},
  "difficulty_level": 6.0,
  "question_count": 3,
  "interview_complete": false,
  "next_question": "Next question..."
}
```

### GET `/report/{session_id}`
Get final interview report.

**Response**:
```json
{
  "session_id": "uuid",
  "summary": {...},
  "scores": {...},
  "strengths": [...],
  "weaknesses": [...],
  "role_fit": {...},
  "recommendation": {...},
  "detailed_answers": [...]
}
```

### WebSocket `/ws/{session_id}`
Real-time interview via WebSocket.

**Messages**:
- Send: `{"type": "answer", "content": "..."}`
- Receive: `{"type": "question", "content": "..."}` or `{"type": "response", "data": {...}}`

## Project Structure

```
.
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── requirements.txt        # Python dependencies
│   ├── .env.example           # Environment variables template
│   └── services/
│       ├── resume_parser.py    # Resume parsing logic
│       ├── job_parser.py       # Job description parsing
│       ├── vector_store.py    # ChromaDB vector store
│       ├── interview_agent.py # LangChain agent
│       └── interview_manager.py # Interview session management
├── frontend/
│   ├── src/
│   │   ├── App.jsx            # Main app component
│   │   ├── main.jsx           # Entry point
│   │   └── components/
│   │       ├── ResumeUpload.jsx
│   │       ├── JobDescriptionInput.jsx
│   │       ├── InterviewChat.jsx
│   │       └── InterviewReport.jsx
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## How It Works

1. **Resume Processing**: 
   - Resume is parsed and chunked
   - Chunks are embedded and stored in ChromaDB

2. **Job Description Processing**:
   - JD is parsed and chunked
   - Chunks are embedded and stored alongside resume

3. **Question Generation**:
   - The local Mock Agent generates personalized questions based on:
     - Candidate's background (from resume)
     - Job requirements (from JD)
     - Technical stack detection (Python, JS, React, etc.)
     - Topics already covered

4. **Answer Evaluation**:
   - Each answer is evaluated on multiple dimensions:
     - Completeness
     - Relevance
     - Technical depth
     - Communication clarity
   - Scores are tracked and difficulty adjusts accordingly

5. **Report Generation**:
   - Comprehensive analysis of all answers
   - Strength/weakness identification
   - Role fit assessment
   - Hiring recommendation

## Testing

### Verify Setup
Before running the application, you can verify your setup:

```bash
cd backend
python test_setup.py
```

This will check:
- All required packages are installed
- Environment variables are configured
- Service modules can be imported

### Sample Resume
Create a PDF or DOCX resume with your experience, skills, and education.

### Sample Job Description
```
We are looking for a Senior Software Engineer with:
- 5+ years of experience in Python and JavaScript
- Experience with React and Node.js
- Strong problem-solving skills
- Excellent communication abilities
- Experience with cloud platforms (AWS preferred)
```

## Troubleshooting

### Backend Issues

1. **Local Mode vs OpenAI**:
   - By default, this app uses **Local Mode** to avoid billing issues.
   - If you have a valid OpenAI key and want better results, the code is easily revertible in `services/`.

2. **ChromaDB Errors**:
   - Delete `chroma_db/` directory and restart
   - Ensure write permissions in project directory

3. **Import Errors**:
   - Verify all dependencies are installed: `pip install -r requirements.txt`
   - Check Python version: `python --version` (should be 3.9+)

### Frontend Issues

1. **Connection Errors**:
   - Ensure backend is running on port 8000
   - Check CORS settings in `backend/main.py`

2. **Build Errors**:
   - Delete `node_modules` and reinstall: `rm -rf node_modules && npm install`
   - Clear Vite cache: `rm -rf node_modules/.vite`

## Future Enhancements

- [ ] Support for multiple LLM providers (Claude, Groq)
- [ ] Advanced topic extraction using NLP
- [ ] Hallucination detection
- [ ] Consistency checking across answers
- [ ] Voice interview support
- [ ] Interview recording and playback
- [ ] Multi-language support

## License

This is a proof-of-concept project for demonstration purposes.

## Notes

- The system uses in-memory storage for sessions. In production, use Redis or a database.
- Vector embeddings are stored locally in ChromaDB using **HuggingFace Model** `all-MiniLM-L6-v2`.
- The first time you upload a resume, the backend will download the ~80MB embedding model.
- The default Mock AI uses a rule-based system for zero-cost operation.

