
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.api.api import app

from app.schemas.schemas import (
    CustomerEmail,
    EmailAnalysis,
    ReplyDraft,
    EmailResponse
)

from app.exceptions.exceptions import (
    EmailAssistantError,
    RetryExhaustedError
)


# Initialize the FastAPI testing client

client = TestClient(app)


# Sample request data

VALID_REQUEST = {

    "sender_name": "Anita",

    "subject": "Duplicate payment",

    "body": "I was charged twice for my order."

}


# Expected AI-generated response

EXPECTED_RESPONSE = EmailResponse(

    analysis=EmailAnalysis(

        category="billing",

        sentiment="negative",

        urgency="high",

        summary="Customer reports a duplicate payment.",

        key_details=["Duplicate payment"]

    ),

    reply=ReplyDraft(

        subject="Regarding your payment",

        body="Dear Anita, thank you for contacting us.",

        needs_human_review=True

    )

)


# Test 1 - Verify health check endpoint

def test_health_check():

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "healthy"
    }


# Test 2 - Successfully process customer email

def test_process_customer_email():

    with patch("app.api.api.process_email") as mock_service:

        mock_service.return_value = EXPECTED_RESPONSE

        response = client.post(

            "/api/v1/emails/process",

            json=VALID_REQUEST

        )

        assert response.status_code == 200

        assert response.json() == (
            EXPECTED_RESPONSE.model_dump()
        )


# Test 3 - Verify the service receives CustomerEmail

def test_service_layer_integration():

    with patch("app.api.api.process_email") as mock_service:

        mock_service.return_value = EXPECTED_RESPONSE

        response = client.post(

            "/api/v1/emails/process",

            json=VALID_REQUEST

        )

        assert response.status_code == 200

        expected_email = CustomerEmail(
            **VALID_REQUEST
        )

        mock_service.assert_called_once_with(
            expected_email
        )


# Test 4 - Reject missing email body

def test_missing_email_body():

    invalid_request = {

        "sender_name": "Anita",

        "subject": "Duplicate payment"

    }

    with patch("app.api.api.process_email") as mock_service:

        response = client.post(

            "/api/v1/emails/process",

            json=invalid_request

        )

        assert response.status_code == 422

        mock_service.assert_not_called()


# Test 5 - Reject empty email body

def test_empty_email_body():

    invalid_request = {

        **VALID_REQUEST,

        "body": ""

    }

    with patch("app.api.api.process_email") as mock_service:

        response = client.post(

            "/api/v1/emails/process",

            json=invalid_request

        )

        assert response.status_code == 422

        mock_service.assert_not_called()


# Test 6 - Reject whitespace-only email body

def test_whitespace_email_body():

    invalid_request = {

        **VALID_REQUEST,

        "body": "   "

    }

    with patch("app.api.api.process_email") as mock_service:

        response = client.post(

            "/api/v1/emails/process",

            json=invalid_request

        )

        assert response.status_code == 422

        mock_service.assert_not_called()


# Test 7 - Handle exhausted AI validation retries

def test_retry_exhausted_error():

    with patch("app.api.api.process_email") as mock_service:

        mock_service.side_effect = RetryExhaustedError(
            "Email analysis failed after 2 attempts."
        )

        response = client.post(

            "/api/v1/emails/process",

            json=VALID_REQUEST

        )

        assert response.status_code == 502

        assert response.json() == {

            "detail": (
                "The AI service could not generate "
                "a valid response."
            )

        }


# Test 8 - Handle application errors

def test_email_assistant_error():

    with patch("app.api.api.process_email") as mock_service:

        mock_service.side_effect = EmailAssistantError(
            "Email processing failed."
        )

        response = client.post(

            "/api/v1/emails/process",

            json=VALID_REQUEST

        )

        assert response.status_code == 500

        assert response.json() == {
            "detail": "Email processing failed."
        }


# Test 9 - Handle unexpected errors

def test_unexpected_error():

    with patch("app.api.api.process_email") as mock_service:

        mock_service.side_effect = ConnectionError(
            "Gemini connection failed."
        )

        response = client.post(

            "/api/v1/emails/process",

            json=VALID_REQUEST

        )

        assert response.status_code == 500

        assert response.json() == {
            "detail": "An unexpected error occurred."
        }


# Test 10 - Verify independent email processing

def test_multiple_email_requests():

    second_request = {

        "sender_name": "Rahul",

        "subject": "Feature request",

        "body": "Please introduce dark mode."

    }

    second_response = EmailResponse(

        analysis=EmailAnalysis(

            category="feature_request",

            sentiment="neutral",

            urgency="low",

            summary="Customer requests dark mode.",

            key_details=["Dark mode"]

        ),

        reply=ReplyDraft(

            subject="Regarding your feature request",

            body="Dear Rahul, thank you for your suggestion.",

            needs_human_review=False

        )

    )

    with patch("app.api.api.process_email") as mock_service:

        mock_service.side_effect = [

            EXPECTED_RESPONSE,

            second_response

        ]

        first = client.post(

            "/api/v1/emails/process",

            json=VALID_REQUEST

        )

        second = client.post(

            "/api/v1/emails/process",

            json=second_request

        )

        assert first.status_code == 200

        assert second.status_code == 200

        assert first.json()["analysis"]["category"] == (
            "billing"
        )

        assert second.json()["analysis"]["category"] == (
            "feature_request"
        )

        assert mock_service.call_count == 2

        assert mock_service.call_args_list[0].args[0] == (
            CustomerEmail(**VALID_REQUEST)
        )

        assert mock_service.call_args_list[1].args[0] == (
            CustomerEmail(**second_request)
        )
