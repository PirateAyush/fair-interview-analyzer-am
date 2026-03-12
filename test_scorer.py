from app.scorer import score_candidate, score_interviewer, calculate_fairness

qa_analyses = [
    {"question": "Hi Vardman", "is_technical": False, "seniority_level": "NA", "answer_score": 0, "domain": "General", "is_relevant": False},
    {"question": "Explain memory management in Swift?", "is_technical": True, "seniority_level": "Mid", "answer_score": 7, "domain": "Software Engineering", "is_relevant": True},
    {"question": "Have you worked with async await?", "is_technical": True, "seniority_level": "Mid", "answer_score": 5, "domain": "Software Engineering", "is_relevant": True},
    {"question": "Set up CI/CD pipeline in Jenkins?", "is_technical": True, "seniority_level": "Senior", "answer_score": 3, "domain": "DevOps", "is_relevant": False},
    {"question": "What is a neural network?", "is_technical": True, "seniority_level": "Senior", "answer_score": 2, "domain": "Data Science", "is_relevant": False},
]

candidate_result = score_candidate(qa_analyses, "Junior")
interviewer_result = score_interviewer(qa_analyses, "iOS Software Engineer")
fairness = calculate_fairness(
    candidate_result["candidate_score"],
    interviewer_result["interviewer_score"],
    qa_analyses,
    "Junior"
)

print("=== CANDIDATE SCORE ===")
print(f"Score: {candidate_result['candidate_score']}/100")
for b in candidate_result["breakdown"]:
    print(f"  → {b['reason']} | Points: {b['points']} | Answer: {b['answer_score']}/10")

print("\n=== INTERVIEWER SCORE ===")
print(f"Score: {interviewer_result['interviewer_score']}/100")
print(f"Relevant: {interviewer_result['relevant_questions']}/{interviewer_result['total_questions']}")
for b in interviewer_result["breakdown"]:
    print(f"  ⚠ {b['issue']}")

print(f"\n=== FAIRNESS SCORE ===")
print(f"Score: {fairness}/100")
