# ExecutionPlan.md
## LLM-Powered File System Assistant — Step-by-Step Execution Guides

> **Document Version:** 1.0  
> **Related Docs:** [RequirementPlan.md](./RequirementPlan.md) | [ImplementationPlan.md](./ImplementationPlan.md) | [ArchitecturePlan.md](./ArchitecturePlan.md)

---

## Prerequisites

Before starting, verify:

```bash
# Python 3.9+
python3 --version          # Expected: Python 3.9.x or higher

# pip
pip --version               # Expected: pip 23.x+

# git
git --version               # Expected: git 2.x+

# GitHub CLI (optional but recommended)
gh --version                # Expected: gh 2.x+
```

---

## PHASE 1 — Project Structure Setup

### Step 1.1 — Navigate to project root
```bash
cd /Users/sumankumar1/Downloads/CopilotLab/LocalProject/AirtribeCourse/Projects/AI/LLM_POWERED_FILE_SYSTEM
```

### Step 1.2 — Create directory structure
```bash
mkdir -p resumes outputs tests/fixtures logs
```

### Step 1.3 — Create stub Python files
```bash
touch fs_tools.py
touch llm_file_assistant.py
touch tool_schemas.py
touch config.py
touch tests/__init__.py
touch tests/test_fs_tools.py
touch tests/test_dispatcher.py
```

### Step 1.4 — Create `.env.example`
```bash
cat > .env.example << 'EOF'
# Copy this file to .env and fill in your values
# NEVER commit .env to version control

OPENAI_API_KEY=your-openai-api-key-here
OPENAI_MODEL=gpt-4o
BASE_DIR=./
LOG_LEVEL=INFO
EOF
```

### Step 1.5 — Create `.gitignore`
```bash
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*.so
*.egg
*.egg-info/
dist/
build/

# Virtual environments
.venv/
venv/
env/
ENV/

# Secrets (NEVER commit)
.env
*.env

# OS files
.DS_Store
Thumbs.db

# Runtime outputs (gitignored; re-generated)
outputs/
logs/
*.log

# Test artifacts
.pytest_cache/
.coverage
htmlcov/

# IDE
.vscode/
.idea/
*.swp
EOF
```

### Step 1.6 — Create stub `README.md`
```bash
echo "# LLM-Powered File System Assistant\n> Full documentation coming in Phase 9." > README.md
```

### Step 1.7 — Initialize Git
```bash
git init
git add .
git commit -m "Phase 1: Initialize project structure with directories and config stubs"
```

### ✅ Verify Phase 1
```bash
# Check structure
find . -not -path './.git/*' -not -path './.venv/*' | sort

# Check .env is NOT tracked
git status | grep -v ".git"

# Expected output: all listed files tracked, no .env file
```

---

## PHASE 2 — Dependencies

### Step 2.1 — Create `requirements.txt`
```bash
cat > requirements.txt << 'EOF'
# LLM Integration
openai>=1.0.0

# File Parsing
pdfplumber>=0.10.0
python-docx>=0.8.11

# Configuration
python-dotenv>=1.0.0

# Testing
pytest>=7.4.0
pytest-mock>=3.12.0
EOF
```

### Step 2.2 — Create and activate virtual environment
```bash
# Create
python3 -m venv .venv

# Activate (macOS/Linux)
source .venv/bin/activate

# Activate (Windows)
# .venv\Scripts\activate
```

### Step 2.3 — Install dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 2.4 — Create local `.env` file
```bash
cp .env.example .env
# Now edit .env and add your real OPENAI_API_KEY:
# OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxx
```

### Step 2.5 — Verify imports
```bash
python3 -c "import openai, pdfplumber, docx, dotenv, pytest; print('All imports OK')"
```

### Step 2.6 — Commit
```bash
git add requirements.txt
git commit -m "Phase 2: Add requirements.txt with pinned dependencies"
```

### ✅ Verify Phase 2
```bash
pip list | grep -E "openai|pdfplumber|python-docx|python-dotenv|pytest"
# All five packages should appear with correct versions
```

---

## PHASE 3 — Implement `fs_tools.py`

