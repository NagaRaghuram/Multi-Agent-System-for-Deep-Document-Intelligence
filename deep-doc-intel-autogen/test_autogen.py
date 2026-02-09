import os
import sys
# Fix for pip user install path issue - using local libs target
libs_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "libs"))
sys.path.append(libs_path)

import autogen
from dotenv import load_dotenv

load_dotenv()

config_list = [
    {
        "model": os.environ.get("OPENROUTER_MODEL", "openai/gpt-4o-mini"),
        "api_key": os.environ.get("OPENROUTER_API_KEY"),
        "base_url": "https://openrouter.ai/api/v1",
    }
]

print(f"Testing with model: {config_list[0]['model']}")
print(f"API Key start: {config_list[0]['api_key'][:10]}...")

assistant = autogen.AssistantAgent(
    name="assistant",
    llm_config={"config_list": config_list}
)

user_proxy = autogen.UserProxyAgent(
    name="user_proxy",
    human_input_mode="NEVER",
    max_consecutive_auto_reply=1,
    is_termination_msg=lambda x: x.get("content", "").find("TERMINATE") >= 0,
    code_execution_config=False
)

user_proxy.initiate_chat(
    assistant,
    message="Say 'Hello World' and then 'TERMINATE'"
)

print("\nLast message:")
print(user_proxy.last_message())
