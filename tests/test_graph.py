import pytest
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import nodes
from graph import email_graph


def test_legitimate_email_workflow(monkeypatch):
    responses = iter([
        "SPAM: NO\nREASON: No suspicious activity found.",
        "Work",
        "Thank you for your email. I will review the meeting details."
    ])

    monkeypatch.setattr(
        nodes,
        "llm",
        SimpleNamespace(
            invoke=lambda prompt: SimpleNamespace(
                content=next(responses)
            )
        )
    )

    initial_state = {
        "email": {
            "sender": "manager@company.com",
            "subject": "Project Meeting",
            "body": "Please join tomorrow's meeting."
        },
        "email_category": None,
        "spam_reason": None,
        "is_spam": None,
        "email_draft": None,
        "messages": []
    }

    result = email_graph.invoke(initial_state)

    assert result["is_spam"] is False
    assert result["email_category"] == "Work"
    assert result["email_draft"] == (
        "Thank you for your email. I will review the meeting details."
    )


def test_spam_email_workflow(monkeypatch):
    responses = iter([
        "SPAM: YES\nREASON: Suspicious link detected."
    ])

    monkeypatch.setattr(
        nodes,
        "llm",
        SimpleNamespace(
            invoke=lambda prompt: SimpleNamespace(
                content=next(responses)
            )
        )
    )

    initial_state = {
        "email": {
            "sender": "unknown@example.com",
            "subject": "You won a prize!",
            "body": "Click this suspicious link to claim your prize."
        },
        "email_category": None,
        "spam_reason": None,
        "is_spam": None,
        "email_draft": None,
        "messages": []
    }

    result = email_graph.invoke(initial_state)

    assert result["is_spam"] is True
    assert result["spam_reason"] == "SUSPICIOUS LINK DETECTED."
    assert result["email_category"] is None
    assert result["email_draft"] is None

def test_workflow_rejects_invalid_email():
    initial_state = {
        "email": {
            "sender": "",
            "subject": "Project Meeting",
            "body": "Please join tomorrow's meeting."
        },
        "email_category": None,
        "spam_reason": None,
        "is_spam": None,
        "email_draft": None,
        "messages": []
    }

    with pytest.raises(ValueError, match="sender"):
        email_graph.invoke(initial_state)