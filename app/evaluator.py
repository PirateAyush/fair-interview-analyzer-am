import requests
import json
import time

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "llama3"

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
            response = requests.post(OLLAMA_URL, json=payload, timeout=300)
            raw = response.json().get("response", "").strip()

            if not raw:
                print(f"[Evaluator] Empty response, retrying ({attempt+1}/3)...")
                time.sleep(2)
                continue

            start = raw.find("{")
            end = raw.rfind("}") + 1

            if start == -1 or end == 0:
                print(f"[Evaluator] No JSON found, retrying ({attempt+1}/3)...")
                time.sleep(2)
                continue

            return json.loads(raw[start:end])

        except json.JSONDecodeError:
            print(f"[Evaluator] JSON parse error, retrying ({attempt+1}/3)...")
            time.sleep(2)
        except Exception as e:
            print(f"[Evaluator Error] {e}")
            time.sleep(2)

    return {"score": 0, "answer_level": "Unknown", "feedback": "Could not evaluate answer."}

