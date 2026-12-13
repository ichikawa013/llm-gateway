from pydantic import BaseModel, ConfigDict, ValidationError

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    model_config = ConfigDict(
            extra='allow'
        )
    
    model: str
    messages: list[ChatMessage]
    stream: bool = False
    
