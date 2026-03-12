from app.evaluator import evaluate_answer

qa_tests = [
    (
        "Can you explain memory management in Swift?",
        "Swift uses ARC, Automatic Reference Counting. We use weak and unowned to avoid retain cycles.",
        "Mid",
        "iOS Software Engineer"
    ),
    (
        "Have you worked with async await?",
        "Yes I have used async await for API calls.",
        "Mid",
        "iOS Software Engineer"
    ),
]

for question, answer, level, role in qa_tests:
    result = evaluate_answer(question, answer, level, role)
    print(f"\nQ: {question}")
    print(f"A: {answer}")
    print(f"→ {result}")
