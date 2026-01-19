# Quick Setup Guide

## Prerequisites Check

- [ ] Python 3.9+ installed (`python --version`)
- [ ] Node.js 18+ installed (`node --version`)
- [ ] OpenAI API key (get from https://platform.openai.com/api-keys)

## Backend Setup (5 minutes)

1. **Navigate to backend:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment:**
   - Windows: `venv\Scripts\activate`
   - Linux/Mac: `source venv/bin/activate`

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Create .env file:**
   ```bash
   # Copy the example (Windows)
   copy env_example.txt .env
   
   # Or Linux/Mac
   cp env_example.txt .env
   ```

6. **Edit .env and add your OpenAI API key:**
   ```
   OPENAI_API_KEY=sk-your-actual-key-here
   ```

7. **Verify setup (optional but recommended):**
   ```bash
   python test_setup.py
   ```
   This will check if everything is configured correctly.

8. **Start backend:**
   ```bash
   python main.py
   ```
   
   You should see: `Uvicorn running on http://0.0.0.0:8000`

## Frontend Setup (3 minutes)

1. **Open a new terminal and navigate to frontend:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start frontend:**
   ```bash
   npm run dev
   ```
   
   You should see: `Local: http://localhost:5173`

## Testing

1. Open browser to `http://localhost:5173`
2. Upload a resume (PDF or DOCX)
3. Paste a job description
4. Start the interview!

## Troubleshooting

### Backend won't start
- Check Python version: `python --version` (needs 3.9+)
- Verify .env file exists and has OPENAI_API_KEY
- Check if port 8000 is already in use

### Frontend won't start
- Check Node version: `node --version` (needs 18+)
- Delete `node_modules` and run `npm install` again
- Check if port 5173 is already in use

### API errors
- Ensure backend is running on port 8000
- Check browser console for CORS errors
- Verify OpenAI API key is valid and has credits

### ChromaDB errors
- Delete `chroma_db/` folder and restart backend
- Ensure write permissions in project directory

## Next Steps

- Read the full README.md for detailed documentation
- Try different resumes and job descriptions
- Experiment with the interview flow

