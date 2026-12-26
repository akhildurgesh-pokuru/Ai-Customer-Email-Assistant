
import logging

from fastapi import FastAPI, HTTPException, status

from app.schemas.schemas import CustomerEmail, EmailResponse

from app.service.service import process_email

from app.exceptions.exceptions import (
    EmailAssistantError,
    RetryExhaustedError
)

# loggind is used to record what is happening inside the application
# This creates a logger associated with the current Python module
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
    response_model=EmailResponse,         # Validates and serializes the outgoing response
    status_code=status.HTTP_200_OK
)
def process_customer_email(
    email: CustomerEmail
) -> EmailResponse:

    # reject empty customer email fields
    # all returns true if all the feilds contains valuable input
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

    # suppose the result of llm does not satisfies the pydantic schema and it reties, if all the retries are finished
    # then it executes retry exhausted exception
    except RetryExhaustedError:

        logger.warning(
            "AI structured output validation retries exhausted."
        )

        raise HTTPException(
            # we have used 502 because the application depends upon external service and the required valid response can be obtained
            status_code=status.HTTP_502_BAD_GATEWAY,

            detail=(
                "The AI service could not generate "
                "a valid response."
            )

        )

    # This catches other application-specific errors belonging to the EmailAssistantError exception class
    except EmailAssistantError:

        logger.warning("Email processing failed.")

        raise HTTPException(

            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,

            detail="Email processing failed."

        )

    except Exception as error:

        # if we have value error, like invalid value has entered by client, it is defined by the type(error) and added in %s
        logger.error(
            "Unexpected email processing failure: %s",
            type(error).__name__
        )


        # it catches unexpected exceptions like type error, value error, attribute error
        raise HTTPException(

            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,

            detail="An unexpected error occurred."

        )
