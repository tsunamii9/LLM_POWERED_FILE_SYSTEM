# ImplementationPlan.md
## LLM-Powered File System Assistant — Phase-wise Implementation

> **Document Version:** 1.0  
> **Source:** `project_context.md` + `RequirementPlan.md`  
> **Related Docs:** [RequirementPlan.md](./RequirementPlan.md) | [ArchitecturePlan.md](./ArchitecturePlan.md) | [ExecutionPlan.md](./ExecutionPlan.md)

---

## Overview

This plan breaks the project into **10 well-defined phases**. Each phase has:
- **Goal** — what must be achieved
- **Files Created/Modified**
- **Success Criteria** — how to verify it's done
- **Git Commit** — exact commit message
- **Tests** — what to validate before moving on

---

## Phase Summary Table

| Phase | Name | Key Output | Status |
|-------|------|-----------|--------|
| 1 | Project Structure | Folder tree, `.gitignore`, `.env.example` | ⬜ Pending |
| 2 | Dependencies | `requirements.txt`, virtual environment | ⬜ Pending |
| 3 | Core File Tools | `fs_tools.py` (4 functions) | ⬜ Pending |
| 4 | Unit Testing | `tests/test_fs_tools.py` | ⬜ Pending |
| 5 | Dummy Resumes | `resumes/` — 5–10 files (txt, pdf, docx) | ⬜ Pending |
| 6 | LLM Integration | `llm_file_assistant.py` (API wiring) | ⬜ Pending |
| 7 | Tool Calling Wiring | Tool schemas, dispatcher, result loop | ⬜ Pending |
| 8 | Validation & Error Handling | Security hardening, error codes | ⬜ Pending |
| 9 | README | `README.md` with full documentation | ⬜ Pending |
| 10 | Demo Checklist & Final Review | End-to-end verification, repo push | ⬜ Pending |

---

## Phase 1 — Project Structure

### Goal
Establish a clean, professional project skeleton with version control initialized.

### Files to Create

```
LLM_POWERED_FILE_SYSTEM/
├── resumes/                    # Dummy resume files
├── tests/                      # Unit tests
├── outputs/                    # Generated summary files
├── logs/                       # Optional runtime logs
├── fs_tools.py                 # (stub — created in Phase 3)
├── llm_file_assistant.py       # (stub — created in Phase 6)
├── config.py                   # App configuration constants
├── .env.example                # Template for environment variables
├── .gitignore                  # Python gitignore
├── README.md                   # (stub — completed in Phase 9)
└── requirements.txt            # (completed in Phase 2)
```

### Actions
1. Create all directories: `resumes/`, `tests/`, `outputs/`, `logs/`
2. Create stub files: `fs_tools.py`, `llm_file_assistant.py`, `config.py`
3. Create `.env.example` with `OPENAI_API_KEY=your-key-here`
4. Create `.gitignore` (Python standard + project-specific)
5. Initialize git: `git init`
6. Create initial stub `README.md`

### .gitignore Contents
```
__pycache__/
*.py[cod]
*.so
.venv/
venv/
env/
.env
*.env
.DS_Store
Thumbs.db
*.log
outputs/
logs/
.pytest_cache/
*.egg-info/
dist/
build/
.coverage
htmlcov/
```

### Success Criteria
- `git status` shows all files tracked
- Folder structure matches tree above
- `.env` is NOT committed (only `.env.example`)

### Git Commit
```bash
git add .
git commit -m "Phase 1: Initialize project structure with directories and config stubs"
```

---

## Phase 2 — Dependencies

### Goal
Define and install all required Python packages with pinned versions.

### Files to Create/Modify
- `requirements.txt`
- `.env` (local only — gitignored)

### requirements.txt Contents
```txt
# LLM
openai>=1.0.0

# File Parsing
pdfplumber>=0.10.0
python-docx>=0.8.11

# Environment
python-dotenv>=1.0.0

# Testing
pytest>=7.4.0
pytest-mock>=3.12.0
```

### Actions
1. Create virtual environment: `python -m venv .venv`
2. Activate: `source .venv/bin/activate` (Linux/macOS) or `.venv\Scripts\activate` (Windows)
3. Install: `pip install -r requirements.txt`
4. Verify: `pip list`
5. Copy `.env.example` to `.env` and add real API key

### Success Criteria
- `pip install -r requirements.txt` exits with code 0
- `python -c "import openai, pdfplumber, docx, dotenv"` succeeds

### Git Commit
```bash
git add requirements.txt
git commit -m "Phase 2: Add requirements.txt with pinned dependencies"
```

---

