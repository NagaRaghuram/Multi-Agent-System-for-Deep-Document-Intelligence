import streamlit as st
import os
import json
import autogen
import pandas as pd
from dotenv import load_dotenv
import sys

# Add current directory and libs to path for imports
base_path = os.path.dirname(os.path.abspath(__file__))
libs_path = os.path.join(base_path, "libs")
sys.path.append(base_path)
sys.path.append(libs_path)

from src.utils import split_text, load_config_list
from src.agents import create_agents, SCANNER_PROMPT
from main import run_scanner, extract_text

# Load environment variables
load_dotenv()

# --- Page Configuration ---
st.set_page_config(
    page_title="Deep Doc Intel",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Custom CSS for Premium Look ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    .stApp {
        background: radial-gradient(circle at 10% 20%, rgb(18, 18, 18) 0%, rgb(30, 30, 30) 90%);
        color: #e0e0e0;
    }
    
    .main-header {
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    
    .sub-header {
        font-size: 1.2rem;
        color: #a0a0a0;
        margin-bottom: 2rem;
    }
    
    .card {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 15px;
        padding: 20px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        margin-bottom: 20px;
        backdrop-filter: blur(10px);
    }
    
    .status-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        background: rgba(79, 172, 254, 0.2);
        color: #4facfe;
        border: 1px solid #4facfe;
    }
    
    .agent-pill {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 5px;
        font-size: 0.75rem;
        margin-right: 5px;
        background: rgba(255, 255, 255, 0.1);
        color: #fff;
    }
    
    /* Animation for the progress bar */
    .stProgress > div > div > div > div {
        background-image: linear-gradient(to right, #4facfe , #00f2fe);
    }
    
    /* Better styling for code/json */
    pre {
        background: rgba(0,0,0,0.3) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 10px !important;
    }
    </style>
""", unsafe_allow_html=True)

# --- App Logic ---

def process_file(file_content, file_name, config_list):
    # Temporary save for extraction
    temp_path = f"temp_{file_name}"
    with open(temp_path, "wb") as f:
        f.write(file_content)
    
    try:
        text = extract_text(temp_path)
        if not text:
            st.error("Failed to extract text from file.")
            return None
        
        # 1. Global Context
        with st.status("🔍 Scanning for Global Context...", expanded=True) as status:
            context_str = run_scanner(text[:3000], config_list)
            st.write("Context Extracted!")
            try:
                context_data = json.loads(context_str)
                st.json(context_data)
            except:
                st.warning("Context returned wasn't valid JSON, displaying as text.")
                st.write(context_str)
            status.update(label="Global Context Acquired", state="complete")
        
        # 2. Split text
        chunks = split_text(text)
        st.info(f"Document split into {len(chunks)} segments for analysis.")
        
        # 3. Agents
        user_proxy, summary_agent, action_agent, risk_agent = create_agents(config_list, context_str)
        
        groupchat = autogen.GroupChat(
            agents=[user_proxy, summary_agent, action_agent, risk_agent],
            messages=[],
            max_round=4,
            speaker_selection_method="round_robin" 
        )
        manager = autogen.GroupChatManager(groupchat=groupchat, llm_config={"config_list": config_list})
        
        final_results = []
        progress_bar = st.progress(0)
        
        for i, chunk in enumerate(chunks):
            with st.expander(f"Processing Segment {i+1}/{len(chunks)}", expanded=(i==0)):
                # Reset group chat
                groupchat.messages = []
                
                # Use a container for agent chatter if needed, but we'll show final results
                with st.spinner(f"Analyzing Segment {i+1}..."):
                    user_proxy.initiate_chat(
                        manager,
                        message=f"Analyze this segment:\n\n{chunk}",
                        silent=True
                    )
                
                # Collect results
                chunk_result = {"chunk_id": i, "analyses": []}
                
                # Robust extraction: Try groupchat messages first, then fallback to user_proxy's history
                source_messages = groupchat.messages
                if not source_messages:
                    if manager in user_proxy.chat_messages:
                        source_messages = user_proxy.chat_messages[manager]
                    else:
                        # Find any manager key
                        for k in user_proxy.chat_messages.keys():
                            if "manager" in str(k).lower():
                                source_messages = user_proxy.chat_messages[k]
                                break
                
                # Display agents' contributions
                cols = st.columns(3)
                col_idx = 0
                
                for msg in source_messages:
                    agent_name = msg.get("name") or msg.get("role")
                    if agent_name and agent_name != "User_Proxy":
                        content = msg["content"].split("TERMINATE")[0].strip()
                        chunk_result["analyses"].append({
                            "agent": agent_name,
                            "content": content
                        })
                        
                        # Visual display in the expander
                        with cols[col_idx % 3]:
                            st.markdown(f"**{agent_name.replace('_', ' ')}**")
                            st.caption(content[:150] + "...")
                        col_idx += 1
                
                final_results.append(chunk_result)
            
            progress_bar.progress((i + 1) / len(chunks))
            
        return final_results
    
    except Exception as e:
        if "RateLimitError" in str(type(e)) or "429" in str(e):
            st.error("🚫 **Rate Limit Reached (OpenRouter)**")
            st.info("""
                You have reached the daily limit for free models on OpenRouter (50 requests/day).
                
                **To fix this, you can:**
                1. Add $5 of credits to your [OpenRouter account](https://openrouter.ai/settings/credits) to unlock 1,000+ requests.
                2. Wait 24 hours for the free limit to reset.
                3. Use a different API key.
            """)
        else:
            st.error(f"An unexpected error occurred: {e}")
        return None
        
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

def main_ui():
    st.markdown('<div class="main-header">Deep Doc Intel</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Multi-Agent Document Intelligence with AutoGen</div>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.image("https://img.icons8.com/clouds/200/artificial-intelligence.png")
        st.header("Settings")
        
        config_list = load_config_list()
        if not config_list:
            st.error("Missing API Keys in .env")
        else:
            model_name = config_list[0].get('model', 'Unknown')
            st.success(f"Connected: {model_name}")
        
        uploaded_file = st.file_uploader("Upload Document (PDF or TXT)", type=["pdf", "txt"])
        
        st.divider()
        st.caption("Built with 💙 using AutoGen & Streamlit")

    if uploaded_file is not None:
        if st.button("🚀 Start Analysis", use_container_width=True):
            results = process_file(uploaded_file.getvalue(), uploaded_file.name, config_list)
            if results:
                st.session_state['analysis_results'] = results
                st.balloons()
    
    # Results Display
    if 'analysis_results' in st.session_state:
        st.divider()
        results = st.session_state['analysis_results']
        
        tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "📝 Summary", "✅ Actions", "⚠️ Risks"])
        
        with tab1:
            st.subheader("Intelligence Overview")
            all_content = []
            for chunk in results:
                for analysis in chunk['analyses']:
                    all_content.append(analysis)
            
            df = pd.DataFrame(all_content)
            st.info(f"Total insights gathered: {len(all_content)}")
            
            # Simple metric cards
            m1, m2, m3 = st.columns(3)
            m1.metric("Segments processed", len(results))
            m2.metric("Agent iterations", len(all_content))
            m3.metric("Status", "Completed", delta="100%")

        with tab2:
            st.subheader("Consolidated Summary")
            found_summary = False
            for chunk in results:
                for a in chunk['analyses']:
                    if "summary_agent" in a['agent'].lower():
                        st.markdown(f"### Segment {chunk['chunk_id'] + 1}")
                        st.write(a['content'])
                        st.divider()
                        found_summary = True
            if not found_summary:
                st.info("No summaries generated yet.")

        with tab3:
            st.subheader("Action Items & Dependencies")
            found_action = False
            for chunk in results:
                for a in chunk['analyses']:
                    if "action_agent" in a['agent'].lower():
                        found_action = True
                        # Try to parse JSON if agent output it correctly
                        content = a['content']
                        try:
                            # Clean markdown if present
                            if "```json" in content:
                                content = content.split("```json")[1].split("```")[0].strip()
                            elif "```" in content:
                                content = content.split("```")[1].split("```")[0].strip()
                            
                            actions = json.loads(content)
                            if isinstance(actions, list):
                                for act in actions:
                                    with st.container(border=True):
                                        st.markdown(f"#### {act.get('description', 'Task')}")
                                        c1, c2 = st.columns(2)
                                        c1.markdown(f"👤 **Owner**: {act.get('owner', 'N/A')}")
                                        c2.markdown(f"📅 **Deadline**: {act.get('deadline', 'N/A')}")
                                        if act.get('dependencies'):
                                            st.caption(f"🔗 Dependencies: {', '.join(act['dependencies'])}")
                            else:
                                st.write(content)
                        except:
                            st.write(content)

        with tab4:
            st.subheader("Risk Assessment & Open Questions")
            found_risk = False
            for chunk in results:
                for a in chunk['analyses']:
                    if "risk_agent" in a['agent'].lower():
                        found_risk = True
                        content = a['content']
                        try:
                            if "```json" in content:
                                content = content.split("```json")[1].split("```")[0].strip()
                            
                            risks = json.loads(content)
                            if isinstance(risks, list):
                                for risk in risks:
                                    color = "red" if str(risk.get('impact')).lower() == "high" else "orange"
                                    st.markdown(f"""
                                    <div style="padding:10px; border-left: 5px solid {color}; background-color: rgba(255,255,255,0.05); margin-bottom:10px;">
                                        <strong>{risk.get('type', 'Risk')}</strong>: {risk.get('description')} <br/>
                                        <small>Impact: {risk.get('impact')}</small>
                                    </div>
                                    """, unsafe_allow_html=True)
                            else:
                                st.write(content)
                        except:
                            st.write(content)
            if not found_risk:
                st.info("No risks identified yet.")

        # Debug Section
        with st.expander("🛠️ Raw Data Inspector (Debug)"):
            st.json(results)

if __name__ == "__main__":
    main_ui()
