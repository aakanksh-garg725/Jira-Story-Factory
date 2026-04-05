from pydantic import BaseModel, Field
from schemas.jira import Epic

class ConversationMessage(BaseModel):
    role: str = Field(description="Either 'User' or 'AI'")
    message: str = Field("The message content")

class AgentState(BaseModel):
    # User Input
    jira_project_key: str | None = None
    feature_description: str | None = None

    # Validation
    needs_clarification: bool = False
    clarification_question: str | None = None
    clarification_response: str | None = None

    # Progress Tracking
    current_step: str | None = None
    is_complete: bool = False

    # Generated Epics & Stories
    epics: list[Epic] = Field(default_factory=list)

    # Conversation History
    conversation_history: list[ConversationMessage] = Field(default_factory=list)

    # Error Tracking
    errors: list[str] = Field(default_factory=list)
    last_error: str | None = None

    def add_message(self, role: str, message: str):
        self.conversation_history.append(ConversationMessage(role=role, message=message))

    def add_error(self, error: str):
        self.errors.append(error)
        self.last_error = error

    def set_step(self, step: str):
        self.current_step = step

    def build_final_description(self) -> str:
        if self.needs_clarification:
            return f"{self.feature_description}. Additional information: {self.clarification_response}"
        return self.feature_description