### Step 3.1 — Implement `config.py`

Create `config.py` with all constants and error codes:

```python
# config.py
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent.resolve()
ALLOWED_EXTENSIONS = {'.txt', '.pdf', '.docx'}
DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")
MAX_INPUT_LENGTH = 4000
MAX_FILE_SIZE_MB = 10
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

class ErrorCode:
    FILE_NOT_FOUND     = "FILE_NOT_FOUND"
    DIR_NOT_FOUND      = "DIR_NOT_FOUND"
    UNSUPPORTED_FORMAT = "UNSUPPORTED_FORMAT"
    PERMISSION_DENIED  = "PERMISSION_DENIED"
    PATH_TRAVERSAL     = "PATH_TRAVERSAL_DETECTED"
    PARSE_ERROR        = "PARSE_ERROR"
    WRITE_ERROR        = "WRITE_ERROR"
    EMPTY_FILE         = "EMPTY_FILE"
    INVALID_ARGS       = "INVALID_ARGS"
    UNKNOWN_TOOL       = "UNKNOWN_TOOL"
    LLM_API_ERROR      = "LLM_API_ERROR"
    FILE_TOO_LARGE     = "FILE_TOO_LARGE"
```

### Step 3.2 — Implement `fs_tools.py`

Key implementation notes:
- `validate_path()` must be called first in every function
- All parsers wrapped in try/except
- Response helpers `_build_success()` and `_build_error()` ensure consistent output
- See `ArchitecturePlan.md` Section 5.1 for path validation sequence

Core skeleton:
```python
# fs_tools.py
from pathlib import Path
from datetime import datetime
from config import BASE_DIR, ALLOWED_EXTENSIONS, ErrorCode, MAX_FILE_SIZE_MB
import pdfplumber
from docx import Document

def validate_path(filepath: str, must_exist: bool = True) -> tuple[bool, Path, str]:
    """Validate filepath against BASE_DIR and extension whitelist."""
    ...

def _build_success(data: dict) -> dict:
    return {"success": True, **data}

def _build_error(error: str, code: str, **kwargs) -> dict:
    return {"success": False, "error": error, "code": code, **kwargs}

def read_file(filepath: str) -> dict: ...
def list_files(directory: str, extension: str = None) -> dict: ...
def write_file(filepath: str, content: str) -> dict: ...
def search_in_file(filepath: str, keyword: str) -> dict: ...
```

### Step 3.3 — Quick smoke test
```bash
# Write a test resume
echo "Python developer with 5 years experience" > resumes/test_smoke.txt

python3 -c "
from fs_tools import read_file, list_files
print(list_files('resumes'))
print(read_file('resumes/test_smoke.txt'))
"
```

### Step 3.4 — Commit
```bash
git add fs_tools.py config.py
git commit -m "Phase 3: Implement fs_tools.py with read, list, write, search functions"
```

### ✅ Verify Phase 3
```bash
python3 -c "from fs_tools import read_file, list_files, write_file, search_in_file; print('fs_tools OK')"
```

---

## PHASE 4 — Unit Testing

### Step 4.1 — Create test fixtures
```bash
# Create small test files
echo "Alice Johnson\nSkills: Python, Machine Learning, TensorFlow" > tests/fixtures/sample_resume.txt
echo "" > tests/fixtures/empty_file.txt
# Create a tiny valid PDF and DOCX for testing (or use pytest-mock to avoid binary creation)
```

### Step 4.2 — Implement `tests/test_fs_tools.py`

Each test group structure:
```python
import pytest
from unittest.mock import patch, mock_open
from pathlib import Path
from fs_tools import read_file, list_files, write_file, search_in_file

class TestReadFile:
    def test_happy_path_txt(self): ...
    def test_file_not_found(self): ...
    def test_empty_file(self): ...
    def test_path_traversal_blocked(self): ...
    def test_unsupported_extension(self): ...
    def test_permission_denied(self): ...

class TestListFiles:
    def test_happy_path(self): ...
    def test_with_extension_filter(self): ...
    def test_directory_not_found(self): ...
    def test_empty_directory(self): ...

class TestWriteFile:
    def test_happy_path(self, tmp_path): ...
    def test_path_traversal_blocked(self): ...
    def test_creates_parent_dirs(self, tmp_path): ...

class TestSearchInFile:
    def test_keyword_found(self): ...
    def test_keyword_not_found(self): ...
    def test_case_insensitive(self): ...
    def test_file_not_found(self): ...
```

