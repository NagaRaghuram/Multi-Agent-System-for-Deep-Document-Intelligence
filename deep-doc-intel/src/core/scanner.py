from src.agents.base import BaseAgent

class ContextScanner(BaseAgent):
    def get_system_prompt(self) -> str:
        return """
You are the Context Scanner. Your goal is to extract "Global Context" from the provided document segment.
This context will be used by other agents to maintain consistency.

Output a valid JSON object with the following fields:
- document_type: (e.g., "Meeting Minutes", "Legal Contract", "Technical Spec")
- primary_entities: List of objects with "name", "type", "role" (optional).
- temporal_context: Dictionary of time keys (e.g., "date": "2023-10-27").
- glossary: A dictionary of acronyms or project code names found.

Do NOT summarize the content. Only extract these metadata fields.
"""
