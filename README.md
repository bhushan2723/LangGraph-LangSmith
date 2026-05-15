# Medical AI Agent - Documentation

## Table of Contents

1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Technology Stack](#technology-stack)
4. [Project Structure](#project-structure)
5. [Components](#components)
   - [Graph Module](#graph-module)
   - [Agents Module](#agents-module)
   - [Tools Module](#tools-module)
   - [Monitoring Module](#monitoring-module)
   - [Utils Module](#utils-module)
6. [Features](#features)
7. [Configuration](#configuration)
8. [Installation & Setup](#installation--setup)
9. [Usage Guide](#usage-guide)
10. [Voice Features](#voice-features)
11. [API Keys Required](#api-keys-required)
12. [Disclaimer](#disclaimer)

---

## Project Overview

The **Medical AI Agent** is an intelligent application built using **LangGraph** and **Groq** LLM that analyzes medical reports, extracts key findings, and answers user questions about their health reports. The application provides both text-based and voice-based interaction modes, making it accessible and user-friendly.

**Key Capabilities:**
- PDF text extraction from medical reports
- AI-powered analysis of medical data
- Interactive Q&A about health reports
- Voice input (speech-to-text) for questions
- Voice output (text-to-speech) for answers
- Real-time monitoring and metrics collection via LangSmith

---

## Architecture

The project follows a **multi-agent architecture** powered by **LangGraph** workflow orchestration:

```
┌─────────────────────────────────────────────────────────────────┐
│                      Streamlit UI (app.py)                       │
│  - User Interface                                                │
│  - PDF Upload / Text Input                                      │
│  - Voice Controls                                               │
│  - Chat Display                                                  │
└──────────────────────────────┬──────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│              LangGraph Workflow (graph/workflow.py)               │
│                                                                   │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐  │
│  │ Validate │───▶│ Analyze  │───▶│ Summarize │───▶│ Answer   │  │
│  │  Node    │    │   Node   │    │   Node   │    │   Node   │  │
│  └──────────┘    └──────────┘    └──────────┘    └──────────┘  │
│       │              │               │                │         │
│       ▼              ▼               ▼                ▼         │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐│
│  │ Validator│    │ Analyzer │    │Summarizer│    │   QA     ││
│  │  Agent   │    │  Agent   │    │  Agent   │    │  Agent   ││
│  └──────────┘    └──────────┘    └──────────┘    └──────────┘│
└──────────────────────────────┬──────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Groq LLM (llama-3.3-70b)                      │
└─────────────────────────────────────────────────────────────────┘
```

---

## Technology Stack

| Category | Technology |
|----------|-------------|
| **AI Framework** | LangGraph, LangChain |
| **LLM Provider** | Groq (Llama 3.3 70B) |
| **Monitoring** | LangSmith |
| **Web UI** | Streamlit |
| **PDF Processing** | PyMuDF (fitz) |
| **Voice Input** | SpeechRecognition |
| **Voice Output** | pyttsx3 / Windows TTS |
| **Logging** | StructLog |
| **Configuration** | Pydantic, python-dotenv |
| **Data Validation** | Pydantic |

---

## Project Structure

```
medical-ai-agent/
│
├── app.py                    # Main Streamlit application
├── main.py                   # Entry point launcher
├── pdf_processor.py          # PDF text extraction
├── requirements.txt          # Python dependencies
│
├── .env                      # Environment variables
├── .env.example              # Environment template
│
├── agents/                   # AI Agent implementations
│   ├── __init__.py
│   ├── validator.py          # Report validation agent
│   ├── analyzer.py          # Medical analysis agent
│   ├── summarizer.py        # Summary generation agent
│   ├── qa_agent.py          # Question answering agent
│   └── supervisor.py        # Agent coordination
│
├── graph/                    # LangGraph workflow
│   ├── __init__.py
│   ├── state.py             # State definitions
│   ├── nodes.py             # Graph nodes
│   └── workflow.py          # Workflow orchestration
│
├── tools/                    # Additional tools
│   ├── __init__.py
│   ├── voice_tools.py       # Voice I/O (STT/TTS)
│   └── voice_ui.py          # Voice UI components
│
├── monitoring/              # LangSmith integration
│   ├── __init__.py
│   └── langsmith_config.py  # Metrics collection
│
└── utils/                   # Utilities
    ├── __init__.py
    ├── config.py            # Configuration management
    └── logger.py            # Logging setup
```

---

## Components

### Graph Module

#### State Management (`graph/state.py`)
Defines the state schema for the LangGraph workflow:

```python
class MedicalReportState(TypedDict):
    report_text: str
    status: AnalysisStatus
    error: Optional[str]
    validation_results: Optional[Dict]
    analysis: Optional[str]
    summary: Optional[str]
    question: Optional[str]
    answer: Optional[str]
    chat_history: List[Dict[str, str]]
    retry_count: int
```

**AnalysisStatus Enum:**
- `PENDING` - Initial state
- `VALIDATING` - Validating input
- `ANALYZING` - Running analysis
- `SUMMARIZING` - Generating summary
- `ANSWERING` - Processing Q&A
- `COMPLETED` - Finished successfully
- `FAILED` - Error occurred

#### Graph Nodes (`graph/nodes.py`)
Four main nodes in the workflow:

1. **validate_node** - Validates report text for minimum length and medical keywords
2. **analyze_node** - Calls the AnalyzerAgent to extract findings and recommendations
3. **summarize_node** - Generates a brief summary using SummarizerAgent
4. **answer_node** - Processes user questions using QAAgent

#### Workflow Orchestration (`graph/workflow.py`)
Creates and executes the LangGraph state machine:

```python
def create_workflow():
    workflow = StateGraph(MedicalReportState)
    workflow.add_node("validate", validate_node)
    workflow.add_node("analyze", analyze_node)
    workflow.add_node("summarize", summarize_node)
    workflow.add_node("answer", answer_node)
    # ... define edges
    return workflow.compile()

def run_analysis(report_text: str) -> dict
def answer_question(report_text: str, question: str, chat_history: list) -> str
```

---

### Agents Module

#### ValidatorAgent (`agents/validator.py`)
- Validates input report text
- Checks minimum length (50 characters)
- Detects medical keywords (patient, blood, result, test, etc.)
- Returns validation results with errors and warnings

#### AnalyzerAgent (`agents/analyzer.py`)
- Main medical analysis engine using Groq LLM
- Generates:
  - **Key Findings** - 3-5 important observations
  - **Areas of Concern** - Abnormal values detected
  - **Recommendations** - Suggested next steps
- Uses temperature 0.1 for consistent output

#### SummarizerAgent (`agents/summarizer.py`)
- Creates concise 2-3 sentence summaries
- Uses first 1500 characters for context
- Temperature 0.1 for factual accuracy

#### QAAgent (`agents/qa_agent.py`)
- Answers user questions about the report
- Rules:
  - Only answer based on provided report
  - Say "I cannot find this in the report" if not found
  - Keep answers brief (2-3 sentences)
  - Always end with "Please consult your doctor."
- Temperature 0.2 for balanced creativity

---

### Tools Module

#### Voice Tools (`tools/voice_tools.py`)
Complete open-source voice assistant:

**Features:**
- **Speech Recognition (STT):** Uses Google Speech Recognition
  - Supports English (en-IN) and Hindi (hi-IN)
  - Configurable timeout and phrase time limit
  
- **Text-to-Speech (TTS):** Multiple fallback methods
  - Windows PowerShell System.Speech
  - win32com.client (SAPI)
  - pyttsx3 fallback

**Class: OpenSourceVoiceAssistant**
```python
def listen_offline(timeout=5, phrase_time_limit=10) -> Optional[str]
def speak_offline(text: str)
def speak_with_variation(text: str, speed: int = 170, volume: float = 0.9)
def test_speech()
def test_microphone() -> bool
```

#### Voice UI (`tools/voice_ui.py`)
Streamlit components for voice interface:

- `voice_button_animated()` - Animated voice input button
- `listening_animation()` - Visual feedback during listening
- `voice_badge()` - Badge for voice messages
- `voice_settings_panel()` - Sidebar controls for voice settings

---

### Monitoring Module

#### LangSmith Integration (`monitoring/langsmith_config.py`)

**Features:**
- LangSmith tracing (when enabled)
- Metrics collection for performance monitoring
- Records execution time for each workflow stage

**Metrics Tracked:**
- `validation` - Report validation duration
- `analysis` - Analysis duration
- `summarization` - Summary generation duration
- `qa` - Question answering duration
- `total_workflow` - Complete workflow duration

---

### Utils Module

#### Configuration (`utils/config.py`)
Pydantic-based configuration management:

```python
class Config(BaseModel):
    groq_api_key: str
    groq_model: str = "llama-3.3-70b-versatile"
    langsmith_api_key: str
    langsmith_project: str = "medical-ai-agent"
    langsmith_tracing: bool = False
    environment: str = "development"
    log_level: str = "INFO"
    temperature: float = 0.1
    max_tokens: int = 2048
    max_context_length: int = 3000
```

#### Logging (`utils/logger.py`)
Structured logging using **StructLog**:
- JSON output format
- ISO timestamp
- Log level filtering
- Component name tracking

---

## Features

### 1. Medical Report Analysis
- Upload PDF files or paste text directly
- AI-powered extraction of key findings
- Identifies areas of concern (abnormal values)
- Provides actionable recommendations
- Generates concise summaries

### 2. Interactive Q&A
- Ask questions about your medical report
- Context-aware answers based only on the report
- Maintains chat history for follow-up questions
- Suggested questions for quick start

### 3. Voice Interaction
- **Voice Input:** Speak your questions instead of typing
- **Voice Output:** Listen to AI responses
- Adjustable speed and volume
- Visual feedback during listening
- Replay functionality for answers

### 4. PDF Processing
- Extract text from PDF files using PyMuDF
- Multi-page document support
- Page-by-page extraction with markers

### 5. Monitoring & Logging
- LangSmith integration for tracing
- Performance metrics collection
- Structured JSON logging

---

## Configuration

### Environment Variables (`.env`)

```env
# Groq API (Required)
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile

# LangSmith (Optional)
LANGCHAIN_API_KEY=your_langsmith_api_key
LANGCHAIN_TRACING_V2=true
LANGSMITH_PROJECT=medical-ai-agent

# Application
ENVIRONMENT=production
LOG_LEVEL=INFO
SECRET_KEY=your_secret_key
```

---

## Installation & Setup

### 1. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment
```bash
cp .env.example .env
# Edit .env with your API keys
```

### 4. Run the Application
```bash
python main.py
# or
streamlit run app.py --server.port 8501 --server.address localhost
```

### 5. Access the Application
Open your browser to: `http://localhost:8501`

---

## Usage Guide

### Text Mode

1. **Upload PDF:**
   - Go to "Upload PDF" tab
   - Click "Choose a PDF file"
   - Click "Extract Text" to process

2. **Paste Text:**
   - Go to "Paste Text" tab
   - Paste your medical report
   - Optionally check "Use sample report" for demo

3. **Analyze:**
   - Click "Analyze with LangGraph"
   - Wait for AI processing
   - View results with findings and summary

4. **Ask Questions:**
   - Type your question in the input box
   - Click "Send" or press Enter
   - View AI answer in chat format

### Voice Mode

1. **Enable Voice:**
   - In sidebar, toggle "Enable Voice"
   - Adjust speed (100-250) and volume (0-100%)

2. **Test Voice:**
   - Click "Test Voice" to verify setup

3. **Ask by Voice:**
   - Click "Ask by Voice" button
   - Speak your question clearly
   - Listen to AI response

4. **Replay Answers:**
   - Click "Replay Answer" to hear previous responses

---

## Voice Features

### Supported Languages
- English (en-IN) - Primary
- Hindi (hi-IN) - Fallback

### Voice Settings
| Parameter | Range | Default |
|-----------|-------|---------|
| Speed (WPM) | 100-250 | 170 |
| Volume | 0.0-1.0 | 0.9 |

### Requirements
- **Windows:** System.Speech API (built-in)
- **Microphone:** Working microphone with permissions

### Troubleshooting
- **No microphone:** Check system permissions
- **Not recognized:** Speak clearly, reduce background noise
- **No audio output:** Check speakers, volume settings

---

## API Keys Required

### Required: Groq API Key
1. Go to [groq.com](https://groq.com)
2. Create an account
3. Generate API key
4. Add to `.env`: `GROQ_API_KEY=your_key`

### Optional: LangSmith
1. Go to [smith.langchain.com](https://smith.langchain.com)
2. Create account
3. Get API key
4. Add to `.env`:
   ```
   LANGCHAIN_API_KEY=your_key
   LANGCHAIN_TRACING_V2=true
   ```

---

## Disclaimer

> **⚠️ Important:** This tool is for **informational purposes only**. The AI analysis and recommendations are not a substitute for professional medical advice. Always consult a qualified healthcare professional for:
> - Diagnosis of medical conditions
> - Interpretation of test results
> - Treatment recommendations
> - Any health-related concerns

The developers and contributors are not liable for any decisions made based on this application's output.

---

## Version Information

- **Application:** Medical AI Agent v3.0
- **Framework:** LangGraph + LangChain
- **LLM:** Groq Llama 3.3 70B
- **UI:** Streamlit
- **License:** Open Source

---

## Support & Contributions

For issues, questions, or contributions, please refer to the project repository.

---

*Documentation generated for Medical AI Agent with LangGraph & LangSmith*