### Step 4.3 — Run tests
```bash
pytest tests/test_fs_tools.py -v --tb=short
```

### Step 4.4 — Commit
```bash
git add tests/
git commit -m "Phase 4: Add unit tests for all fs_tools functions (happy, invalid, edge cases)"
```

### ✅ Verify Phase 4
```bash
pytest tests/ -v
# Expected: all tests PASSED, 0 failures
```

---

## PHASE 5 — Dummy Resumes

### Step 5.1 — Create 10 dummy resumes

Create in `resumes/` directory. Mix of `.txt`, `.docx`, `.pdf`.

**TXT resumes (easiest — plain text):**
```bash
# resume_alice_johnson.txt, resume_david_lee.txt, 
# resume_grace_chen.txt, resume_james_nguyen.txt, resume_irene_taylor.txt
```

Each TXT resume format:
```
FULL NAME
Email: name@example.com | Phone: +1-555-000-0000 | GitHub: github.com/name

SUMMARY
<2-3 sentences about the candidate>

SKILLS
<comma-separated skills including target keywords>

WORK EXPERIENCE
<Role> at <Company> | <Date range>
- <Achievement 1>
- <Achievement 2>

EDUCATION
<Degree> in <Field>, <University>, <Year>
```

**DOCX resumes** (use python-docx to generate):
```python
# generate_resumes.py (helper script, not committed as permanent)
from docx import Document

def create_docx_resume(filename, name, skills, experience):
    doc = Document()
    doc.add_heading(name, 0)
    doc.add_heading('Skills', level=1)
    doc.add_paragraph(skills)
    doc.add_heading('Experience', level=1)
    doc.add_paragraph(experience)
    doc.save(f'resumes/{filename}')

create_docx_resume('resume_bob_smith.docx', 'Bob Smith',
    'Java, Spring Boot, Microservices, SQL, Docker',
    'Senior Java Developer at TechCorp | 2020-2024')
# ... more resumes
```

**PDF resumes** (use fpdf2 or reportlab if available; otherwise convert from txt using CLI tools):
```bash
pip install fpdf2
python3 -c "
from fpdf import FPDF

def make_pdf(filename, content_lines):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('Helvetica', size=11)
    for line in content_lines:
        pdf.cell(0, 8, line, ln=True)
    pdf.output(f'resumes/{filename}')

make_pdf('resume_carol_white.pdf', [
    'Carol White', 'carol@example.com',
    'SKILLS: SQL, PostgreSQL, Data Analysis, Tableau, Excel',
    'EXPERIENCE: Data Analyst at DataCorp | 2019-2024'
])
"
```

### Step 5.2 — Verify resumes
```bash
python3 -c "
from fs_tools import list_files, search_in_file
files = list_files('resumes')
print(f'Total resumes: {files[\"count\"]}')

# Search test
result = search_in_file('resumes/resume_alice_johnson.txt', 'Python')
print(f'Python matches in alice: {result[\"count\"]}')
"
```

### Step 5.3 — Commit
```bash
git add resumes/
git commit -m "Phase 5: Add 10 dummy resume files (txt, pdf, docx) with mixed skills"
```

### ✅ Verify Phase 5
```bash
ls resumes/ | wc -l   # Expected: 10
python3 -c "from fs_tools import list_files; r=list_files('resumes'); print(r['count'])"  # Expected: 10
```

---

## PHASE 6 — LLM Integration

### Step 6.1 — Implement `tool_schemas.py`

Define all 4 tool schemas in OpenAI JSON Schema format.

