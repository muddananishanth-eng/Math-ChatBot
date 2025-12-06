from pydantic import BaseModel
from typing import List, Optional
from enum import Enum

# -------------------------------
# Conversation State Machine
# -------------------------------
class ConversationState(str, Enum):
    INITIAL = "initial"
    VALIDATING = "validating"
    REFINING = "refining"
    CHECKING_SIMILARITY = "checking_similarity"
    COMPLETE = "complete"


# -------------------------------
# Message Role
# -------------------------------
class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


# -------------------------------
# Message Object
# -------------------------------
class Message(BaseModel):
    role: MessageRole
    content: str


# -------------------------------
# Validation Model
# -------------------------------
class ValidationResult(BaseModel):
    is_valid: bool
    reason: str


# -------------------------------
# Refinement Result
# -------------------------------
class RefinementResult(BaseModel):
    refined_question: str
    improvements: List[str]


# -------------------------------
# Similar Question Model
# -------------------------------
class SimilarQuestion(BaseModel):
    id: Optional[str]
    question: str
    score: float


# -------------------------------
# User Input to /ask
# -------------------------------
class UserInput(BaseModel):
    message: str
    conversation_id: Optional[str] = None


# -------------------------------
# Chat Response from /ask
# -------------------------------
class ChatResponse(BaseModel):
    message: str
    state: ConversationState
    conversation_id: str

    similar_questions: Optional[List[SimilarQuestion]] = None
    refined_question: Optional[str] = None

    messages: Optional[List[Message]] = None
