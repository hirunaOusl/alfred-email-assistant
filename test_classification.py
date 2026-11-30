
from nodes import classify_email

"""test_state = {
    "email": {
        "sender": "unknown@example.com",
        "subject": "Congratulations! You won a free prize",
        "body": "Click here to claim your prize. You have won $10,000."
    }
}"""

test_state = {
    "email": {
        "sender": "manager@company.com",
        "subject": "Project Meeting Schedule",
        "body": "Hi, our project meeting is scheduled for tomorrow at 10 AM. Please join the meeting."
    }
}

result = classify_email(test_state)

print("\nClassification Result:")
print(result)
