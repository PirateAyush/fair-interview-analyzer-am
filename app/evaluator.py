# import requests
# import json
# import time

# OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
# MODEL = "llama3"

# POST DEPLOYMENT
import json
from app.llm import call_llm

def evaluate_answer(question: str, answer: str, seniority_level: str, applied_role: str) -> dict:
    prompt = f"""Rate this interview answer. Respond ONLY in JSON.

Role: {applied_role} ({seniority_level} level)
Q: {question}
A: {answer}

JSON fields:
- "score": 0-10
- "answer_level": "Junior", "Mid", or "Senior"
- "feedback": one sentence

{{"score": ..., "answer_level": "...", "feedback": "..."}}"""

    payload = {"model": MODEL, "prompt": prompt, "stream": False}

    for attempt in range(3):
        try:
            raw = call_llm(prompt)
            start = raw.find("{")
            end = raw.rfind("}") + 1
            return json.loads(raw[start:end])
        except Exception as e:
            print(f"[Evaluator Error] {e}")
            return {"score": 0, "answer_level": "Unknown", "feedback": "Could not evaluate answer."}


    return {"score": 0, "answer_level": "Unknown", "feedback": "Could not evaluate answer."}

