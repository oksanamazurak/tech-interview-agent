from pydantic import BaseModel
from typing import Literal


class InterviewScore(BaseModel):
    knowledge: int      # 1–5
    depth: int          # 1–5
    communication: int  # 1–5
    level: Literal["Junior", "Middle", "Senior"]
    feedback: str
