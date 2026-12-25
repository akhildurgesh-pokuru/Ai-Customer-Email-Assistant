
import logging

from fastapi import FastAPI, HTTPException, status

from app.schemas import CustomerEmail, EmailResponse

from app.service import process_email

from app.exceptions import (
    EmailAssistantError,
    RetryExhaustedError
)


logger = logging.getLogger(__name__)


# Initialize the FastAPI application

app = FastAPI(

    title="AI Customer Email Assistant",

    description=(
        "Analyze customer emails and generate "
        "professional customer support replies using Gemini."
    ),

    version="1.0.0"

)


# Health check endpoint

@app.get("/health")
def health_check() -> dict:

    return {
        "status": "healthy"
    }


# Process customer email endpoint

@app.post(
    "/api/v1/emails/process",
    response_model=EmailResponse,
    status_code=status.HTTP_200_OK
)
def process_customer_email(
    email: CustomerEmail
) -> EmailResponse:

    # Reject empty customer email fields

    if not all([
        email.sender_name.strip(),
        email.subject.strip(),
        email.body.strip()
    ]):

        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="All email fields are required."
        )

    try:

        # Execute the existing AI service

        response = process_email(email)

        return response

    except RetryExhaustedError:

        logger.warning(
            "AI structured output validation retries exhausted."
        )

        raise HTTPException(

            status_code=status.HTTP_502_BAD_GATEWAY,

            detail=(
                "The AI service could not generate "
                "a valid response."
            )

        )

    except EmailAssistantError:

        logger.warning("Email processing failed.")

        raise HTTPException(

            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,

            detail="Email processing failed."

        )

    except Exception as error:

        logger.error(
            "Unexpected email processing failure: %s",
            type(error).__name__
        )

        raise HTTPException(

            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,

            detail="An unexpected error occurred."

        )
