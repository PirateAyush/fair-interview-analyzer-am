from pydantic import BaseModel
from typing import List, Optional

class TranscriptEntry(BaseModel):
    speaker: str           # "Interviewer" or "Candidate"
    text: str              # What they said
    timestamp: Optional[str] = None

class QuestionAnalysis(BaseModel):
    question: str
    answer: str
    domain: str            # "Software Engineering", "DevOps", "Data Science", "HR", "Unknown"
    seniority_level: str   # "Junior", "Mid", "Senior"
    answer_score: float    # 0-10
    is_relevant: bool      # relevant to applied role?

class InterviewReport(BaseModel):
    candidate_name: Optional[str] = "Candidate"
    applied_role: str
    candidate_level: str   # "Junior", "Mid", "Senior"
    candidate_score: float
    interviewer_score: float
    fairness_score: float
    hire_recommendation: str   # "Hire", "Maybe", "No Hire"
    summary: str
    question_analyses: List[QuestionAnalysis]
