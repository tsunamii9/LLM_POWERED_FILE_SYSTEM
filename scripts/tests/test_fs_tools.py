"""
tests/test_fs_tools.py
Unit tests for all four fs_tools functions.

Covers happy path, invalid input, edge cases, and security (path traversal).
Run with:
    cd scripts/
    pytest tests/ -v
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from unittest.mock import MagicMock, mock_open, patch

import pytest

# Ensure the scripts/ directory is on sys.path so imports resolve
sys.path.insert(0, str(Path(__file__).parent.parent))

from fs_tools import list_files, read_file, search_in_file, write_file
from config import BASE_DIR, ErrorCode

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture(autouse=True)
def create_fixture_files(tmp_path):
    """Create tiny sample files used across multiple tests."""
    sample_txt = FIXTURES_DIR / "sample_resume.txt"
    FIXTURES_DIR.mkdir(parents=True, exist_ok=True)
    sample_txt.write_text(
        "Alice Johnson\nSkills: Python, Machine Learning, TensorFlow\nEmail: alice@example.com\n",
        encoding="utf-8",
    )
    empty_txt = FIXTURES_DIR / "empty_file.txt"
    empty_txt.write_text("", encoding="utf-8")
    yield


# ---------------------------------------------------------------------------
# TestReadFile
# ---------------------------------------------------------------------------


class TestReadFile:
    def test_happy_path_txt(self):
        result = read_file("tests/fixtures/sample_resume.txt")
        assert result["success"] is True
        assert "Alice Johnson" in result["content"]
        assert result["metadata"]["extension"] == ".txt"

    def test_file_not_found(self):
        result = read_file("tests/fixtures/does_not_exist.txt")
        assert result["success"] is False
        assert result["code"] == ErrorCode.FILE_NOT_FOUND

    def test_empty_file(self):
        result = read_file("tests/fixtures/empty_file.txt")
        assert result["success"] is False
        assert result["code"] == ErrorCode.EMPTY_FILE

    def test_path_traversal_blocked(self):
        result = read_file("../../etc/passwd")
        assert result["success"] is False
        assert result["code"] == ErrorCode.PATH_TRAVERSAL

    def test_path_traversal_absolute_blocked(self):
        result = read_file("/etc/passwd")
        assert result["success"] is False
        assert result["code"] == ErrorCode.PATH_TRAVERSAL

    def test_unsupported_extension(self):
        result = read_file("tests/fixtures/malicious.exe")
        assert result["success"] is False
        assert result["code"] == ErrorCode.UNSUPPORTED_FORMAT

    def test_empty_filepath(self):
        result = read_file("")
        assert result["success"] is False

    def test_pdf_parse_error_returns_structured(self):
        """pdfplumber raises an error → should return PARSE_ERROR, not crash."""
        # Create a fake .pdf path inside BASE_DIR that exists but is not a real PDF
        fake_pdf = FIXTURES_DIR / "bad.pdf"
        fake_pdf.write_bytes(b"not a real pdf")
        result = read_file("tests/fixtures/bad.pdf")
        assert result["success"] is False
        assert result["code"] == ErrorCode.PARSE_ERROR

    def test_permission_denied_returns_structured(self):
        with patch("fs_tools._read_txt", side_effect=PermissionError):
            result = read_file("tests/fixtures/sample_resume.txt")
        assert result["success"] is False
        assert result["code"] == ErrorCode.PERMISSION_DENIED


# ---------------------------------------------------------------------------
# TestListFiles
# ---------------------------------------------------------------------------


class TestListFiles:
    def test_happy_path(self):
        result = list_files("tests/fixtures")
        assert result["success"] is True
        assert result["count"] >= 1
        names = [f["filename"] for f in result["files"]]
        assert "sample_resume.txt" in names

    def test_with_extension_filter_txt(self):
        result = list_files("tests/fixtures", extension=".txt")
        assert result["success"] is True
        for f in result["files"]:
            assert f["extension"] == ".txt"

    def test_with_extension_filter_no_match(self):
        result = list_files("tests/fixtures", extension=".docx")
        assert result["success"] is True
        assert result["count"] == 0

    def test_directory_not_found(self):
        result = list_files("tests/fixtures/nonexistent_dir")
        assert result["success"] is False
        assert result["code"] == ErrorCode.DIR_NOT_FOUND

    def test_path_traversal_blocked(self):
        result = list_files("../../etc")
        assert result["success"] is False
        assert result["code"] == ErrorCode.PATH_TRAVERSAL

    def test_empty_directory_path(self):
        result = list_files("")
        assert result["success"] is False
        assert result["code"] == ErrorCode.INVALID_ARGS

    def test_file_given_instead_of_dir(self):
        result = list_files("tests/fixtures/sample_resume.txt")
        assert result["success"] is False
        assert result["code"] == ErrorCode.DIR_NOT_FOUND

    def test_extension_without_dot_normalized(self):
        """Extension "txt" (no dot) should work the same as ".txt"."""
        result = list_files("tests/fixtures", extension="txt")
        assert result["success"] is True
        for f in result["files"]:
            assert f["extension"] == ".txt"


# ---------------------------------------------------------------------------
# TestWriteFile
# ---------------------------------------------------------------------------


class TestWriteFile:
    def test_happy_path(self, tmp_path):
        out = BASE_DIR / "outputs" / "test_write_output.txt"
        result = write_file("outputs/test_write_output.txt", "Hello World")
        assert result["success"] is True
        assert out.read_text(encoding="utf-8") == "Hello World"
        out.unlink(missing_ok=True)

    def test_creates_parent_dirs(self, tmp_path):
        result = write_file("outputs/sub/nested/output.txt", "nested content")
        assert result["success"] is True
        out = BASE_DIR / "outputs" / "sub" / "nested" / "output.txt"
        assert out.exists()
        out.unlink(missing_ok=True)
        (BASE_DIR / "outputs" / "sub" / "nested").rmdir()
        (BASE_DIR / "outputs" / "sub").rmdir()

    def test_path_traversal_blocked(self):
        result = write_file("../../evil.txt", "bad content")
        assert result["success"] is False
        assert result["code"] == ErrorCode.PATH_TRAVERSAL

    def test_unsupported_write_extension_blocked(self):
        result = write_file("outputs/bad.exe", "data")
        assert result["success"] is False
        assert result["code"] == ErrorCode.UNSUPPORTED_FORMAT

    def test_none_content(self):
        result = write_file("outputs/none_test.txt", None)
        assert result["success"] is False
        assert result["code"] == ErrorCode.INVALID_ARGS

    def test_permission_denied_returns_structured(self):
        with patch("pathlib.Path.write_text", side_effect=PermissionError):
            result = write_file("outputs/perm_test.txt", "data")
        assert result["success"] is False
        assert result["code"] == ErrorCode.PERMISSION_DENIED


# ---------------------------------------------------------------------------
# TestSearchInFile
# ---------------------------------------------------------------------------


class TestSearchInFile:
    def test_keyword_found(self):
        result = search_in_file("tests/fixtures/sample_resume.txt", "Python")
        assert result["success"] is True
        assert result["count"] >= 1
        assert any("Python" in m["line"] for m in result["matches"])

    def test_keyword_not_found(self):
        result = search_in_file("tests/fixtures/sample_resume.txt", "COBOL")
        assert result["success"] is True
        assert result["count"] == 0
        assert result["matches"] == []

    def test_case_insensitive(self):
        result_lower = search_in_file("tests/fixtures/sample_resume.txt", "python")
        result_upper = search_in_file("tests/fixtures/sample_resume.txt", "PYTHON")
        assert result_lower["count"] == result_upper["count"]

    def test_file_not_found(self):
        result = search_in_file("tests/fixtures/missing.txt", "Python")
        assert result["success"] is False
        assert result["code"] == ErrorCode.FILE_NOT_FOUND

    def test_path_traversal_blocked(self):
        result = search_in_file("../../etc/passwd", "root")
        assert result["success"] is False
        assert result["code"] == ErrorCode.PATH_TRAVERSAL

    def test_empty_keyword(self):
        result = search_in_file("tests/fixtures/sample_resume.txt", "")
        assert result["success"] is False
        assert result["code"] == ErrorCode.INVALID_ARGS

    def test_line_numbers_returned(self):
        result = search_in_file("tests/fixtures/sample_resume.txt", "Skills")
        assert result["success"] is True
        for match in result["matches"]:
            assert "line_number" in match
            assert isinstance(match["line_number"], int)

    def test_parse_error_returns_structured(self):
        fake_pdf = FIXTURES_DIR / "bad2.pdf"
        fake_pdf.write_bytes(b"not a real pdf")
        result = search_in_file("tests/fixtures/bad2.pdf", "Python")
        assert result["success"] is False
        assert result["code"] == ErrorCode.PARSE_ERROR
