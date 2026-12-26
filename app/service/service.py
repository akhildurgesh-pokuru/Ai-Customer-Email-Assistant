
from app.chains.chains import analyze_email, generate_reply

from app.schemas.schemas import CustomerEmail, EmailResponse


# Process the complete customer email workflow

def process_email(email: CustomerEmail) -> EmailResponse:

    # Step 1 - Analyze the customer email

    analysis = analyze_email(email)

    # Step 2 - Generate a reply using the email and analysis

    reply = generate_reply(email, analysis)

    # Step 3 - Combine the analysis and reply

    response = EmailResponse(
        analysis=analysis,
        reply=reply
    )

    return response
