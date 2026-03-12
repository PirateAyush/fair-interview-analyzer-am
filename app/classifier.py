import requests
import json
import time

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "llama3"

GREETING_PATTERNS = [
    "thank", "hello", "hi ", "good morning", "good afternoon",
    "nice to meet", "welcome", "how are you", "introduce yourself",
    "tell me about yourself", "do you have any questions"
]

ML_KEYWORDS = [
    "gradient descent", "neural network", "machine learning", "deep learning",
    "backpropagation", "loss function", "training data", "overfitting",
    "random forest", "naive bayes", "regression", "classification model"
]

DEVOPS_KEYWORDS = [
    "kubernetes", "docker swarm", "jenkins", "ci/cd pipeline", "terraform",
    "ansible", "helm chart", "prometheus", "grafana"
]

def is_greeting(text: str) -> bool:
    t = text.lower().strip()
    return any(t.startswith(p) or p in t[:40] for p in GREETING_PATTERNS)

def is_off_role(question: str, applied_role: str) -> bool:
    q = question.lower()
    role = applied_role.lower()
    if "data" not in role and "ml" not in role and "machine" not in role:
        if any(kw in q for kw in ML_KEYWORDS):
            return True
    if "devops" not in role and "infra" not in role and "cloud" not in role:
        if any(kw in q for kw in DEVOPS_KEYWORDS):
            return True
    return False

def classify_question(question: str, applied_role: str) -> dict:
    if is_greeting(question):
        return {
            "domain": "General",
            "seniority_level": "NA",
            "is_relevant": False,
            "is_technical": False
        }

    if is_off_role(question, applied_role):
        return {
            "domain": "Data Science" if any(kw in question.lower() for kw in ML_KEYWORDS) else "DevOps",
            "seniority_level": "Mid",
            "is_relevant": False,
            "is_technical": True
        }

    prompt = f"""You are a strict interview question classifier.

Applied Role: {applied_role}
Question: {question}

Task: Classify strictly. is_relevant must be true ONLY if the question directly tests skills needed for "{applied_role}".

Examples for "iOS Software Engineer":
- "Explain ARC in Swift" -> is_relevant: true
- "Set up Jenkins CI/CD" -> is_relevant: false
- "What is a neural network" -> is_relevant: false
- "Explain REST API" -> is_relevant: true

Seniority rules:
- Junior = basic definitions, simple concepts
- Mid = practical usage, real projects
- Senior = architecture, optimization, edge cases

Respond ONLY with this JSON (no extra text):
{{"domain": "Software Engineering|DevOps|Data Science|HR|General", "seniority_level": "Junior|Mid|Senior", "is_relevant": true|false, "is_technical": true|false}}"""

    payload = {"model": MODEL, "prompt": prompt, "stream": False}

    for attempt in range(3):
        try:
            response = requests.post(OLLAMA_URL, json=payload, timeout=300)
            raw = response.json().get("response", "").strip()

            if not raw:
                print(f"[Classifier] Empty response, retrying ({attempt+1}/3)...")
                time.sleep(2)
                continue

            start = raw.find("{")
            end = raw.rfind("}") + 1

            if start == -1 or end == 0:
                print(f"[Classifier] No JSON found, retrying ({attempt+1}/3)...")
                time.sleep(2)
                continue

            result = json.loads(raw[start:end])

            if result.get("is_technical") and result.get("seniority_level") == "NA":
                result["seniority_level"] = "Mid"

            return result

        except json.JSONDecodeError:
            print(f"[Classifier] JSON parse error, retrying ({attempt+1}/3)...")
            time.sleep(2)
        except Exception as e:
            print(f"[Classifier Error] {e}")
            time.sleep(2)

    return {"domain": "Unknown", "seniority_level": "Mid", "is_relevant": False, "is_technical": False}

