import requests
import json

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "llama3"

def get_hire_recommendation(candidate_score: float, fairness_score: float) -> str:
    if fairness_score < 40:
        return "Inconclusive (Unfair Interview)"
    if candidate_score >= 70:
        return "Hire"
    elif candidate_score >= 45:
        return "Maybe"
    else:
        return "No Hire"

def generate_report(
    applied_role: str,
    candidate_level: str,
    candidate_score: float,
    interviewer_score: float,
    fairness_score: float,
    qa_analyses: list,
    candidate_name: str = "Candidate"
) -> dict:

    hire = get_hire_recommendation(candidate_score, fairness_score)

    # Build short context for LLM summary
    qa_summary = ""
    for qa in qa_analyses:
        if qa.get("is_technical"):
            qa_summary += f"- Q: {qa['question'][:80]} | Score: {qa.get('answer_score', 0)}/10 | Domain: {qa.get('domain')} | Relevant: {qa.get('is_relevant')}\n"

    prompt = f"""You are a hiring analyst. Write a short interview summary report.

Candidate: {candidate_name}
Applied Role: {applied_role} ({candidate_level} level)
Candidate Score: {candidate_score}/100
Interviewer Score: {interviewer_score}/100
Fairness Score: {fairness_score}/100
Hire Recommendation: {hire}

Q&A Overview:
{qa_summary}

Write 3-4 sentences covering:
1. Candidate strengths and weaknesses
2. Interviewer quality (were questions fair and relevant?)
3. Final hire recommendation with reasoning

Be direct and professional. No bullet points."""

    payload = {"model": MODEL, "prompt": prompt, "stream": False}

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=120)
        summary = response.json().get("response", "").strip()
    except Exception as e:
        print(f"[Reporter Error] {e}")
        summary = "Could not generate summary."

    return {
        "candidate_name": candidate_name,
        "applied_role": applied_role,
        "candidate_level": candidate_level,
        "candidate_score": candidate_score,
        "interviewer_score": interviewer_score,
        "fairness_score": fairness_score,
        "hire_recommendation": hire,
        "summary": summary,
        "question_analyses": qa_analyses
    }
