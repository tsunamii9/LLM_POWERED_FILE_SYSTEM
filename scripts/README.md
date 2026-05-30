# LLM-Powered File System Assistant
## Resume File Assistant — Python + OpenAI Tool Calling

An intelligent CLI agent that combines file system operations with OpenAI function/tool calling, enabling natural-language interaction with resume files stored on disk.

---

## Architecture

```
User Query
    │
    ▼
FileAssistant.chat()          ← llm_file_assistant.py
    │
    ├──► OpenAI API (gpt-4o)  ← tool_schemas.py defines available tools
    │        │
    │        └── tool_calls: [read_file, list_files, write_file, search_in_file]
    │
    ├──► dispatch_tool()       ← TOOL_REGISTRY maps name → function
    │
    ├──► fs_tools.py           ← validates path, reads/lists/writes/searches
    │        │
    │        └── resumes/      ← .txt, .pdf, .docx resume files
    │
    └──► Final answer returned to user
```

See [docs/ArchitecturePlan.md](../docs/ArchitecturePlan.md) for the full design.

---

## Prerequisites

- Python 3.9+
- OpenAI API key (GPT-4o or GPT-3.5-turbo with function calling)

---

## Setup

```bash
# 1. Navigate to scripts/
cd scripts/

# 2. Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate       # macOS/Linux
# .venv\Scripts\activate        # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment variables
cp .env.example .env
# Edit .env and set your real key:
# OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxx
```

---

## Running the Assistant

### Interactive REPL mode

```bash
python3 llm_file_assistant.py
```

```
Resume File Assistant (type 'exit' or 'quit' to stop)

You: List all resumes in the resumes folder
Assistant: There are 10 resumes available: ...

You: Find resumes mentioning Python experience
Assistant: The following candidates mention Python: Alice Johnson, Grace Chen, ...
```

### Single-query mode

```bash
python3 llm_file_assistant.py "Which candidates know React?"
```

---

## Sample Prompts & Expected Behaviour

| Prompt | Tool(s) Called |
|--------|----------------|
| `"List all resumes in the resumes folder"` | `list_files("resumes")` |
| `"List only PDF resumes"` | `list_files("resumes", ".pdf")` |
| `"Read Alice Johnson's resume"` | `read_file("resumes/resume_alice_johnson.txt")` |
| `"Find resumes mentioning Python"` | `search_in_file(each_resume, "Python")` |
| `"Which candidates know SQL?"` | `search_in_file(each_resume, "SQL")` |
| `"Write a summary of Alice's resume to outputs/"` | `read_file(...)` → `write_file("outputs/summary_alice.txt", ...)` |

---

## Project Structure

```
scripts/
├── config.py                   # Constants, BASE_DIR, ErrorCode
├── fs_tools.py                 # Core file system tools (4 functions)
├── tool_schemas.py             # OpenAI JSON Schema definitions
├── llm_file_assistant.py       # LLM orchestration + REPL
├── generate_resumes.py         # One-off script used to create DOCX/PDF resumes
├── requirements.txt
├── .env.example
├── resumes/                    # 10 dummy resume files (txt, pdf, docx)
│   ├── resume_alice_johnson.txt
│   ├── resume_bob_smith.docx
│   ├── resume_carol_white.pdf
│   ├── resume_david_lee.txt
│   ├── resume_eva_brown.docx
│   ├── resume_frank_miller.pdf
│   ├── resume_grace_chen.txt
│   ├── resume_henry_wilson.docx
│   ├── resume_irene_taylor.txt
│   └── resume_james_nguyen.txt
├── outputs/                    # Generated summary files (gitignored)
├── logs/                       # Runtime logs (gitignored)
└── tests/
    ├── __init__.py
    ├── test_fs_tools.py        # 31 unit tests (happy, invalid, edge, security)
    └── fixtures/               # Small test files
```

---

## Tool Reference

### `read_file(filepath: str) -> dict`
Reads a `.txt`, `.pdf`, or `.docx` file. Returns content and metadata.

### `list_files(directory: str, extension: str = None) -> dict`
Lists files in a directory. Optionally filter by extension (`.pdf`, `.txt`, `.docx`).

### `write_file(filepath: str, content: str) -> dict`
Writes text to a `.txt` or `.md` file. Creates parent directories automatically.

### `search_in_file(filepath: str, keyword: str) -> dict`
Case-insensitive keyword search. Returns matching lines with line numbers.

All functions return `{"success": True, ...}` on success or `{"success": False, "error": ..., "code": ...}` on failure — they never raise exceptions.

---

## Testing

```bash
# From scripts/
pytest tests/ -v
# Expected: 31 passed, 0 failed
```

Security tests included:
- Path traversal (`../../etc/passwd`) → `PATH_TRAVERSAL_DETECTED`
- Unsupported extensions (`.exe`) → `UNSUPPORTED_FORMAT`
- Permission errors → `PERMISSION_DENIED`
- Corrupted PDFs → `PARSE_ERROR`

---

## Security

- All file paths are resolved and validated against `BASE_DIR` before any I/O
- Extension whitelist: only `.txt`, `.pdf`, `.docx` for reading; `.txt` and `.md` for writing
- API key stored in `.env` only — never hardcoded
- Input length capped at 4000 characters before sending to LLM
- Structured error responses — tools never crash

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `OPENAI_API_KEY is not set` | Copy `.env.example` → `.env` and add your key |
| `Authentication failed` | Check the key in `.env` is valid and not expired |
| `Rate limit reached` | Wait a moment and retry |
| `File not found` | Use relative paths from `scripts/` (e.g. `resumes/resume_alice_johnson.txt`) |
| `pdfplumber` import error | Run `pip install -r requirements.txt` inside `.venv` |

---

## Assumptions

- All file operations are scoped to the `scripts/` directory (`BASE_DIR`)
- Only `.txt`, `.pdf`, `.docx` formats are supported (by design)
- Requires a valid OpenAI API key with access to a model that supports tool calling
- `outputs/` and `logs/` directories are gitignored — re-generated at runtime
