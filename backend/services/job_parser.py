from typing import Optional


class JobDescriptionParser:
    """Parse and structure job description"""
    
    def parse(self, jd_text: str, company_name: Optional[str] = None, 
              role_title: Optional[str] = None) -> dict:
        """Parse job description text into structured format"""
        return {
            "text": jd_text,
            "company_name": company_name or "Unknown Company",
            "role_title": role_title or "Unknown Role",
            "parsed_at": None  # Could add NLP parsing here
        }


