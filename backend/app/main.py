from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.models import (
    UserInput, ChatResponse, ConversationState, MessageRole
)

from utils.validator import QuestionValidator
from utils.refiner import QuestionRefiner
from utils.similarity_checker import SimilarityChecker
from utils.conversation_manager import ConversationManager
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Math Chatbot Backend - Fixed")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

conversation_manager = ConversationManager()
validator = QuestionValidator()
refiner = QuestionRefiner()
similarity = SimilarityChecker()

@app.get("/")
def health():
    return {"status": "ok"}

@app.post("/ask", response_model=ChatResponse)
def ask(payload: UserInput):
    session = conversation_manager.get_or_create_session(payload.conversation_id)
    session.add_message(MessageRole.USER, payload.message)
    session.current_question = payload.message

    validation = validator.validate(payload.message)

    if not validation.is_valid:
        session.update_state(ConversationState.VALIDATING)
        session.validation_attempts += 1
        session.add_message(MessageRole.ASSISTANT, validation.reason)
        return ChatResponse(
            message=validation.reason,
            state=session.state,
            conversation_id=session.conversation_id
        )

    session.update_state(ConversationState.REFINING)
    refined = refiner.refine(payload.message)
    session.refined_question = refined.refined_question
    session.add_message(MessageRole.ASSISTANT, "Question refined.")

    session.update_state(ConversationState.CHECKING_SIMILARITY)
    similars = similarity.find_similar(payload.message)
    session.add_message(MessageRole.ASSISTANT, f"Found {len(similars)} similar questions.")

    session.update_state(ConversationState.COMPLETE)
    final_msg = (
        f"Your question is valid.\n"
        f"Refined: {session.refined_question}\n"
        f"Similar questions found: {len(similars)}"
    )
    session.add_message(MessageRole.ASSISTANT, final_msg)

    return ChatResponse(
        message=final_msg,
        state=session.state,
        conversation_id=session.conversation_id,
        similar_questions=similars,
        refined_question=session.refined_question
    )

@app.post("/reset/{conversation_id}")
def reset(conversation_id: str):
    conversation_manager.delete_session(conversation_id)
    return {"message": "Session reset successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
