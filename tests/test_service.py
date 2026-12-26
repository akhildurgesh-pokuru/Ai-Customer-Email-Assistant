
from unittest.mock import patch, Mock

import pytest

from app.service.service import process_email

from app.schemas.schemas import (
    EmailAnalysis,
    ReplyDraft,
    EmailResponse
)

from app.sample_emails.sample_emails import SAMPLE_EMAILS

from app.exceptions.exceptions import RetryExhaustedError


# Sample validated email analysis

EXPECTED_ANALYSIS = EmailAnalysis(
    category="billing",
    sentiment="negative",
    urgency="high",
    summary="Customer reports a duplicate payment.",
    key_details=["Duplicate payment"]
)


# Sample validated reply

EXPECTED_REPLY = ReplyDraft(
    subject="Regarding your payment",
    body="Dear Anita, thank you for contacting us.",
    needs_human_review=True
)


# Test 1 - Verify complete email processing

def test_process_email():

    email = SAMPLE_EMAILS[0]

    with patch("app.service.service.analyze_email") as mock_analysis:

        with patch("app.service.service.generate_reply") as mock_reply:

            mock_analysis.return_value = EXPECTED_ANALYSIS

            mock_reply.return_value = EXPECTED_REPLY

            result = process_email(email)

            assert isinstance(result, EmailResponse)

            assert result.analysis == EXPECTED_ANALYSIS

            assert result.reply == EXPECTED_REPLY


# Test 2 - Verify correct arguments are passed

def test_process_email_arguments():

    email = SAMPLE_EMAILS[0]

    with patch("app.service.service.analyze_email") as mock_analysis:

        with patch("app.service.service.generate_reply") as mock_reply:

            mock_analysis.return_value = EXPECTED_ANALYSIS

            mock_reply.return_value = EXPECTED_REPLY

            process_email(email)

            mock_analysis.assert_called_once_with(email)

            mock_reply.assert_called_once_with(
                email,
                EXPECTED_ANALYSIS
            )


# Test 3 - Verify the execution order

def test_process_email_execution_order():

    email = SAMPLE_EMAILS[0]

    manager = Mock()

    with patch("app.service.service.analyze_email") as mock_analysis:

        with patch("app.service.service.generate_reply") as mock_reply:

            manager.attach_mock(
                mock_analysis,
                "analyze_email"
            )

            manager.attach_mock(
                mock_reply,
                "generate_reply"
            )

            mock_analysis.return_value = EXPECTED_ANALYSIS

            mock_reply.return_value = EXPECTED_REPLY

            process_email(email)

            execution_order = [
                item[0] for item in manager.mock_calls
            ]

            assert execution_order == [
                "analyze_email",
                "generate_reply"
            ]


# Test 4 - Reply generation should not execute
# if email analysis fails

def test_analysis_failure():

    email = SAMPLE_EMAILS[0]

    with patch("app.service.service.analyze_email") as mock_analysis:

        with patch("app.service.service.generate_reply") as mock_reply:

            mock_analysis.side_effect = RetryExhaustedError(
                "Email analysis failed after 2 attempts."
            )

            with pytest.raises(
                RetryExhaustedError,
                match="Email analysis failed"
            ):

                process_email(email)

            mock_analysis.assert_called_once_with(email)

            mock_reply.assert_not_called()


# Test 5 - Verify reply generation failure propagates

def test_reply_failure():

    email = SAMPLE_EMAILS[0]

    with patch("app.service.service.analyze_email") as mock_analysis:

        with patch("app.service.service.generate_reply") as mock_reply:

            mock_analysis.return_value = EXPECTED_ANALYSIS

            mock_reply.side_effect = RetryExhaustedError(
                "Reply generation failed after 2 attempts."
            )

            with pytest.raises(
                RetryExhaustedError,
                match="Reply generation failed"
            ):

                process_email(email)

            mock_analysis.assert_called_once_with(email)

            mock_reply.assert_called_once_with(
                email,
                EXPECTED_ANALYSIS
            )


# Test 6 - Verify complete response serialization

def test_response_serialization():

    email = SAMPLE_EMAILS[0]

    with patch("app.service.service.analyze_email") as mock_analysis:

        with patch("app.service.service.generate_reply") as mock_reply:

            mock_analysis.return_value = EXPECTED_ANALYSIS

            mock_reply.return_value = EXPECTED_REPLY

            result = process_email(email)

            data = result.model_dump()

            assert "analysis" in data

            assert "reply" in data

            assert data["analysis"]["category"] == "billing"

            assert data["reply"]["needs_human_review"] is True
