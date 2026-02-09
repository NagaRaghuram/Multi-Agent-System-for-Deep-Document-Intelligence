# Deep Document Intelligence (Autogen Version)

An advanced multi-agent system built with Microsoft Autogen.

## 🚀 Setup

1.  **Install**:
    ```bash
    cd deep-doc-intel-autogen
    pip install -r requirements.txt
    ```

2.  **Keys**: Ensure your `.env` file (in the parent directory or here) has `OPENAI_API_KEY`.

3.  **Run**:
    ```bash
    python main.py ../deep-doc-intel/input/sample_meeting.txt
    ```

## 🧠 Architecture
*   **Context Scanner**: Pre-processes the doc to create a "Shared Memory".
*   **Group Chat**: A round-robin conversation where Summary, Action, and Risk agents analyze each chunk.
*   **Prompt Injection**: The core innovation is injecting the Scanned Context into each agent's System Prompt dynamically.

## 💡 Why Autogen?
*   Native support for multi-agent conversation.
*   Extensible "Human in the loop" (currently disabled for automation).
*   Robust error handling strategies available in `GroupChatManager`.
