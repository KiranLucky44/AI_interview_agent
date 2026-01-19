
from typing import List, Dict, Any
import random
import asyncio

class InterviewAgent:
    """Mock Agent for conducting interviews locally (No OpenAI)"""
    
    def __init__(self, vector_store, resume_text: str, jd_text: str):
        self.vector_store = vector_store
        self.resume_text = resume_text
        self.jd_text = jd_text
        
        # Determine likely stack from JD for better fallback questions
        self.tech_stack = []
        full_text = (resume_text + " " + jd_text).lower()
        common_stacks = ["python", "javascript", "react", "node", "java", "cpp", "sql", "aws", "docker"]
        for tech in common_stacks:
            if tech in full_text:
                self.tech_stack.append(tech)
                
    async def generate_question(self, chat_history: List[Dict[str, str]], 
                               topics_covered: List[str],
                               difficulty_level: float) -> str:
        """Generate next interview question using local logic"""
        
        # Simulate thinking time
        await asyncio.sleep(1)
        
        # 1. First question is always introduction
        if not chat_history:
            return "Could you please introduce yourself and walk me through your professional background?"
            
        # 2. Extract context
        last_answer = chat_history[-1]['content'] if chat_history else ""
        
        # 3. Use Vector Store to "Find" relevance (Safety check)
        if self.vector_store:
            try:
                _context = self.vector_store.retrieve_jd_context("skills required")
            except:
                pass
        
        # 4. Question Bank
        questions = {
            "general": [
                "Can you describe a challenging technical problem you solved recently?",
                "How do you handle disagreements with team members about technical decisions?",
                "What is your approach to testing and ensuring code quality?",
                "Describe a time you had to learn a new technology quickly."
            ],
            "python": [
                "How does memory management work in Python?",
                "Explain the difference between list comprehensions and generator expressions.",
                "How would you handle a situation where your Python application is consuming too much memory?",
                "What are decorators and how have you used them?"
            ],
            "javascript": [
                "Explain the event loop in JavaScript.",
                "What is the difference between '==' and '==='?",
                "How do you handle asynchronous operations in JavaScript?",
                "Explain the concept of closures."
            ],
            "react": [
                "What is the Virtual DOM and how does it work?",
                "Explain the difference between State and Props.",
                "What are React Hooks and why would you use them?",
                "How do you manage global state in a React application?"
            ],
            "sql": [
                "What is the difference between INNER JOIN and LEFT JOIN?",
                "How would you optimize a slow running query?",
                "Explain the concept of database normalization.",
                "What is an index and when should you use it?"
            ]
        }
        
        # 5. Select Question
        # Try to find a question from the candidate's stack that hasn't been covered
        relevant_categories = ["general"] + [t for t in self.tech_stack if t in questions]
        
        candidate_questions = []
        for cat in relevant_categories:
            candidate_questions.extend(questions[cat])
            
        # Filter out questions that look similar to what we've covered (simple string check)
        # For this mock, we just pick random, assuming short interview
        question = random.choice(candidate_questions)
        
        # Avoid exact repeats (naive check)
        attempts = 0
        while attempts < 10:
            is_dup = False
            for prev in chat_history:
                if question[:10] in prev['content']:
                    is_dup = True
                    break
            if not is_dup:
                break
            question = random.choice(candidate_questions)
            attempts += 1
            
        return question

    async def evaluate_answer(self, question: str, answer: str) -> Dict[str, Any]:
        """Evaluate candidate's answer using local heuristics"""
        
        # Heuristics
        word_count = len(answer.split())
        
        # Quality score based on length (very naive, but functional for a mock)
        if word_count < 10:
            quality = "poor"
            score = 0.3
        elif word_count < 30:
            quality = "average"
            score = 0.5
        elif word_count < 100:
            quality = "good"
            score = 0.8
        else:
            quality = "excellent"
            score = 0.9
            
        # Add some randomness
        score += random.uniform(-0.1, 0.1)
        score = max(0.1, min(1.0, score))
        
        return {
            "quality": quality,
            "completeness": round(score, 2),
            "relevance": round(score + 0.05, 2),
            "technical_depth": round(score - 0.1, 2),
            "communication_clarity": 0.9,
            "suggested_followup": None,
            "note": "Evaluation generated locally (No LLM)"
        }
