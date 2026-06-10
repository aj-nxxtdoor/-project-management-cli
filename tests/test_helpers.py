"""
tests/test_helpers.py — Unit tests for utility helper functions.
Run with: pytest tests/
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.helpers import (
    generate_id, validate_email, validate_date, format_date, truncate
)


class TestGenerateId:
    def test_generates_string(self):
        assert isinstance(generate_id(), str)

    def test_prefix_included(self):
        uid = generate_id("u")
        assert uid.startswith("u-")

    def test_uniqueness(self):
        ids = {generate_id("u") for _ in range(100)}
        assert len(ids) == 100


class TestValidateEmail:
    def test_valid_emails(self):
        assert validate_email("alice@example.com") is True
        assert validate_email("user.name+tag@sub.domain.org") is True

    def test_invalid_emails(self):
        assert validate_email("not-an-email") is False
        assert validate_email("@nodomain.com") is False
        assert validate_email("missing@") is False
        assert validate_email("") is False


class TestValidateDate:
    def test_valid_date(self):
        assert validate_date("2026-07-01") is True

    def test_empty_date_is_valid(self):
        """Due date is optional; blank/None counts as valid."""
        assert validate_date("") is True
        assert validate_date(None) is True

    def test_invalid_formats(self):
        assert validate_date("01-07-2026") is False
        assert validate_date("2026/07/01") is False
        assert validate_date("not-a-date") is False


class TestFormatDate:
    def test_formats_correctly(self):
        assert format_date("2026-06-10") == "Jun 10, 2026"

    def test_fallback_on_invalid(self):
        assert format_date("bad-input") == "bad-input"
        assert format_date(None) == "—"
        assert format_date("") == "—"


class TestTruncate:
    def test_short_string_unchanged(self):
        assert truncate("Hello", 10) == "Hello"

    def test_exact_length_unchanged(self):
        assert truncate("Hello!", 6) == "Hello!"

    def test_long_string_truncated(self):
        result = truncate("A" * 60, 50)
        assert len(result) == 50
        assert result.endswith("...")
