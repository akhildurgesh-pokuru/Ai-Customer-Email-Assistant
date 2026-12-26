import pytest

from pydantic import ValidationError

from app.schemas.schemas import (
    CustomerEmail,
    EmailAnalysis,
    ReplyDraft,
    EmailResponse
)


def test_valid_customer_email():

    email = CustomerEmail(
        sender_name="Anita",
        subject="Duplicate payment",
        body="I was charged twice for order 4821."
    )

    assert email.sender_name == "Anita"


def test_invalid_customer_email():

    with pytest.raises(ValidationError):

        CustomerEmail(
            sender_name="Anita",
            subject="Duplicate payment",
            body="   "
        )


def test_invalid_urgency():

    with pytest.raises(ValidationError) as exc_info:

        EmailAnalysis(
            category="billing",
            sentiment="negative",
            urgency="extremely urgent",
            summary="Customer was charged twice.",
            key_details=["Order 4821"]
        )

    error = exc_info.value.errors()[0]

    assert error["loc"] == ("urgency",)

    assert error["type"] == "literal_error"


def test_combined_email_response():

    analysis = EmailAnalysis(
        category="billing",
        sentiment="negative",
        urgency="high",
        summary="Customer was charged twice.",
        key_details=["Order 4821"]
    )

    reply = ReplyDraft(
        subject="Re: Duplicate payment",
        body="Hi Anita, we are sorry about the issue.",
        needs_human_review=True
    )

    response = EmailResponse(
        analysis=analysis,
        reply=reply
    )

    assert response.analysis.category == "billing"

    assert response.reply.needs_human_review is True