from app.parser import parse_transcript, extract_qa_pairs

sample = """
Rahul Mehta: Hi Vardman, thanks for joining today.
Vardman Sidhu: Thank you, happy to be here.
Rahul Mehta: Can you explain memory management in Swift?
Vardman Sidhu: Swift uses ARC, Automatic Reference Counting.
Vardman Sidhu: We use weak and unowned to avoid retain cycles.
Rahul Mehta: Have you worked with async await?
Vardman Sidhu: Yes I have used async await for API calls.
"""

entries = parse_transcript(sample, interviewer_name="Rahul", candidate_name="Vardman")
print("=== PARSED ENTRIES ===")
for e in entries:
    print(f"[{e.speaker}]: {e.text}")

print("\n=== Q&A PAIRS ===")
pairs = extract_qa_pairs(entries)
for i, (q, a) in enumerate(pairs, 1):
    print(f"\nQ{i}: {q}")
    print(f"A{i}: {a}")
