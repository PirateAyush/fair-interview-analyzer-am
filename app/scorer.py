from typing import List, Dict

# Points configuration
POINTS = {
    "correct_expected_level": 10,      # answered correctly at expected level
    "correct_above_level": 10,         # junior answered senior question correctly (bonus)
    "correct_below_level": 6,          # senior answered junior question correctly (normal)
    "wrong_expected_level": -8,        # wrong at expected level
    "wrong_above_level": 0,            # junior failed senior question (no penalty)
    "wrong_below_level": -12,          # senior failed junior question (heavy penalty)
    "irrelevant_question_penalty": -5, # interviewer asked off-role question
    "repeated_domain_penalty": -3,     # interviewer asked too many same-domain questions
}

PASS_SCORE_THRESHOLD = 5  # min score out of 10 to count as "answered"

def get_level_rank(level: str) -> int:
    return {"Junior": 1, "Mid": 2, "Senior": 3}.get(level, 2)

def score_candidate(qa_analyses: List[Dict], candidate_level: str) -> Dict:
    """
    Scores the candidate based on asymmetric penalty/bonus rules.
    """
    total_score = 0
    max_possible = 0
    breakdown = []

    for qa in qa_analyses:
        if not qa.get("is_technical", False):
            continue  # skip greetings/small talk

        question_level = qa.get("seniority_level", "Mid")
        answer_score = qa.get("answer_score", 0)  # 0-10 from evaluator
        answered_well = answer_score >= PASS_SCORE_THRESHOLD

        c_rank = get_level_rank(candidate_level)
        q_rank = get_level_rank(question_level)

        if answered_well:
            if q_rank > c_rank:
                points = POINTS["correct_above_level"]
                reason = f"Bonus: {candidate_level} candidate answered {question_level} question"
            elif q_rank < c_rank:
                points = POINTS["correct_below_level"]
                reason = f"Expected: {candidate_level} candidate answered {question_level} question"
            else:
                points = POINTS["correct_expected_level"]
                reason = f"Correct at expected {question_level} level"
        else:
            if q_rank > c_rank:
                points = POINTS["wrong_above_level"]
                reason = f"No penalty: {candidate_level} failed {question_level} question (too hard)"
            elif q_rank < c_rank:
                points = POINTS["wrong_below_level"]
                reason = f"Penalty: {candidate_level} failed easy {question_level} question"
            else:
                points = POINTS["wrong_expected_level"]
                reason = f"Failed expected {question_level} level question"

        max_possible += POINTS["correct_expected_level"]
        total_score += points
        breakdown.append({
            "question": qa.get("question", ""),
            "points": points,
            "reason": reason,
            "answer_score": answer_score
        })

    # Normalize to 0-100
    final_score = round((total_score / max_possible) * 100, 2) if max_possible > 0 else 0
    final_score = max(0, min(100, final_score))  # clamp 0-100

    return {
        "candidate_score": final_score,
        "total_raw": total_score,
        "max_possible": max_possible,
        "breakdown": breakdown
    }


def score_interviewer(qa_analyses: List[Dict], applied_role: str) -> Dict:
    """
    Scores the interviewer based on question quality and fairness.
    """
    total_questions = 0
    relevant_count = 0
    irrelevant_count = 0
    domain_counts = {}
    penalties = 0
    breakdown = []

    for qa in qa_analyses:
        if not qa.get("is_technical", False):
            continue

        total_questions += 1
        domain = qa.get("domain", "Unknown")
        is_relevant = qa.get("is_relevant", False)

        domain_counts[domain] = domain_counts.get(domain, 0) + 1

        if is_relevant:
            relevant_count += 1
        else:
            irrelevant_count += 1
            penalties += abs(POINTS["irrelevant_question_penalty"])
            breakdown.append({
                "issue": f"Irrelevant question asked: '{qa.get('question', '')[:60]}...'",
                "penalty": POINTS["irrelevant_question_penalty"]
            })

    # Penalize if any domain asked more than 60% of questions (too repetitive)
    for domain, count in domain_counts.items():
        if total_questions > 0 and (count / total_questions) > 0.6:
            penalties += abs(POINTS["repeated_domain_penalty"])
            breakdown.append({
                "issue": f"Too many {domain} questions ({count}/{total_questions})",
                "penalty": POINTS["repeated_domain_penalty"]
            })

    # Base score from relevance ratio
    relevance_ratio = (relevant_count / total_questions) if total_questions > 0 else 0
    base_score = relevance_ratio * 100
    final_score = max(0, min(100, round(base_score - penalties, 2)))

    return {
        "interviewer_score": final_score,
        "total_questions": total_questions,
        "relevant_questions": relevant_count,
        "irrelevant_questions": irrelevant_count,
        "domain_distribution": domain_counts,
        "breakdown": breakdown
    }


def calculate_fairness(candidate_score: float, interviewer_score: float, qa_analyses: List[Dict], candidate_level: str) -> float:
    """
    Calculates overall interview fairness score (0-100).
    """
    # Fairness is driven by interviewer score primarily
    # but also checks if seniority mismatch was too high
    total = len([q for q in qa_analyses if q.get("is_technical")])
    if total == 0:
        return 0

    mismatch_count = 0
    for qa in qa_analyses:
        if not qa.get("is_technical"):
            continue
        q_rank = get_level_rank(qa.get("seniority_level", "Mid"))
        c_rank = get_level_rank(candidate_level)
        if abs(q_rank - c_rank) > 1:
            mismatch_count += 1

    mismatch_penalty = (mismatch_count / total) * 30
    fairness = round((interviewer_score * 0.7) + ((100 - mismatch_penalty) * 0.3), 2)
    return max(0, min(100, fairness))