```python
# tool_schemas.py
READ_FILE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "read_file",
        "description": "Read the full text content of a file. Supports .txt, .pdf, .docx",
        "parameters": {
            "type": "object",
            "properties": {
                "filepath": {"type": "string", "description": "Relative path to file from project root"}
            },
            "required": ["filepath"]
        }
    }
}
# ... LIST_FILES_SCHEMA, WRITE_FILE_SCHEMA, SEARCH_IN_FILE_SCHEMA

ALL_TOOL_SCHEMAS = [READ_FILE_SCHEMA, LIST_FILES_SCHEMA, WRITE_FILE_SCHEMA, SEARCH_IN_FILE_SCHEMA]
```

### Step 6.2 — Implement base `llm_file_assistant.py`

```python
# llm_file_assistant.py
import os
import json
from openai import OpenAI
from dotenv import load_dotenv
from config import DEFAULT_MODEL, MAX_INPUT_LENGTH
from tool_schemas import ALL_TOOL_SCHEMAS
from fs_tools import read_file, list_files, write_file, search_in_file

load_dotenv()

TOOL_REGISTRY = {
    "read_file": read_file,
    "list_files": list_files,
    "write_file": write_file,
    "search_in_file": search_in_file,
}

class FileAssistant:
    def __init__(self, model: str = DEFAULT_MODEL):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = model
        self.history = [
            {"role": "system", "content": 
             "You are a helpful Resume File Assistant. Use the provided tools to read, list, search, and write resume files. Always use tools when file operations are needed."}
        ]
    
    def chat(self, user_message: str) -> str: ...
    def _call_tools(self, tool_calls) -> list: ...
    def run(self): ...
```

### Step 6.3 — Test API connection (no tools yet)
```bash
python3 -c "
from llm_file_assistant import FileAssistant
a = FileAssistant()
print(a.chat('Hello, can you help me with resumes?'))
"
```

### Step 6.4 — Commit
```bash
git add llm_file_assistant.py tool_schemas.py
git commit -m "Phase 6: Add LLM integration with OpenAI client and tool schemas"
```

### ✅ Verify Phase 6
```bash
# Should respond with a natural language message (no tool calls yet)
python3 -c "from llm_file_assistant import FileAssistant; a=FileAssistant(); print(a.chat('hello'))"
```

---

## PHASE 7 — Tool Calling Wiring

### Step 7.1 — Implement full tool calling loop

Implement `FileAssistant.chat()` and `FileAssistant._call_tools()`:

```python
def chat(self, user_message: str) -> str:
    # Validate input
    if not user_message or not user_message.strip():
        return "Please enter a valid query."
    if len(user_message) > MAX_INPUT_LENGTH:
        return f"Query too long. Max {MAX_INPUT_LENGTH} characters."
    
    self.history.append({"role": "user", "content": user_message})
    
    # LLM call with tools
    response = self.client.chat.completions.create(
        model=self.model,
        messages=self.history,
        tools=ALL_TOOL_SCHEMAS,
        tool_choice="auto"
    )
    
    msg = response.choices[0].message
    
    # If tool calls requested
    while msg.tool_calls:
        self.history.append(msg)
        tool_results = self._call_tools(msg.tool_calls)
        self.history.extend(tool_results)
        
        # Get next response
        response = self.client.chat.completions.create(
            model=self.model,
            messages=self.history,
            tools=ALL_TOOL_SCHEMAS
        )
        msg = response.choices[0].message
    
    self.history.append({"role": "assistant", "content": msg.content})
    return msg.content

def _call_tools(self, tool_calls) -> list:
    results = []
    for tc in tool_calls:
        name = tc.function.name
        try:
            args = json.loads(tc.function.arguments)
        except json.JSONDecodeError:
            result = {"success": False, "error": "Invalid JSON in tool arguments", "code": "INVALID_ARGS"}
            args = {}
        else:
            result = dispatch_tool(name, args)
        
        results.append({
            "role": "tool",
            "tool_call_id": tc.id,
            "content": json.dumps(result)
        })
    return results
```

### Step 7.2 — Test all 4 demo queries
```bash
python3 -c "
from llm_file_assistant import FileAssistant
a = FileAssistant()

queries = [
    'List all resumes in the resumes folder',
    'Read the resume for Alice Johnson',
    'Find resumes mentioning Python experience',
]

for q in queries:
    print(f'\n=== Query: {q} ===')
    print(a.chat(q))
    print()
"
```

