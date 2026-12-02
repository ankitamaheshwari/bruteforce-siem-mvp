from pydantic import BaseModel, Field
from typing import Literal
class ApprovalDecision(BaseModel):
    decision: Literal["approved", "rejected"]
    reviewer: str = Field(min_length=2, max_length=128)
    comment: str = Field(default="", max_length=2000)
