from typing import List, Optional, Literal, Dict
from pydantic import BaseModel, Field

# --- Shared Memory Schemas ---

class DocumentMetadata(BaseModel):
    filename: str
    ingestion_date: str
    detected_type: str = "Unknown"

class GlobalEntity(BaseModel):
    name: str
    type: str = "Entity"
    role: Optional[str] = None
    description: Optional[str] = None

class SharedContext(BaseModel):
    """
    The Read-Only Memory object injected into every agent.
    """
    document_metadata: DocumentMetadata
    global_entities: List[GlobalEntity] = Field(default_factory=list)
    temporal_context: Dict[str, str] = Field(default_factory=dict, description="e.g. {'fiscal_year': '2024'}")
    glossary: Dict[str, str] = Field(default_factory=dict)

# --- Agent Output Schemas ---

class ActionItem(BaseModel):
    description: str
    owner: Optional[str] = None
    deadline: Optional[str] = None
    dependencies: List[str] = Field(default_factory=list)
    confidence: Literal["High", "Medium", "Low"] = "High"
    source_text: Optional[str] = None

class RiskItem(BaseModel):
    type: Literal["Risk", "Open Question"]
    description: str
    impact: Literal["High", "Medium", "Low"]
    trigger_text: Optional[str] = None

class SummarySection(BaseModel):
    intent: str
    key_decisions: List[str]
    constraints: List[str]
    narrative: str

# --- Final Output Schema ---

class FinalOutput(BaseModel):
    meta: DocumentMetadata
    summary: SummarySection
    actions: List[ActionItem]
    risks: List[RiskItem]
