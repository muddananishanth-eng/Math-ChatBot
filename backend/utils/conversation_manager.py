
from typing import Dict, List, Optional
from app.models import Message, ConversationState, MessageRole
import uuid


class ConversationSession:
    def __init__(self, conversation_id: Optional[str] = None):
        self.conversation_id = conversation_id or str(uuid.uuid4())
        self.state = ConversationState.INITIAL
        self.messages: List[Message] = []
        self.current_question: Optional[str] = None
        self.refined_question: Optional[str] = None
        self.validation_attempts: int = 0

    def add_message(self, role: MessageRole, content: str):
        self.messages.append(
            Message(role=role, content=content)
        )

    def update_state(self, new_state: ConversationState):
        self.state = new_state

    def get_history(self) -> List[Message]:
        return self.messages

    def reset(self):
        self.state = ConversationState.INITIAL
        self.messages = []
        self.current_question = None
        self.refined_question = None
        self.validation_attempts = 0


class ConversationManager:
    def __init__(self):
        self.sessions: Dict[str, ConversationSession] = {}

    def create_session(self) -> ConversationSession:
        session = ConversationSession()
        self.sessions[session.conversation_id] = session
        return session

    def get_session(self, conversation_id: str) -> Optional[ConversationSession]:
        return self.sessions.get(conversation_id)

    def get_or_create_session(self, conversation_id: Optional[str] = None) -> ConversationSession:
        if conversation_id and conversation_id in self.sessions:
            return self.sessions[conversation_id]
        return self.create_session()

    def delete_session(self, conversation_id: str):
        if conversation_id in self.sessions:
            del self.sessions[conversation_id]