## Phase 3 — Implement `fs_tools.py`

### Goal
Build all four core file system tool functions with proper error handling, type annotations, and docstrings.

### Files to Create/Modify
- `fs_tools.py` — primary deliverable
- `config.py` — `BASE_DIR` and `ALLOWED_EXTENSIONS`

### Function Specifications

#### `read_file(filepath: str) -> dict`
```python
# Reads .txt, .pdf, .docx
# Returns: {"success": True, "content": str, "metadata": {...}}
# Errors: FILE_NOT_FOUND, UNSUPPORTED_FORMAT, PERMISSION_DENIED, PARSE_ERROR
```

#### `list_files(directory: str, extension: str = None) -> dict`
```python
# Lists files in directory, optional extension filter
# Returns: {"success": True, "files": [...], "count": int}
# Errors: DIR_NOT_FOUND, PERMISSION_DENIED
```

#### `write_file(filepath: str, content: str) -> dict`
```python
# Writes text to file, creates parents if needed
# Returns: {"success": True, "filepath": str, "metadata": {...}}
# Errors: PATH_TRAVERSAL_DETECTED, PERMISSION_DENIED, WRITE_ERROR
```

#### `search_in_file(filepath: str, keyword: str) -> dict`
```python
# Case-insensitive keyword search, returns matching lines
# Returns: {"success": True, "matches": [...], "count": int}
# Errors: FILE_NOT_FOUND, UNSUPPORTED_FORMAT, PARSE_ERROR
```

### Security Rules (apply to all functions)
1. Resolve `filepath` to absolute path with `Path.resolve()`
2. Validate it starts with `BASE_DIR`
3. Check `extension` against `ALLOWED_EXTENSIONS` whitelist
4. Wrap all I/O in try/except blocks

### Success Criteria
- All four functions importable without error
- Manual smoke test: `python -c "from fs_tools import read_file; print(read_file('resumes/test.txt'))"`

### Git Commit
```bash
git add fs_tools.py config.py
git commit -m "Phase 3: Implement fs_tools.py with read, list, write, search functions"
```

---

## Phase 4 — Unit Testing

### Goal
Achieve comprehensive test coverage for all four `fs_tools` functions.

### Files to Create
- `tests/__init__.py`
- `tests/test_fs_tools.py`
- `tests/fixtures/` — sample test files (small .txt, .pdf, .docx)

### Test Matrix

| Function | Happy Path | Invalid Path | Edge Case |
|----------|-----------|--------------|-----------|
| `read_file` | Valid .txt file | Non-existent path | Empty file |
| `read_file` | Valid .pdf file | Corrupted PDF | Path traversal attempt |
| `read_file` | Valid .docx file | Unsupported extension | Permission denied (mocked) |
| `list_files` | Directory with files | Non-existent directory | Empty directory |
| `list_files` | Extension filter `.pdf` | File path given (not dir) | Directory with no matches |
| `write_file` | Write new file | Path outside BASE_DIR | Empty content string |
| `write_file` | Create nested dirs | Read-only path (mocked) | Very long content |
| `search_in_file` | Keyword found | File not found | Keyword not in file |
| `search_in_file` | Case-insensitive match | Corrupted PDF | Empty keyword string |

### Success Criteria
- `pytest tests/ -v` exits code 0
- All tests pass
- Zero skipped tests (excluding mocked LLM tests)

### Git Commit
```bash
git add tests/
git commit -m "Phase 4: Add unit tests for all fs_tools functions (happy, invalid, edge cases)"
```

---

## Phase 5 — Dummy Resume Generation

### Goal
Create realistic dummy resume files in multiple formats for demo purposes.

### Files to Create

```
resumes/
├── resume_alice_johnson.txt      # Python + ML Engineer
├── resume_bob_smith.docx         # Java + Spring Boot Developer
├── resume_carol_white.pdf        # SQL + Data Analyst
├── resume_david_lee.txt          # React + Frontend Developer
├── resume_eva_brown.docx         # Python + Django + React Full-Stack
├── resume_frank_miller.pdf       # DevOps + Kubernetes + AWS
├── resume_grace_chen.txt         # ML + TensorFlow + Python
├── resume_henry_wilson.docx      # Java + Microservices + SQL
├── resume_irene_taylor.pdf       # Data Scientist + Python + R
└── resume_james_nguyen.txt       # Node.js + React + MongoDB
```

### Skill Distribution

| Skill | Resumes Containing It |
|-------|-----------------------|
| Python | alice, eva, grace, irene |
| Java | bob, henry |
| SQL | carol, henry, irene |
| React | david, eva, james |
| ML / TensorFlow | alice, grace, irene |
| DevOps / Kubernetes | frank |
| Node.js | james |
| Django | eva |

