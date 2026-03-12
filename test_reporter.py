from app.reporter import generate_report

qa_analyses = [
    {"question": "Explain memory management in Swift?", "is_technical": True, "seniority_level": "Mid", "answer_score": 7, "domain": "Software Engineering", "is_relevant": True},
    {"question": "Have you worked with async await?", "is_technical": True, "seniority_level": "Mid", "answer_score": 5, "domain": "Software Engineering", "is_relevant": True},
    {"question": "Set up CI/CD pipeline in Jenkins?", "is_technical": True, "seniority_level": "Senior", "answer_score": 3, "domain": "DevOps", "is_relevant": False},
    {"question": "What is a neural network?", "is_technical": True, "seniority_level": "Senior", "answer_score": 2, "domain": "Data Science", "is_relevant": False},
]

report = generate_report(
    applied_role="iOS Software Engineer",
    candidate_level="Junior",
    candidate_score=75.0,
    interviewer_score=40.0,
    fairness_score=53.5,
    qa_analyses=qa_analyses,
    candidate_name="Vardman Sidhu"
)

print("=" * 50)
print(f"Candidate     : {report['candidate_name']}")
print(f"Role          : {report['applied_role']} ({report['candidate_level']})")
print(f"Candidate     : {report['candidate_score']}/100")
print(f"Interviewer   : {report['interviewer_score']}/100")
print(f"Fairness      : {report['fairness_score']}/100")
print(f"Recommendation: {report['hire_recommendation']}")
print("=" * 50)
print("\nSUMMARY:")
print(report['summary'])