### Step 7.3 — Commit
```bash
git add llm_file_assistant.py
git commit -m "Phase 7: Wire LLM tool calling with full dispatch-execute-return loop"
```

### ✅ Verify Phase 7
```bash
# All 3 queries above should return correct tool dispatch and natural language responses
# list_files should trigger for query 1
# read_file should trigger for query 2
# search_in_file should trigger multiple times for query 3
```

---

## PHASE 8 — Validation & Error Handling Hardening

### Step 8.1 — Harden `validate_path()` in `fs_tools.py`

Ensure:
```python
def validate_path(filepath: str, must_exist: bool = True, for_write: bool = False) -> tuple[bool, Path | None, str]:
    if not filepath or not filepath.strip():
        return False, None, "Empty filepath provided"
    
    try:
        resolved = (BASE_DIR / filepath).resolve()
    except Exception:
        return False, None, "Invalid path"
    
    # CRITICAL: Path traversal check
    if not str(resolved).startswith(str(BASE_DIR)):
        return False, None, f"Path traversal detected: {filepath}"
    
    # Extension check (skip for directories)
    if not for_write or '.' in Path(filepath).suffix:
        ext = resolved.suffix.lower()
        if ext and ext not in ALLOWED_EXTENSIONS:
            return False, None, f"Unsupported file format: {ext}"
    
    # Existence check
    if must_exist and not resolved.exists():
        return False, None, f"File not found: {filepath}"
    
    return True, resolved, ""
```

### Step 8.2 — Add OpenAI error handling in `llm_file_assistant.py`
```python
import openai

# In FileAssistant.chat():
try:
    response = self.client.chat.completions.create(...)
except openai.AuthenticationError:
    return "Authentication failed. Check your OPENAI_API_KEY in .env"
except openai.RateLimitError:
    return "Rate limit reached. Please wait and try again."
except openai.APIError as e:
    return f"LLM API error: {str(e)}"
```

### Step 8.3 — Add security tests
```bash
# Add to tests/test_fs_tools.py:
def test_path_traversal_blocked():
    result = read_file("../../etc/passwd")
    assert result["success"] is False
    assert result["code"] == "PATH_TRAVERSAL_DETECTED"

def test_unsupported_extension_blocked():
    result = read_file("resumes/malicious.exe")
    assert result["success"] is False
    assert result["code"] == "UNSUPPORTED_FORMAT"
```

### Step 8.4 — Run all tests
```bash
pytest tests/ -v --tb=short
```

### Step 8.5 — Commit
```bash
git add fs_tools.py llm_file_assistant.py config.py tests/
git commit -m "Phase 8: Add security validation, error hardening, and error code registry"
```

### ✅ Verify Phase 8
```bash
# Path traversal should be blocked
python3 -c "from fs_tools import read_file; print(read_file('../../etc/passwd'))"
# Expected: {'success': False, 'code': 'PATH_TRAVERSAL_DETECTED', ...}

pytest tests/ -v
# All tests PASSED
```

---

## PHASE 9 — README

### Step 9.1 — Write full `README.md`

Sections to include (see `RequirementPlan.md` Section 3.4 FR-16):

```markdown
# LLM-Powered File System Assistant

## Overview
...

## Architecture
> See ArchitecturePlan.md for detailed system design

## Prerequisites
- Python 3.9+
- OpenAI API key

## Installation
git clone ...
cd LLM_POWERED_FILE_SYSTEM
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # Add your OPENAI_API_KEY

## Running
python3 llm_file_assistant.py

## Sample Prompts
- "List all resumes in the resumes folder"
- "Find resumes mentioning Python experience"
- "Read Alice Johnson's resume"
- "Create a summary file for Bob Smith's resume"
- "Which resumes mention Java or Spring Boot?"

## Project Structure
...

## Tool Reference
...

## Testing
pytest tests/ -v

## Troubleshooting
...
```

