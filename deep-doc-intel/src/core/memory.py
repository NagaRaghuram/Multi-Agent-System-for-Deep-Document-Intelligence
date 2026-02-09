import json
from src.core.types import SharedContext, DocumentMetadata, GlobalEntity

class MemoryManager:
    def __init__(self, metadata: DocumentMetadata):
        self._context = SharedContext(document_metadata=metadata)
        self._locked = False

    def add_entity(self, name: str, type: str, role: str = None):
        if self._locked:
            raise PermissionError("Memory is locked during Agent Execution Phase.")
        self._context.global_entities.append(GlobalEntity(name=name, type=type, role=role))

    def set_temporal_context(self, key: str, value: str):
        if self._locked:
             raise PermissionError("Memory is locked during Agent Execution Phase.")
        self._context.temporal_context[key] = value

    def lock(self):
        """Freeze memory before agents start."""
        self._locked = True

    def get_context_json(self) -> str:
        """Return the immutable JSON string for agent injection."""
        return self._context.json(indent=2)
