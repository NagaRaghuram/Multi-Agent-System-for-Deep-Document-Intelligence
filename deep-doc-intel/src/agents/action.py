from src.agents.base import BaseAgent
import json
from overrides import override

class ActionAgent(BaseAgent):
    def get_system_prompt(self) -> str:
        return """
You are an Action & Dependency Extraction Agent.
Your ONLY job is to identify actionable tasks from the text.

**Shared Memory**:
{{SHARED_MEMORY_JSON}}

**Rules**:
1. **Definition of a Task**: A clear instruction or commitment to do something.
2. **Ambiguity Resolution**:
   - If the tasks says "He will do it", check the Shared Memory or recent context to identify "He". If unsure, mark Owner as "Unclear".
   - If the date is "next Friday", calculate the exact date based on `temporal_context` in Shared Memory.
3. **Dependencies**:
   - If a task implies it cannot start until another event finishes, log that as a Dependency.

**Output Format**:
Return a valid JSON list of objects:
[
  {
    "description": "...",
    "owner": "...",
    "deadline": "YYYY-MM-DD" | null,
    "dependencies": ["..."],
    "confidence": "High" | "Low"
  }
]
Return an empty list [] if no actions are found.
"""
