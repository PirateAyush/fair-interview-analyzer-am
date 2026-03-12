from pydantic import BaseModel
from typing import List, Tuple

class TranscriptEntry(BaseModel):
    speaker: str
    role: str  # "Interviewer" or "Candidate"
    text: str

def parse_transcript(content: str, interviewer_name: str, candidate_name: str) -> List[TranscriptEntry]:
    entries = []
    interviewer_clean = interviewer_name.strip().lower()
    candidate_clean = candidate_name.strip().lower()

    for line in content.splitlines():
        line = line.strip()
        if not line:
            continue
        if ":" not in line:
            continue

        speaker, _, text = line.partition(":")
        speaker = speaker.strip()
        text = text.strip()

        if not text:
            continue

        speaker_lower = speaker.lower()
        if speaker_lower == interviewer_clean:
            role = "Interviewer"
        elif speaker_lower == candidate_clean:
            role = "Candidate"
        else:
            continue  # skip unknown speakers

        entries.append(TranscriptEntry(speaker=speaker, role=role, text=text))

    return entries

def extract_qa_pairs(entries: List[TranscriptEntry]) -> List[Tuple[str, str]]:
    qa_pairs = []
    i = 0
    while i < len(entries):
        if entries[i].role == "Interviewer":
            question = entries[i].text
            answer = ""
            j = i + 1
            while j < len(entries) and entries[j].role == "Candidate":
                answer += " " + entries[j].text
                j += 1
            if answer.strip():
                qa_pairs.append((question.strip(), answer.strip()))
            i = j
        else:
            i += 1
    return qa_pairs
