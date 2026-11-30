import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
import nodes

from nodes import read_email, classify_email, categorize_email, draft_response


def test_read_email_success():
    state = {
        "email": {
            "sender": "manager@company.com",
            "subject": "Project Meeting",
            "body": "Please join tomorrow's meeting."
        },
        "messages": []
    }

    result = read_email(state)

    assert result["messages"] == [
        {
            "role": "system",
            "content": "Email received from manager@company.com"
        }
    ]


def test_read_email_rejects_missing_email():
    state = {
        "email": None,
        "messages": []
    }

    with pytest.raises(ValueError, match="dictionary"):
        read_email(state)


@pytest.mark.parametrize("field", ["sender", "subject", "body"])
def test_read_email_rejects_empty_fields(field):
    email = {
        "sender": "manager@company.com",
        "subject": "Project Meeting",
        "body": "Please join tomorrow's meeting."
    }

    email[field] = ""

    state = {
        "email": email,
        "messages": []
    }

    with pytest.raises(ValueError, match=field):
        read_email(state)

def test_classify_email_legitimate(monkeypatch):
    mock_response = SimpleNamespace(
        content="SPAM: NO\nREASON: No suspicious activity found."
    )

    monkeypatch.setattr(
        nodes,
        "llm",
        SimpleNamespace(invoke=lambda prompt: mock_response)
    )

    state = {
        "email": {
            "sender": "manager@company.com",
            "subject": "Project Meeting",
            "body": "Please join tomorrow's meeting."
        }
    }

    result = classify_email(state)

    assert result["is_spam"] is False
    assert result["spam_reason"] is None


def test_classify_email_spam(monkeypatch):
    mock_response = SimpleNamespace(
        content="SPAM: YES\nREASON: Suspicious link detected."
    )

    monkeypatch.setattr(
        nodes,
        "llm",
        SimpleNamespace(invoke=lambda prompt: mock_response)
    )

    state = {
        "email": {
            "sender": "unknown@example.com",
            "subject": "You won a prize!",
            "body": "Click this suspicious link to claim your prize."
        }
    }

    result = classify_email(state)

    assert result["is_spam"] is True
    assert result["spam_reason"] == "SUSPICIOUS LINK DETECTED."

def test_categorize_email_valid_category(monkeypatch):
    mock_response = SimpleNamespace(content="Work")

    monkeypatch.setattr(
        nodes,
        "llm",
        SimpleNamespace(invoke=lambda prompt: mock_response)
    )

    state = {
        "email": {
            "sender": "manager@company.com",
            "subject": "Project Meeting",
            "body": "Please join tomorrow's meeting."
        }
    }

    result = categorize_email(state)

    assert result["email_category"] == "Work"


def test_categorize_email_invalid_category(monkeypatch):
    mock_response = SimpleNamespace(content="Shopping")

    monkeypatch.setattr(
        nodes,
        "llm",
        SimpleNamespace(invoke=lambda prompt: mock_response)
    )

    state = {
        "email": {
            "sender": "customer@example.com",
            "subject": "Order Information",
            "body": "I need information about my order."
        }
    }

    result = categorize_email(state)

    assert result["email_category"] == "Other"

def test_draft_response_success(monkeypatch):
    mock_response = SimpleNamespace(
        content="Thank you for your email. I will review the meeting details."
    )

    monkeypatch.setattr(
        nodes,
        "llm",
        SimpleNamespace(invoke=lambda prompt: mock_response)
    )

    state = {
        "email": {
            "sender": "manager@company.com",
            "subject": "Project Meeting",
            "body": "Please join tomorrow's meeting."
        },
        "email_category": "Work"
    }

    result = draft_response(state)

    assert result["email_draft"] == (
        "Thank you for your email. I will review the meeting details."
    )


def test_draft_response_rejects_empty_draft(monkeypatch):
    mock_response = SimpleNamespace(content="   ")

    monkeypatch.setattr(
        nodes,
        "llm",
        SimpleNamespace(invoke=lambda prompt: mock_response)
    )

    state = {
        "email": {
            "sender": "manager@company.com",
            "subject": "Project Meeting",
            "body": "Please join tomorrow's meeting."
        },
        "email_category": "Work"
    }

    with pytest.raises(ValueError, match="Email draft is empty"):
        draft_response(state)