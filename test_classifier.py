from app.classifier import classify_question

questions = [
    ("Hi Vardman, thanks for joining today.", "iOS Software Engineer"),
    ("Can you explain memory management in Swift?", "iOS Software Engineer"),
    ("Have you worked with async await?", "iOS Software Engineer"),
    ("How do you set up a CI/CD pipeline in Jenkins?", "iOS Software Engineer"),
    ("What is a neural network?", "iOS Software Engineer"),
]

for question, role in questions:
    result = classify_question(question, role)
    print(f"\nQ: {question}")
    print(f"→ {result}")
