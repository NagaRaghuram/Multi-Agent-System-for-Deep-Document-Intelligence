# 🤖 Deep Doc Intel - AI Dashboard

This is the premium Streamlit UI for the Deep Document Intelligence system. It uses a multi-agent orchestrated workflow to analyze your documents.

## ✨ Features
- **Global Context Scanning**: Detects document type, entities, and temporal context first.
- **Segmented Analysis**: Breaks large documents into chunks handled by specialized agents.
- **Agent Team**: 
  - 📝 **Summary Agent**: Focuses on intent and key decisions.
  - ✅ **Action Agent**: Extracts tasks, owners, and deadlines.
  - ⚠️ **Risk Agent**: Identifies implicit risks and open questions.
- **Premium UI**: Dark mode with glassmorphism and real-time process tracking.

## 🚀 How to Run
1. Ensure your `.env` file has a valid `OPENROUTER_API_KEY`.
2. Run the application:
   ```bash
   streamlit run deep-doc-intel-autogen/app.py
   ```

## 🛠️ Tech Stack
- **Framework**: Streamlit
- **AI Core**: AutoGen
- **Models**: OpenRouter / Google Gemini (Free)
