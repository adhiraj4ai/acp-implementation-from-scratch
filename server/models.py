from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from enum import Enum

class EnvelopeHeader(BaseModel):
    id: str
    timestamp: str
    sender: str
    recipient: str
    message_type: str

class Envelope(BaseModel):
    header: EnvelopeHeader
    payload: Dict[str, Any]

class DiscoveryResponse(BaseModel):
    agent_id: str
    capabilities: List[str]
    endpoints: Dict[str, str]

class RunState(str, Enum):
    CREATED = "created"
    IN_PROGRESS = "in-progress"
    COMPLETED = "completed"
    FAILED = "failed"

class RunStatus(BaseModel):
    run_id: str
    state: RunState
    result: Optional[Any] = None
    error: Optional[str] = None

class AgentRegistration(BaseModel):
    name: str
    url: str
    capabilities: List[str]