### Step 9.2 — Commit
```bash
git add README.md
git commit -m "Phase 9: Add comprehensive README with setup, architecture, and demo guide"
```

### ✅ Verify Phase 9
```bash
# README must be present and non-empty
cat README.md | wc -l  # Should be > 50 lines
```

---

## PHASE 10 — Final Review & GitHub Push

### Step 10.1 — Final linting check
```bash
# Install flake8 if not present
pip install flake8
flake8 fs_tools.py llm_file_assistant.py config.py tool_schemas.py --max-line-length=120
```

### Step 10.2 — Final test run
```bash
pytest tests/ -v --tb=long
```

### Step 10.3 — End-to-end demo run
```bash
# Clean outputs dir first
rm -f outputs/*

# Start assistant
python3 llm_file_assistant.py
# Run these queries:
# 1. List all resumes in the resumes folder
# 2. Find resumes mentioning Python experience
# 3. Read Alice Johnson's resume
# 4. Create a summary file for Bob Smith
# 5. exit
```

### Step 10.4 — Final commit
```bash
git add .
git commit -m "Phase 10: Final review, cleanup, and demo-ready state"
```

### Step 10.5 — Create GitHub Repository
```bash
# Using GitHub CLI (recommended)
gh repo create LLM-Powered-File-System-Assistant \
    --public \
    --description "LLM-powered resume file assistant with OpenAI tool calling and Python file system tools" \
    --source=. \
    --remote=origin \
    --push

# OR manually:
# 1. Go to https://github.com/new
# 2. Name: LLM-Powered-File-System-Assistant
# 3. Visibility: Public
# 4. Do NOT add README/gitignore (we have them locally)
# 5. Create repository
```

### Step 10.6 — Push to GitHub
```bash
# If using manual creation:
git remote add origin https://github.com/<your-username>/LLM-Powered-File-System-Assistant.git
git branch -M main
git push -u origin main
```

### Step 10.7 — Verify GitHub repo
```bash
# Check remote
git remote -v

# Verify all commits are pushed
git log --oneline

# Confirm on GitHub:
# - All 10 commits present
# - README renders correctly
# - .env is NOT in repository
# - All source files present
```

### ✅ Final Verification Checklist

```
CODE
[ ] All 4 fs_tools functions work correctly
[ ] Path traversal returns error (not crash)
[ ] Unsupported extension returns error
[ ] LLM API errors are caught gracefully

TESTS
[ ] pytest tests/ -v — all PASS
[ ] No hardcoded file paths in tests

SECURITY
[ ] .env NOT in git history (git log --all --full-history -- .env)
[ ] No API keys in source code (git grep -i "sk-")
[ ] Path traversal blocked in all 4 tools
[ ] write_file validates destination path

DEMO
[ ] 10 resume files in resumes/
[ ] All 5 sample queries produce correct output
[ ] outputs/ directory created by write_file query

REPOSITORY
[ ] GitHub repo is public and accessible
[ ] README renders on GitHub
[ ] Clone + install + run works on a fresh clone
[ ] All 10 phase commits visible in git log
```

---

## Troubleshooting

| Problem | Likely Cause | Fix |
|---------|-------------|-----|
| `AuthenticationError` | Invalid or missing API key | Check `.env` file has correct `OPENAI_API_KEY` |
| `ModuleNotFoundError: openai` | venv not activated | `source .venv/bin/activate` |
| `PATH_TRAVERSAL_DETECTED` | Path outside BASE_DIR | Use relative paths: `resumes/file.txt` not `/abs/path` |
| `UNSUPPORTED_FORMAT` | Wrong file extension | Only `.txt`, `.pdf`, `.docx` are supported |
| `PARSE_ERROR` on PDF | Corrupted or scanned PDF | Replace with text-based PDF or use `.txt` |
| LLM not calling tools | Wrong model | Use `gpt-4o` or `gpt-3.5-turbo` (not `gpt-4-vision`) |
| `RateLimitError` | Too many requests | Wait 60s and retry; check your OpenAI usage |

---

*← See [ArchitecturePlan.md](./ArchitecturePlan.md) for system design | Implementation starts from Phase 1 ↑*
