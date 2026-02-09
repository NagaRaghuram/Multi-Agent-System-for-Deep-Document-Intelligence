# Hackathon AI - Deep Document Intelligence

A comprehensive document intelligence system combining traditional NLP techniques with advanced multi-agent architectures using Microsoft Autogen.

## Project Structure

This repository contains two main modules:

1.  **`deep-doc-intel`**: A core document intelligence engine using `litellm` and `pydantic`.
2.  **`deep-doc-intel-autogen`**: An advanced implementation leveraging Microsoft Autogen for multi-agent document analysis.

## Getting Started

### Prerequisites

-   Python 3.10+
-   OpenAI API Key (or compatible LLM provider)

### Installation

1.  Clone the repository:
    ```bash
    git clone https://github.com/yourusername/hackathon-ai.git
    cd hackathon-ai
    ```

2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

3.  Set up environment variables:
    Create a `.env` file in the root directory and add your API key:
    ```
    OPENAI_API_KEY=your_api_key_here
    ```

### Usage

To run the demonstration script:

```bash
run_demo.bat
```

Or run the Autogen version directly:

```bash
cd deep-doc-intel-autogen
python main.py ../deep-doc-intel/input/sample_meeting.txt
```

## Features

-   **Context Scanning**: Extracts and structures information from documents.
-   **Multi-Agent Analysis**: Uses Summary, Action, and Risk agents to provide comprehensive insights.
-   **Automated Reporting**: Generates JSON and Markdown reports.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