### Resume Structure (each file)
- Full Name
- Contact (fake email/phone)
- Summary paragraph
- Skills section
- Work Experience (2–3 roles)
- Education
- Certifications (optional)

### Success Criteria
- 10 resume files exist in `resumes/`
- `python -c "from fs_tools import list_files; print(list_files('resumes'))"` shows 10 files
- `search_in_file` returns correct matches for "Python", "Java", "SQL"

### Git Commit
```bash
git add resumes/
git commit -m "Phase 5: Add 10 dummy resume files (txt, pdf, docx) with mixed skills"
```

---

## Phase 6 — LLM Integration

### Goal
Set up the OpenAI client, define tool schemas, and build the base assistant framework.

### Files to Create/Modify
- `llm_file_assistant.py` — main LLM orchestration
- `tool_schemas.py` — JSON Schema definitions for all 4 tools

### Tool Schema Structure (for each function)
```python
{
    "type": "function",
    "function": {
        "name": "read_file",
        "description": "Read the content of a file (txt, pdf, docx)",
        "parameters": {
            "type": "object",
            "properties": {
                "filepath": {
                    "type": "string",
                    "description": "Path to the file to read"
                }
            },
            "required": ["filepath"]
        }
    }
}
```

### Assistant Framework
```python
class FileAssistant:
    def __init__(self, model: str = "gpt-4o")
    def chat(self, user_message: str) -> str
    def _call_tools(self, tool_calls: list) -> list[dict]
    def run(self)  # interactive REPL loop
```

### Success Criteria
- `python llm_file_assistant.py` starts without error
- OpenAI client initializes (API key loaded from `.env`)
- Basic prompt returns a response

### Git Commit
```bash
git add llm_file_assistant.py tool_schemas.py
git commit -m "Phase 6: Add LLM integration with OpenAI client and tool schemas"
```

---

## Phase 7 — Tool Calling Wiring

### Goal
Wire LLM tool calls to actual `fs_tools` functions with full dispatch-execute-return loop.

### Files to Modify
- `llm_file_assistant.py`

### Tool Dispatch Logic
```python
TOOL_REGISTRY = {
    "read_file": read_file,
    "list_files": list_files,
    "write_file": write_file,
    "search_in_file": search_in_file,
}

def dispatch_tool(name: str, args: dict) -> dict:
    if name not in TOOL_REGISTRY:
        return {"success": False, "error": f"Unknown tool: {name}"}
    try:
        return TOOL_REGISTRY[name](**args)
    except Exception as e:
        return {"success": False, "error": str(e)}
```

### Tool Calling Flow
1. User sends message
2. LLM returns `tool_calls` array
3. Parse each tool call: `name`, `arguments`
4. Dispatch to `TOOL_REGISTRY[name]`
5. Collect tool results
6. Send results back to LLM as `tool` role messages
7. LLM generates final natural language response

### Demo Queries to Validate
- `"List all resumes in the resumes folder"` → calls `list_files`
- `"Read resume_alice_johnson.txt"` → calls `read_file`
- `"Find resumes mentioning Python"` → calls `search_in_file` on each file
- `"Create a summary file for alice's resume"` → calls `read_file` then `write_file`

### Success Criteria
- All 4 demo queries produce correct tool dispatch and natural language responses
- Unknown tool name returns graceful error
- Invalid arguments return graceful error

### Git Commit
```bash
git add llm_file_assistant.py
git commit -m "Phase 7: Wire LLM tool calling with full dispatch-execute-return loop"
```

---

## Phase 8 — Validation & Error Handling Hardening

### Goal
Add comprehensive security validation and robust error handling across all modules.

### Files to Modify
- `fs_tools.py` — add path validation, error codes
- `llm_file_assistant.py` — add input sanitization, API error handling
- `config.py` — finalize security constants

### Security Hardening Checklist

#### Path Validation (`fs_tools.py`)
- [ ] `validate_path(filepath)` helper: resolves path, checks against `BASE_DIR`
- [ ] Reject paths with `..` components
- [ ] Reject absolute paths outside `BASE_DIR`
- [ ] Extension whitelist check before any file I/O

#### LLM Input Sanitization
- [ ] Trim and validate user input before sending to LLM
- [ ] Reject empty queries
- [ ] Cap input length (e.g., 4000 chars)
- [ ] Catch `openai.APIError`, `openai.RateLimitError`, `openai.AuthenticationError`

