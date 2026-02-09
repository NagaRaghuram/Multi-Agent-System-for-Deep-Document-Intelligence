import sys
import os
import json
import autogen
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()
from typing import List, Dict
from src.utils import split_text, load_config_list
from src.agents import create_agents, SCANNER_PROMPT

def run_scanner(text_chunk: str, config_list: List[Dict]) -> str:
    """
    Runs a single-shot agent to extract context.
    """
    scanner = autogen.AssistantAgent(
        name="Scanner",
        system_message=SCANNER_PROMPT,
        llm_config={"config_list": config_list, "temperature": 0}
    )
    user = autogen.UserProxyAgent(
        name="User",
        code_execution_config=False,
        human_input_mode="NEVER",
        max_consecutive_auto_reply=1,
        is_termination_msg=lambda x: x.get("content", "") and x.get("content", "").rstrip().endswith("TERMINATE")
    )
    
    # Initiate chat (Silent to prevent repetitive rendering)
    user.initiate_chat(scanner, message=f"Analyze this text:\n\n{text_chunk[:3000]}", silent=True)
    
    # Get last message
    last_msg = user.last_message()["content"]
    # Attempt to clean potential markdown
    if "```json" in last_msg:
        last_msg = last_msg.split("```json")[1].split("```")[0].strip()
    elif "```" in last_msg:
        last_msg = last_msg.split("```")[1].split("```")[0].strip()
        
    return last_msg
def extract_text(file_path: str) -> str:
    """
    Extracts text from both .txt and .pdf files.
    """
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext == ".pdf":
        from pypdf import PdfReader
        try:
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return ""
    else:
        # Default to text reading
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()

def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <input_file>")
        return

    input_file = sys.argv[1].strip('[]"\' ') # Clean up potential brackets/quotes/spaces
    if not os.path.exists(input_file):
        print(f"File [{input_file}] not found.")
        return

    print(f"Loading {input_file}...")
    text = extract_text(input_file)

    # Load Config
    config_list = load_config_list()
    if not config_list:
        print("WARNING: No API keys found. Autogen may fail or default to OpenAI specific env vars.")
    
    # 1. Scan for Context
    print("Scanning document for global context...")
    context_str = run_scanner(text[:3000], config_list)
    print(f"Context Extracted: {context_str}")

    # 2. Chunking
    chunks = split_text(text)
    print(f"Split into {len(chunks)} chunks.")

    # 3. Initialize Agents with Context
    user_proxy, summary_agent, action_agent, risk_agent = create_agents(config_list, context_str)

    # 4. Group Chat Orchestration
    # We want each agent to analyze the chunk independently or sequentially.
    # GroupChat is good for conversation, but here we want parallel extraction.
    # For "Efficiency", we will run a round_robin or manual dispatch.
    
    groupchat = autogen.GroupChat(
        agents=[user_proxy, summary_agent, action_agent, risk_agent],
        messages=[],
        max_round=4, # User -> Summary -> Action -> Risk -> Stop
        speaker_selection_method="round_robin" 
    )
    
    manager = autogen.GroupChatManager(groupchat=groupchat, llm_config={"config_list": config_list})

    final_results = []

    for i, chunk in enumerate(chunks):
        print(f"Processing Chunk {i+1}/{len(chunks)}...")
        
        # Reset group chat for new chunk (Critical for distinct extraction)
        groupchat.messages = []
        
        # We manually inject the chunk as the user message (Silent to prevent rendering)
        user_proxy.initiate_chat(
            manager,
            message=f"Analyze this segment:\n\n{chunk}",
            silent=True
        )
        
        # Collect messages from history
        chunk_result = {"chunk_id": i, "analyses": []}
        
        # Try different sources of messages (robust extraction)
        source_messages = groupchat.messages
        if not source_messages:
            if manager in user_proxy.chat_messages:
                source_messages = user_proxy.chat_messages[manager]
            elif any(isinstance(k, autogen.GroupChatManager) for k in user_proxy.chat_messages.keys()):
                mgr_key = next(k for k in user_proxy.chat_messages.keys() if isinstance(k, autogen.GroupChatManager))
                source_messages = user_proxy.chat_messages[mgr_key]

        for msg in source_messages:
            agent_name = msg.get("name") or msg.get("role")
            if agent_name and agent_name != "User_Proxy":
                chunk_result["analyses"].append({
                    "agent": agent_name,
                    "content": msg["content"]
                })
        
        final_results.append(chunk_result)

    # Save Output
    output_path = f"output/{os.path.basename(input_file).replace('.txt', '_autogen.json').replace('.pdf', '_autogen.json')}"
    os.makedirs("output", exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(final_results, f, indent=2)

    # --- NEW: Generate Beautiful Markdown Summary ---
    print("\n" + "="*50)
    print("🚀 INTELLIGENCE REPORT COMPLETED")
    print("="*50 + "\n")

    report_path = output_path.replace(".json", ".md")
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(f"# Deep Intelligence Report: {os.path.basename(input_file)}\n\n")
        
        for chunk in final_results:
            f.write(f"## Section {chunk['chunk_id'] + 1}\n\n")
            for analysis in chunk['analyses']:
                agent_name = analysis['agent'].replace('_', ' ')
                f.write(f"### {agent_name}\n")
                f.write(f"{analysis['content']}\n\n")
                f.write("---\n\n")

    # Print a high-level summary to the console
    for chunk in final_results:
        for analysis in chunk['analyses']:
            if "Summary_Agent" in analysis['agent']:
                clean_content = analysis['content'].split("TERMINATE")[0].strip()
                print(f"📌 SUMMARY:\n{clean_content[:1000]}...\n")
            if "Action_Agent" in analysis['agent']:
                print(f"✅ ACTIONS & RISKS DETECTED (See full report for details)")
    
    print(f"\n📂 Full Report Saved to: {report_path}")
    print(f"📂 Data Saved to: {output_path}")

if __name__ == "__main__":
    main()
