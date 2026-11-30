
from graph import email_graph


def main():
    # Sample email
    initial_state = {
    

        "email": {
            "sender": "manager@company.com",
            "subject": "Project Meeting Schedule",
            "body": "Hi, our project meeting is scheduled for tomorrow at 10 AM. Please join the meeting."
        },
        "email_category": None,
        "spam_reason": None,
        "is_spam": None,
        "email_draft": None,
        "messages": []
    }

    # Run the LangGraph workflow
    try:
        result = email_graph.invoke(initial_state)

    except Exception as error:
        print("\n========== ALFRED EMAIL ASSISTANT ==========")
        print("Sorry! Alfred could not process this email.")
        print(f"Error: {error}")
        print("Please check your internet connection and Gemini API.")
        print("============================================")
        return

    # Display final results
    print("\n========== ALFRED EMAIL ASSISTANT ==========")
    print(f"Sender: {result['email']['sender']}")
    print(f"Subject: {result['email']['subject']}")
    print(f"Spam: {result['is_spam']}")
    print(f"Spam Reason: {result['spam_reason']}")
    print(f"Category: {result['email_category']}")
    print(f"Draft Response: {result['email_draft']}")
    print("============================================")


if __name__ == "__main__":
    main()
