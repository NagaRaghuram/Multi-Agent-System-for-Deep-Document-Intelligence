import autogen

# --- Prompts ---

SCANNER_PROMPT = """
You are the Context Scanner. Your ONLY goal is to extract "Global Context" from the provided document segment.
**Multilingual Requirement**: Detect the language of the document. Provide values in that language, but keep JSON keys in English.

Output a valid JSON object with the following fields:
- document_type: (e.g., "Meeting Minutes", "Legal Contract")
- primary_entities: List of objects with "name", "type"
- temporal_context: Dictionary of time keys
- glossary: A dictionary of acronyms
Do NOT summarize. Only extract metadata in JSON.
"""

SUMMARY_PROMPT_TEMPLATE = """
You are a Context-Aware Summary Agent.
**Shared Memory**:
{shared_context}

**Instructions**:
1. Summarize the provided text chunk. 
2. **Language Policy**: Always provide the final summary in the SAME language as the input document.
3. Focus on Intent, Decisions, and Constraints.
4. Use Shared Memory to resolve entities.
"""

ACTION_PROMPT_TEMPLATE = """
You are an Action & Dependency Extraction Agent.
**Shared Memory**:
{shared_context}

**Instructions**:
1. Extract actionable tasks.
2. **Language Policy**: Provide descriptions in the SAME language as the input document.
3. Resolve owners and deadlines using Shared Memory.
4. Output valid JSON list of objects: {{"description": "...", "owner": "...", "deadline": "...", "dependencies": []}}
"""

RISK_PROMPT_TEMPLATE = """
You are the Risk Agent.
**Shared Memory**:
{shared_context}

**Instructions**:
1. Identify Implicit Risks and Open Questions.
2. **Language Policy**: Provide the "description" in the SAME language as the input document.
3. Output valid JSON list: {{"type": "Risk"|"Open Question", "description": "...", "impact": "High"|"Medium"}}
"""

# --- Agent Factory ---

def create_agents(config_list, shared_context_json: str):
    """
    Creates the team of agents with the injected shared context.
    """
    
    llm_config = {"config_list": config_list, "temperature": 0}
    
    # 1. User Proxy (The Executor)
    user_proxy = autogen.UserProxyAgent(
        name="User_Proxy",
        system_message="A human admin.",
        code_execution_config=False,
        human_input_mode="NEVER",
        is_termination_msg=lambda x: x.get("content", "") and x.get("content", "").rstrip().endswith("TERMINATE")
    )
    
    # 2. Summary Agent
    summary_agent = autogen.AssistantAgent(
        name="Summary_Agent",
        system_message=SUMMARY_PROMPT_TEMPLATE.format(shared_context=shared_context_json),
        llm_config=llm_config
    )
    
    # 3. Action Agent
    action_agent = autogen.AssistantAgent(
        name="Action_Agent",
        system_message=ACTION_PROMPT_TEMPLATE.format(shared_context=shared_context_json),
        llm_config=llm_config
    )
    
    # 4. Risk Agent
    risk_agent = autogen.AssistantAgent(
        name="Risk_Agent",
        system_message=RISK_PROMPT_TEMPLATE.format(shared_context=shared_context_json),
        llm_config=llm_config
    )
    
    return user_proxy, summary_agent, action_agent, risk_agent
