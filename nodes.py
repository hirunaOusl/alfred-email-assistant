from state import EmailState
from llm import llm

def read_email(state: EmailState)-> dict:
    """Read the incoming email from the workflow state."""

    email = state["email"]

    sender = email["sender"]
    subject = email["subject"]
    body = email["body"]

    print("Alfred received a new email")
    print(f"Sender:{sender}")
    print(f"Subject:{subject}")
    print(f"Body:{body}")

    return{
        "messages": state["messages"]+[
            {
                "role": "system",
                "content": f"Email received from {sender}"
            }
        ]
    }



def classify_email(state: EmailState) -> dict:
    """Classify incoming email as spam or legitimate using Gemini AI."""

    email = state["email"]

    prompt = f"""
    You are an email security assistant.

    Analyze the following email and determine whether it is spam or legitimate.

    Email Subject: {email['subject']}
    Email Body: {email['body']}

    Consider:
    - Suspicious links
    - Phishing attempts
    - Fake prizes or offers
    - Requests for sensitive information
    - Unusual payment requests

    Return your answer in exactly this format:

    SPAM: YES or NO
    REASON: A short explanation
    """

    response = llm.invoke(prompt)

    # Extract text from Gemini response
    if isinstance(response.content, list):
        result = " ".join(
            item["text"]
            for item in response.content
            if isinstance(item, dict) and item.get("type") == "text"
        )
    else:
        result = response.content

    is_spam = "SPAM: YES" in result.upper()

    spam_reason = None

    if is_spam:
        spam_reason = result.split("REASON:", 1)[-1].strip()

    print(f"AI Spam Detection: {is_spam}")

    return {
        "is_spam": is_spam,
        "spam_reason": spam_reason
    }


def route_email(state: EmailState) -> str:
    """Route email based on spam classification."""

    if state["is_spam"]:
        return "spam"

    return "legitimate"


def handle_spam(state: EmailState) -> dict:
    """Handle an email classified as spam."""

    print("Alfred detected a spam email.")
    print(f"Reason: {state['spam_reason']}")

    return {
        "messages": state["messages"] + [
            {
                "role": "system",
                "content": "Spam email detected and flagged."
            }
        ]
    }



def draft_response(state: EmailState) -> dict:
    """Generate a professional email response using Gemini AI."""

    email = state["email"]
    category = state["email_category"]

    print("Alfred is preparing an AI response...")

    prompt = f"""
    You are Alfred, a professional email assistant.

    Write a polite, professional and natural email reply.

    Original Email:
    Sender: {email['sender']}
    Subject: {email['subject']}
    Body: {email['body']}

    Email Category: {category}

    Instructions:
    - Understand the sender's message before replying.
    - Write a relevant response based on the original email.
    - Use a professional and friendly tone.
    - Keep the response concise and clear.
    - Do not invent facts, promises, dates or commitments.
    - Do not send the email. Only prepare a draft.
    - Do not include explanations outside the email draft.
    - Never make commitments on behalf of the user.
    - Never confirm meeting attendance unless explicitly instructed.
    - If the user's intention is unknown, use a neutral acknowledgement.
    - Never claim that an action has been completed unless confirmed.
    - End with "Best regards,\\nAlfred".

    Generate the email reply:
    """

    response = llm.invoke(prompt)

    if isinstance(response.content, list):
        draft = " ".join(
            item["text"]
            for item in response.content
            if isinstance(item, dict) and item.get("type") == "text"
        )
    else:
        draft = response.content

    print("AI email draft generated successfully.")

    return {
        "email_draft": draft.strip()
    }



def categorize_email(state: EmailState) -> dict:
    """Categorize a legitimate email using Gemini AI."""

    email = state["email"]

    prompt = f"""
    You are an intelligent email categorization assistant.

    Analyze the following email and select the most appropriate category.

    Email Subject: {email['subject']}
    Email Body: {email['body']}

    Available categories:
    - Work: Office tasks, meetings, projects, business communication.
    - Personal: Friends, family, personal events and activities.
    - Finance: Invoices, payments, banking, bills and financial matters.
    - Support: Customer support, technical issues, help requests and complaints.
    - Other: Emails that do not fit into the above categories.

    Return ONLY one category name.
    Do not provide explanations or additional text.
    """

    response = llm.invoke(prompt)

    if isinstance(response.content, list):
        result = " ".join(
            item["text"]
            for item in response.content
            if isinstance(item, dict) and item.get("type") == "text"
        )
    else:
        result = response.content

    category = result.strip().capitalize()

    valid_categories = ["Work", "Personal", "Finance", "Support", "Other"]

    if category not in valid_categories:
        category = "Other"

    print(f"AI Email Category: {category}")

    return {
        "email_category": category
    }
