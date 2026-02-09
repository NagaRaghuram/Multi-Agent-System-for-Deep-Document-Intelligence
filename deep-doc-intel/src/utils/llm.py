import os
try:
    from litellm import completion
except ImportError:
    completion = None

def mock_llm_call(system_prompt: str, user_content: str) -> str:
    """
    Simulates an LLM call when no API key is present or for testing.
    """
    print(f"--- [MOCK LLM CALL] ---")
    print(f"System: {system_prompt[:50]}...")
    
    if "Context Scanner" in system_prompt:
        return '{"document_type": "Meeting Minutes", "primary_entities": [{"name": "Acme Corp", "type": "Company"}], "temporal_context": {"date": "2023-10-27"}, "glossary": {}}'
    elif "Action" in system_prompt:
        return '[{"description": "Submit status report", "owner": "Alice", "deadline": "2023-11-01", "dependencies": [], "confidence": "High"}]'
    elif "Summary" in system_prompt:
        return '["The team met to discuss Q4 goals.", "Budget was approved."]' # Returning list string to break less things if parsed as json
    elif "Risk" in system_prompt:
        return '[{"type": "Risk", "description": "Timeline is aggressive", "impact": "High"}]'
        
    return "{}"

def call_llm(system_prompt: str, user_content: str, model: str = "gpt-3.5-turbo") -> str:
    """
    Calls the LLM using LiteLLM. Falls back to mock if no API key or explicitly requested.
    """
    # Check for API keys (example check, LiteLLM handles many)
    has_key = os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY") or os.getenv("GEMINI_API_KEY")
    
    if not has_key and not os.getenv("ForceRealLLM"):
        print("No API Key found. Using Mock LLM.")
        return mock_llm_call(system_prompt, user_content)

    if completion is None:
        print("LiteLLM not installed. Using Mock LLM.")
        return mock_llm_call(system_prompt, user_content)

    try:
        response = completion(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content}
            ],
            temperature=0, # Deterministic results preferred
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"LLM Call Failed: {e}. Falling back to Mock.")
        return mock_llm_call(system_prompt, user_content)
