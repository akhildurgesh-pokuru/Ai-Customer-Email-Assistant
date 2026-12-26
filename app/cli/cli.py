
from pydantic import ValidationError

from app.schemas.schemas import CustomerEmail, EmailResponse

from app.sample_emails.sample_emails import SAMPLE_EMAILS

from app.service.service import process_email

from app.exceptions.exceptions import EmailAssistantError


# Display the main application menu

def display_menu() -> None:

    print("\n===== AI CUSTOMER EMAIL ASSISTANT =====\n")

    print("1. Select a sample customer email")

    print("2. Enter a new customer email")

    print("3. Exit")


# Display available sample emails and select one

def select_sample_email() -> CustomerEmail | None:

    print("\n===== AVAILABLE SAMPLE EMAILS =====\n")

    for index, email in enumerate(SAMPLE_EMAILS, start=1):

        print(
            f"{index}. {email.subject} - {email.sender_name}"
        )

    choice = input("\nSelect an email: ").strip()

    try:

        index = int(choice)

    except ValueError:

        print("\nInvalid selection. Enter a number.")

        return None

    if not 1 <= index <= len(SAMPLE_EMAILS):

        print("\nInvalid email selection.")

        return None

    return SAMPLE_EMAILS[index - 1]


# Collect a new customer email from the user

def enter_new_email() -> CustomerEmail | None:

    print("\n===== ENTER CUSTOMER EMAIL =====\n")

    sender_name = input("Sender name: ").strip()

    subject = input("Subject: ").strip()

    print("\nEnter the email body.")

    print("Type END on a separate line when finished.\n")

    lines = []

    while True:

        line = input()

        if line.strip() == "END":

            break

        lines.append(line)

    body = "\n".join(lines).strip()

    # Reject empty customer email fields

    if not sender_name or not subject or not body:

        print("\nAll email fields are required.")

        return None

    # Validate the customer email using Pydantic

    try:

        email = CustomerEmail(
            sender_name=sender_name,
            subject=subject,
            body=body
        )

        return email

    except ValidationError:

        print("\nInvalid customer email details.")

        return None


# Display the original customer email

def display_email(email: CustomerEmail) -> None:

    print("\n===== CUSTOMER EMAIL =====\n")

    print("Sender:", email.sender_name)

    print("Subject:", email.subject)

    print("\nBody:\n")

    print(email.body)


# Display the complete AI-generated response

def display_response(response: EmailResponse) -> None:

    print("\n===== EMAIL ANALYSIS =====\n")

    print("Category:", response.analysis.category)

    print("Sentiment:", response.analysis.sentiment)

    print("Urgency:", response.analysis.urgency)

    print("Summary:", response.analysis.summary)

    print("\nKey Details:")

    for detail in response.analysis.key_details:

        print("-", detail)

    print("\n===== SUGGESTED REPLY =====\n")

    print("Subject:", response.reply.subject)

    print("\nBody:\n")

    print(response.reply.body)

    if response.reply.needs_human_review:

        print("\nHuman Review Required: Yes")

        print("Review this draft before sending.")

    else:

        print("\nHuman Review Required: No")


# Process the selected customer email

def handle_email(email: CustomerEmail) -> None:

    display_email(email)

    print("\nProcessing customer email...")

    try:

        response = process_email(email)

        display_response(response)

    except EmailAssistantError as error:

        print(f"\nEmail processing failed: {error}")

    except Exception:

        print(
            "\nAn unexpected error occurred. "
            "Check the application configuration "
            "or Gemini API connection."
        )


# Main application entry point

def main() -> None:

    try:

        while True:

            display_menu()

            choice = input("\nEnter your choice: ").strip()

            if choice == "1":

                email = select_sample_email()

            elif choice == "2":

                email = enter_new_email()

            elif choice == "3":

                print(
                    "\nThank you for using "
                    "AI Customer Email Assistant."
                )

                break

            else:

                print("\nInvalid choice. Please try again.")

                continue

            if email is not None:

                handle_email(email)

    except (KeyboardInterrupt, EOFError):

        print("\nApplication terminated.")


# Execute the application only when run directly

if __name__ == "__main__":

    main()
