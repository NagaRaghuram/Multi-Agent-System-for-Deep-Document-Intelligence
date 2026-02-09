from abc import ABC, abstractmethod
from src.core.memory import MemoryManager
from src.utils.llm import call_llm

class BaseAgent(ABC):
    def __init__(self, memory_manager: MemoryManager):
        self.memory = memory_manager

    def _get_shared_context(self) -> str:
        if self.memory is None:
            return "{}"
        return self.memory.get_context_json()

    @abstractmethod
    def get_system_prompt(self) -> str:
        pass

    def run(self, chunk: str) -> str:
        """
        Executes the agent logic:
        1. Hydrate System Prompt with Shared Memory
        2. Call LLM with the Chunk
        """
        system_prompt = self.get_system_prompt()
        context_json = self._get_shared_context()
        
        # Inject context into placeholder if exists, else append
        if "{{SHARED_MEMORY_JSON}}" in system_prompt:
            hydrated_prompt = system_prompt.replace("{{SHARED_MEMORY_JSON}}", context_json)
        else:
            hydrated_prompt = f"{system_prompt}\n\nSHARED CONTEXT:\n{context_json}"
            
        return call_llm(hydrated_prompt, chunk)
