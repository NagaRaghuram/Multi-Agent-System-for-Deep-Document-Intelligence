# Deep Document Intelligence System

A Multi-Agent AI system for processing long, unstructured documents into structured insights (JSON).

## 🚀 Quick Start

### 1. Installation
Ensure you have Python 3.10+ installed.

```powershell
cd deep-doc-intel
pip install -r requirements.txt
```

### 2. Configuration
The system uses **LiteLLM** to support OpenAI, Anthropic, Gemini, etc.

1.  Copy `.env.example` to `.env`.
2.  Add your API Key:
    ```env
    OPENAI_API_KEY=sk-proj-...
    ```
    *(If no API key is provided, the system runs in **Mock Mode** for demonstration).*

### 3. Usage
Run the system on a text file:

```powershell
python main.py input/sample_meeting.txt
```

### 4. Output
Results are saved to the `output/` directory as JSON files.

## 📂 Project Structure

*   `src/core/orchestrator.py`: Main logic handling document flow.
*   `src/agents/`: Individual agent implementations (Summary, Action, Risk).
*   `src/models/`: Pydantic data schemas.
*   `input/`: Place your raw text documents here.
*   `output/`: Structured JSON results.

## 🤖 Agents
1.  **Context Scanner**: Extracts global entities and dates.
2.  **Summary Agent**: Summarizes intent and constraints.
3.  **Action Agent**: Extracts tasks with owners and dependencies.
4.  **Risk Agent**: Identifies risks and open questions.