#### Tool Argument Validation
- [ ] Validate all required arguments are present before dispatch
- [ ] Type-check arguments before passing to tools
- [ ] Return structured error if arguments are malformed

### Error Code Registry (`config.py`)
```python
class ErrorCode:
    FILE_NOT_FOUND = "FILE_NOT_FOUND"
    DIR_NOT_FOUND = "DIR_NOT_FOUND"
    UNSUPPORTED_FORMAT = "UNSUPPORTED_FORMAT"
    PERMISSION_DENIED = "PERMISSION_DENIED"
    PATH_TRAVERSAL = "PATH_TRAVERSAL_DETECTED"
    PARSE_ERROR = "PARSE_ERROR"
    WRITE_ERROR = "WRITE_ERROR"
    EMPTY_FILE = "EMPTY_FILE"
    INVALID_ARGS = "INVALID_ARGS"
    UNKNOWN_TOOL = "UNKNOWN_TOOL"
    LLM_API_ERROR = "LLM_API_ERROR"
```

### Success Criteria
- All security tests pass (path traversal, invalid extension, missing file)
- LLM API errors are caught and return user-friendly messages
- `pytest tests/ -v` all pass including security tests

### Git Commit
```bash
git add fs_tools.py llm_file_assistant.py config.py tests/
git commit -m "Phase 8: Add security validation, error hardening, and error code registry"
```

---

## Phase 9 — README

### Goal
Write comprehensive documentation for setup, usage, architecture, and demo.

### File to Create
- `README.md`

### README Structure
```markdown
# LLM-Powered File System Assistant

## Overview
## Architecture Diagram
## Setup
  - Prerequisites
  - Installation
  - Environment Variables
## Running the Assistant
  - Interactive Mode
  - Single Query Mode
## Sample Prompts & Expected Output
## Project Structure
## Tool Reference
## Testing
## Troubleshooting
## Assumptions
## License
```

### Success Criteria
- README renders correctly on GitHub
- All setup steps are accurate and tested
- Architecture section references `ArchitecturePlan.md`

### Git Commit
```bash
git add README.md
git commit -m "Phase 9: Add comprehensive README with setup, architecture, and demo guide"
```

---

## Phase 10 — Demo Checklist & Final Review

### Goal
End-to-end validation, repository cleanup, and push to GitHub.

### Checklist

#### Code Quality
- [ ] All functions have type annotations and docstrings
- [ ] PEP8 compliance (`flake8 .` passes)
- [ ] No hardcoded secrets
- [ ] No debug `print()` statements left in production code

#### Tests
- [ ] `pytest tests/ -v` — all tests pass
- [ ] Test coverage > 80%

#### Security
- [ ] Path traversal test fails gracefully
- [ ] `.env` not in git history
- [ ] All API keys in `.env` only

#### Demo Flow
- [ ] `git clone` → `pip install` → `python llm_file_assistant.py` works from scratch
- [ ] All 5 sample queries return correct tool dispatch
- [ ] Summary file is written to `outputs/` successfully

#### GitHub Repository
- [ ] Repo `LLM-Powered-File-System-Assistant` is created and public
- [ ] All 10 phase commits are present
- [ ] README displays correctly on GitHub
- [ ] Clone and run instructions are verified

### Final Git Push
```bash
git branch -M main
git remote add origin https://github.com/<username>/LLM-Powered-File-System-Assistant.git
git push -u origin main
```

### Git Commit
```bash
git add .
git commit -m "Phase 10: Final review, cleanup, and demo-ready state"
```

---

## Appendix: Commit History Blueprint

| # | Commit Message |
|---|----------------|
| 1 | `Phase 1: Initialize project structure with directories and config stubs` |
| 2 | `Phase 2: Add requirements.txt with pinned dependencies` |
| 3 | `Phase 3: Implement fs_tools.py with read, list, write, search functions` |
| 4 | `Phase 4: Add unit tests for all fs_tools functions (happy, invalid, edge cases)` |
| 5 | `Phase 5: Add 10 dummy resume files (txt, pdf, docx) with mixed skills` |
| 6 | `Phase 6: Add LLM integration with OpenAI client and tool schemas` |
| 7 | `Phase 7: Wire LLM tool calling with full dispatch-execute-return loop` |
| 8 | `Phase 8: Add security validation, error hardening, and error code registry` |
| 9 | `Phase 9: Add comprehensive README with setup, architecture, and demo guide` |
| 10 | `Phase 10: Final review, cleanup, and demo-ready state` |

---

*← See [RequirementPlan.md](./RequirementPlan.md) for requirements | See [ArchitecturePlan.md](./ArchitecturePlan.md) for system design →*
