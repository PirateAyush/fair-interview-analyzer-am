from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from app.parser import parse_transcript, extract_qa_pairs
from app.classifier import classify_question
from app.evaluator import evaluate_answer
from app.scorer import score_candidate, score_interviewer, calculate_fairness
from app.reporter import generate_report

app = FastAPI(title="Fair Interview Analyzer")

def decode_content(raw_bytes: bytes) -> str:
    try:
        content = raw_bytes.decode("utf-8-sig")
    except Exception:
        content = raw_bytes.decode("latin-1")
    # Fix all possible newline variations
    content = content.replace('\r\n', '\n').replace('\r', '\n')
    # Fix literal \n string (double backslash n)
    content = content.replace('\\n', '\n')
    # Fix any remaining double-escaped newlines
    while '\\n' in content:
        content = content.replace('\\n', '\n')
    return content

@app.get("/")
def root():
    return {"message": "Fair Interview Analyzer API is running"}

@app.get("/ui")
def ui():
    return FileResponse("app/static/index.html")

@app.post("/debug")
async def debug_transcript(
    file: UploadFile = File(...),
    interviewer_name: str = Form(...),
    candidate_name: str = Form(...)
):
    raw_bytes = await file.read()
    content = decode_content(raw_bytes)
    entries = parse_transcript(content, interviewer_name, candidate_name)
    pairs = extract_qa_pairs(entries)
    return JSONResponse(content={
        "filename": file.filename,
        "content_type": file.content_type,
        "raw_bytes_preview": str(raw_bytes[:100]),
        "decoded_preview": content[:300],
        "lines": content.splitlines()[:5],
        "entries_found": len(entries),
        "qa_pairs_found": len(pairs)
    })

@app.post("/analyze")
async def analyze_interview(
    file: UploadFile = File(...),
    interviewer_name: str = Form(...),
    candidate_name: str = Form(...),
    applied_role: str = Form(...),
    candidate_level: str = Form(...)
):
    print(f"\n{'='*50}")
    print(f"[START] Analyzing interview for {candidate_name}")

    raw_bytes = await file.read()
    content = decode_content(raw_bytes)

    print(f"[PARSER] File size: {len(raw_bytes)} bytes")
    print(f"[PARSER] First 3 lines:")
    for i, line in enumerate(content.splitlines()[:3]):
        print(f"  line{i+1}: {repr(line)}")

    entries = parse_transcript(content, interviewer_name, candidate_name)
    qa_pairs = extract_qa_pairs(entries)
    print(f"[PARSER] Found {len(entries)} entries, {len(qa_pairs)} Q&A pairs")

    if not qa_pairs:
        # Extra debug info
        print(f"[DEBUG] interviewer_name='{interviewer_name}' candidate_name='{candidate_name}'")
        print(f"[DEBUG] Total lines in file: {len(content.splitlines())}")
        return JSONResponse(status_code=400, content={"error": "No Q&A pairs found in transcript."})

    qa_analyses = []
    for idx, (question, answer) in enumerate(qa_pairs):
        print(f"\n[Q{idx+1}/{len(qa_pairs)}] Classifying: {question[:60]}...")
        classification = classify_question(question, applied_role)
        print(f"  -> domain={classification.get('domain')} | level={classification.get('seniority_level')} | technical={classification.get('is_technical')} | relevant={classification.get('is_relevant')}")

        if not classification.get("is_technical", False):
            print(f"  -> Skipped (not technical)")
            continue

        print(f"  -> Evaluating answer...")
        evaluation = evaluate_answer(
            question, answer,
            classification.get("seniority_level", "Mid"),
            applied_role
        )
        print(f"  -> score={evaluation.get('score')}/10 | level={evaluation.get('answer_level')}")

        qa_analyses.append({
            "question": question,
            "answer": answer,
            "domain": classification.get("domain", "Unknown"),
            "seniority_level": classification.get("seniority_level", "Mid"),
            "is_relevant": classification.get("is_relevant", False),
            "is_technical": True,
            "answer_score": evaluation.get("score", 0),
            "answer_level": evaluation.get("answer_level", "Unknown"),
            "feedback": evaluation.get("feedback", "")
        })

    if not qa_analyses:
        return JSONResponse(status_code=400, content={"error": "No technical questions found in transcript."})

    candidate_result = score_candidate(qa_analyses, candidate_level)
    interviewer_result = score_interviewer(qa_analyses, applied_role)
    fairness = calculate_fairness(
        candidate_result["candidate_score"],
        interviewer_result["interviewer_score"],
        qa_analyses,
        candidate_level
    )
    report = generate_report(
        applied_role=applied_role,
        candidate_level=candidate_level,
        candidate_score=candidate_result["candidate_score"],
        interviewer_score=interviewer_result["interviewer_score"],
        fairness_score=fairness,
        qa_analyses=qa_analyses,
        candidate_name=candidate_name
    )

    print(f"[DONE] Recommendation: {report['hire_recommendation']}")
    return JSONResponse(content=report)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
