from pydantic import BaseModel
from typing import Optional, Literal

class NextResponse(BaseModel):
    mode: Literal["learning", "consolidation"]
    node_type: Literal["ChildTopic", "Principle"]
    node_name: str
    content: str                     # LLM-generated summary or principle content
    question: str                    # The actual question to display
    category: Literal["crystallized", "procedural"]
    plasticity_score: float
    session_id: str

class SubmitResponse(BaseModel):
    user_id: str
    node_name: str
    node_type: str
    user_response: str
    score: float
    latency: float
    confidence: Optional[float] = None
    like_dislike: Optional[str] = None
    easy_hard: Optional[str] = None