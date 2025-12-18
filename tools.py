from typing import Dict


def score_answer(answer: str) -> Dict[str, int]:
    length = len(answer.split())

    return {
        "knowledge": min(5, max(1, length // 20)),
        "depth": min(5, max(1, length // 25)),
        "communication": min(5, max(1, length // 30)),
    }


def decide_next_step(scores: Dict[str, int]) -> str:
    avg = sum(scores.values()) / len(scores)

    if avg < 2:
        return "ask_basic_followup"
    elif avg < 4:
        return "ask_deeper_followup"
    else:
        return "increase_difficulty"
