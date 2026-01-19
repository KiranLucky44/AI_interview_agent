from typing import List, Dict, Any, Optional
from datetime import datetime
import json


class InterviewManager:
    """Manages interview session state and flow"""
    
    def __init__(self, session_id: str, agent, resume_text: str, jd_text: str):
        self.session_id = session_id
        self.agent = agent
        self.resume_text = resume_text
        self.jd_text = jd_text
        
        # Interview state
        self.chat_history: List[Dict[str, str]] = []
        self.questions_asked: List[str] = []
        self.answers: List[Dict[str, Any]] = []
        self.topics_covered: List[str] = []
        self.difficulty_level: float = 5.0  # Start at medium difficulty
        self.current_question: Optional[str] = None
        self.question_count: int = 0
        self.scores: List[float] = []
        self.start_time = datetime.now()
        self.is_complete: bool = False
        
        # Track coverage
        self.skill_coverage: Dict[str, int] = {}  # skill -> times asked
    
    async def get_next_question(self) -> str:
        """Get the next interview question"""
        if self.is_complete:
            return "The interview has been completed. Thank you!"
        
        # Generate question using agent
        question = await self.agent.generate_question(
            chat_history=self.chat_history,
            topics_covered=self.topics_covered,
            difficulty_level=self.difficulty_level
        )
        
        self.current_question = question
        self.questions_asked.append(question)
        self.question_count += 1
        
        # Add to chat history
        self.chat_history.append({
            "role": "interviewer",
            "content": question,
            "timestamp": datetime.now().isoformat()
        })
        
        return question
    
    async def process_answer(self, answer: str) -> Dict[str, Any]:
        """Process candidate's answer"""
        if not self.current_question:
            raise ValueError("No active question. Call get_next_question first.")
        
        # Store question we are answering and clear it from state
        question_answered = self.current_question
        self.current_question = None
        
        # Add answer to chat history
        self.chat_history.append({
            "role": "candidate",
            "content": answer,
            "timestamp": datetime.now().isoformat()
        })
        
        # Evaluate answer
        evaluation = await self.agent.evaluate_answer(
            question_answered,
            answer
        )
        
        # Calculate score (0-10)
        score = (
            evaluation["completeness"] * 2.5 +
            evaluation["relevance"] * 2.5 +
            evaluation["technical_depth"] * 3.0 +
            evaluation["communication_clarity"] * 2.0
        )
        
        self.scores.append(score)
        
        # Store answer with evaluation
        answer_data = {
            "question": question_answered,
            "answer": answer,
            "evaluation": evaluation,
            "score": score,
            "timestamp": datetime.now().isoformat()
        }
        self.answers.append(answer_data)
        
        # Update difficulty based on performance
        if score >= 8.0:
            self.difficulty_level = min(10.0, self.difficulty_level + 0.5)
        elif score <= 5.0:
            self.difficulty_level = max(3.0, self.difficulty_level - 0.5)
        
        # Detect topics covered (simple keyword extraction)
        topics = self._extract_topics(question_answered)
        self.topics_covered.extend(topics)
        
        # Check if interview should continue
        should_continue = self._should_continue_interview()
        
        result = {
            "answer_evaluated": True,
            "score": round(score, 2),
            "evaluation": evaluation,
            "difficulty_level": round(self.difficulty_level, 1),
            "question_count": self.question_count,
            "interview_complete": not should_continue
        }
        
        # Get next question if continuing
        if should_continue:
            next_question = await self.get_next_question()
            result["next_question"] = next_question
        else:
            self.is_complete = True
            result["message"] = "Interview completed. Generating report..."
        
        return result
    
    def _extract_topics(self, text: str) -> List[str]:
        """Extract topics from text (simplified)"""
        # Simple keyword-based topic extraction
        # In production, use NLP/NER
        keywords = [
            "python", "javascript", "react", "node", "sql", "database",
            "api", "backend", "frontend", "cloud", "aws", "docker",
            "testing", "agile", "scrum", "leadership", "team", "project"
        ]
        
        text_lower = text.lower()
        found_topics = [kw for kw in keywords if kw in text_lower]
        return found_topics[:3]  # Return up to 3 topics
    
    def _should_continue_interview(self) -> bool:
        """Determine if interview should continue"""
        # Stop if:
        # - Asked 12+ questions
        # - Asked 8+ questions AND have good coverage
        if self.question_count >= 12:
            return False
        if self.question_count >= 8 and len(set(self.topics_covered)) >= 5:
            return False
        return True
    
    async def generate_report(self) -> Dict[str, Any]:
        """Generate final interview report"""
        if not self.is_complete and self.question_count == 0:
            return {
                "error": "Interview not started or completed yet"
            }
        
        # Calculate overall scores
        avg_score = sum(self.scores) / len(self.scores) if self.scores else 0
        
        # Calculate category scores
        technical_scores = [a["evaluation"]["technical_depth"] * 10 for a in self.answers]
        communication_scores = [a["evaluation"]["communication_clarity"] * 10 for a in self.answers]
        
        technical_score = sum(technical_scores) / len(technical_scores) if technical_scores else 0
        communication_score = sum(communication_scores) / len(communication_scores) if communication_scores else 0
        
        # Determine strengths and weaknesses
        strengths = self._identify_strengths()
        weaknesses = self._identify_weaknesses()
        
        # Role fit assessment
        role_fit = self._assess_role_fit()
        
        # Hiring recommendation
        hire_recommendation = self._generate_recommendation(avg_score, technical_score, communication_score)
        
        report = {
            "session_id": self.session_id,
            "generated_at": datetime.now().isoformat(),
            "summary": {
                "total_questions": self.question_count,
                "total_answers": len(self.answers),
                "interview_duration_minutes": (datetime.now() - self.start_time).total_seconds() / 60
            },
            "scores": {
                "overall": round(avg_score, 2),
                "technical": round(technical_score, 2),
                "communication": round(communication_score, 2),
                "completeness": round(sum([a["evaluation"]["completeness"] * 10 for a in self.answers]) / len(self.answers), 2) if self.answers else 0,
                "relevance": round(sum([a["evaluation"]["relevance"] * 10 for a in self.answers]) / len(self.answers), 2) if self.answers else 0
            },
            "strengths": strengths,
            "weaknesses": weaknesses,
            "role_fit": role_fit,
            "recommendation": hire_recommendation,
            "topics_covered": list(set(self.topics_covered)),
            "detailed_answers": [
                {
                    "question": a["question"],
                    "answer": a["answer"],
                    "score": a["score"],
                    "evaluation": a["evaluation"]
                }
                for a in self.answers
            ]
        }
        
        return report
    
    def _identify_strengths(self) -> List[str]:
        """Identify candidate strengths"""
        strengths = []
        
        if not self.answers:
            return ["Insufficient data"]
        
        # High scoring answers indicate strengths
        high_scoring = [a for a in self.answers if a["score"] >= 8.0]
        
        if len(high_scoring) >= len(self.answers) * 0.6:
            strengths.append("Consistently strong performance across questions")
        
        # Check technical depth
        avg_tech_depth = sum([a["evaluation"]["technical_depth"] for a in self.answers]) / len(self.answers)
        if avg_tech_depth >= 0.8:
            strengths.append("Strong technical knowledge and depth")
        
        # Check communication
        avg_comm = sum([a["evaluation"]["communication_clarity"] for a in self.answers]) / len(self.answers)
        if avg_comm >= 0.8:
            strengths.append("Clear and effective communication")
        
        # Check completeness
        avg_completeness = sum([a["evaluation"]["completeness"] for a in self.answers]) / len(self.answers)
        if avg_completeness >= 0.8:
            strengths.append("Thorough and complete answers")
        
        if not strengths:
            strengths.append("Adequate performance with room for growth")
        
        return strengths
    
    def _identify_weaknesses(self) -> List[str]:
        """Identify candidate weaknesses"""
        weaknesses = []
        
        if not self.answers:
            return ["Insufficient data"]
        
        # Low scoring answers indicate weaknesses
        low_scoring = [a for a in self.answers if a["score"] < 6.0]
        
        if len(low_scoring) >= len(self.answers) * 0.4:
            weaknesses.append("Inconsistent performance across questions")
        
        # Check technical depth
        avg_tech_depth = sum([a["evaluation"]["technical_depth"] for a in self.answers]) / len(self.answers)
        if avg_tech_depth < 0.6:
            weaknesses.append("Limited technical depth in some areas")
        
        # Check communication
        avg_comm = sum([a["evaluation"]["communication_clarity"] for a in self.answers]) / len(self.answers)
        if avg_comm < 0.6:
            weaknesses.append("Communication clarity could be improved")
        
        # Check completeness
        avg_completeness = sum([a["evaluation"]["completeness"] for a in self.answers]) / len(self.answers)
        if avg_completeness < 0.6:
            weaknesses.append("Answers sometimes lack completeness")
        
        if not weaknesses:
            weaknesses.append("Minor areas for improvement")
        
        return weaknesses
    
    def _assess_role_fit(self) -> Dict[str, Any]:
        """Assess how well candidate fits the role"""
        if not self.answers:
            return {"score": 0, "assessment": "Insufficient data"}
        
        # Simple role fit calculation
        avg_score = sum(self.scores) / len(self.scores)
        
        if avg_score >= 8.0:
            fit_score = 0.9
            assessment = "Excellent fit for the role"
        elif avg_score >= 7.0:
            fit_score = 0.75
            assessment = "Good fit for the role"
        elif avg_score >= 6.0:
            fit_score = 0.6
            assessment = "Moderate fit, may need additional training"
        else:
            fit_score = 0.4
            assessment = "Limited fit, significant gaps identified"
        
        return {
            "score": round(fit_score, 2),
            "assessment": assessment
        }
    
    def _generate_recommendation(self, avg_score: float, technical_score: float, 
                                communication_score: float) -> Dict[str, Any]:
        """Generate hiring recommendation"""
        if avg_score >= 8.0 and technical_score >= 8.0:
            recommendation = "Strong Hire"
            confidence = "High"
        elif avg_score >= 7.0:
            recommendation = "Hire"
            confidence = "Medium"
        elif avg_score >= 6.0:
            recommendation = "Hire with Reservations"
            confidence = "Medium"
        else:
            recommendation = "No Hire"
            confidence = "High"
        
        return {
            "recommendation": recommendation,
            "confidence": confidence,
            "reasoning": f"Overall score: {avg_score:.1f}/10, Technical: {technical_score:.1f}/10, Communication: {communication_score:.1f}/10"
        }


