from pydantic import BaseModel
from typing import List, Optional

class MessageRequest(BaseModel):
    text: str

class ScamResponse(BaseModel):
    verdict: str
    confidence: int
    red_flags: List[str]
    advice: str
    reasoning: Optional[str] = None