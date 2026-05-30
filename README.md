# LLM-Powered File System Assistant

A Python CLI agent that lets you query resume files using plain English. It uses **OpenAI-compatible tool calling** (works with Google AI Studio / Gemini) to read, list, search, and summarise `.txt`, `.pdf`, and `.docx` resume files on disk — without any manual file handling.

---

## Demo

A screen recording of the assistant in action is available at [`videos/app_example_1.mov`](videos/app_example_1.mov).

---

## How it works

```
You type a question
       ↓
  FileAssistant (llm_file_assistant.py)
       ↓
  Sends query + tool definitions → LLM (Gemini / GPT)
       ↓
  LLM decides which tool to call (list_files / read_file / search_in_file / write_file)
       ↓
  Tool runs locally, returns real file content
       ↓
  LLM reads the result and gives you a natural-language answer
```

---

## Project structure

```
scripts/
├── llm_file_assistant.py   ← Main entry point (REPL + single-query mode)
├── fs_tools.py             ← 4 file system tools (read, list, write, search)
├── tool_schemas.py         ← OpenAI JSON Schema definitions for each tool
├── config.py               ← Config constants, BASE_DIR, ErrorCode
├── requirements.txt        ← Python dependencies
├── .env.example            ← Environment variable template
├── resumes/                ← Resume files (.txt, .pdf, .docx)
├── outputs/                ← LLM-generated summary files
└── tests/
    └── test_fs_tools.py    ← 31 unit tests (run with pytest)
videos/
└── app_example_1.mov       ← Screen recording demo
```

---

## Quickstart

### 1. Clone and navigate
```bash
git clone <repo-url>
cd LLM_POWERED_FILE_SYSTEM/scripts
```

### 2. Create virtual environment and install deps
```bash
python3 -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Set up environment variables
```bash
cp .env.example .env
```
Edit `.env`:
```
OPENAI_API_KEY=your-api-key-here
OPENAI_MODEL=gemini-2.5-flash
OPENAI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
```
> For Google AI Studio keys: get one free at [aistudio.google.com](https://aistudio.google.com)  
> For OpenAI keys: remove `OPENAI_BASE_URL` from `.env`

### 4. Run
```bash
# Interactive mode
python3 llm_file_assistant.py

# Single query
python3 llm_file_assistant.py "Find resumes mentioning Python"
```

---

## Example queries

| You type | What happens |
|----------|-------------|
| `List all resumes` | Calls `list_files("resumes")` |
| `Find resumes mentioning Python` | Calls `search_in_file` on each resume |
| `Read Alice's resume` | Calls `read_file("resumes/resume_alice_johnson.txt")` |
| `Summarise Bob's resume and save it` | Calls `read_file` then `write_file("outputs/...")` |

---

## Tools available to the LLM

| Tool | What it does |
|------|-------------|
| `list_files(directory, extension?)` | Lists files in a folder, optional extension filter |
| `read_file(filepath)` | Reads full content of a `.txt`, `.pdf`, or `.docx` file |
| `search_in_file(filepath, keyword)` | Case-insensitive keyword search, returns matching lines |
| `write_file(filepath, content)` | Writes text to a `.txt` or `.md` file |

All tools are sandboxed to the `scripts/` directory — path traversal is blocked.

---

## Run tests
```bash
pytest tests/ -v
# 31 tests, 0 failures
```

---

## Requirements
- Python 3.9+
- A valid API key (Google AI Studio or OpenAI)
