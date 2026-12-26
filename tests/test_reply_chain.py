
from unittest.mock import patch, Mock

from langchain_core.runnables import RunnableLambda

from app.chains.chains import (
    get_reply_chain,
    generate_reply
)

from app.schemas.schemas import EmailAnalysis, ReplyDraft

from app.sample_emails.sample_emails import SAMPLE_EMAILS


# Test 1 - Verify the construction of the reply chain

def test_get_reply_chain():

    get_reply_chain.cache_clear()

    try:

        with patch("app.chains.chains.get_llm") as mock_get_llm:

            mock_llm = Mock()

            mock_get_llm.return_value = mock_llm

            mock_llm.with_structured_output.return_value = (
                RunnableLambda(lambda prompt: None)
            )

            chain = get_reply_chain()

            assert chain is not None

            mock_llm.with_structured_output.assert_called_once_with(
                ReplyDraft
            )

    finally:

        get_reply_chain.cache_clear()


# Test 2 - Verify the generate_reply function

def test_generate_reply():

    email = SAMPLE_EMAILS[0]

    analysis = EmailAnalysis(
        category="billing",
        sentiment="negative",
        urgency="medium",
        summary="Customer reports a duplicate payment.",
        key_details=["Duplicate payment"]
    )

    expected_reply = ReplyDraft(
        subject="Regarding your payment",
        body="Dear Anita, thank you for contacting us.",
        needs_human_review=True
    )

    with patch("app.chains.chains.get_reply_chain") as mock_get_chain:

        mock_chain = Mock()

        mock_get_chain.return_value = mock_chain

        mock_chain.invoke.return_value = expected_reply

        result = generate_reply(email, analysis)

        mock_chain.invoke.assert_called_once_with({

            **email.model_dump(),

            "analysis": analysis.model_dump_json(),

            "validation_feedback": ""

        })

        assert isinstance(result, ReplyDraft)

        assert result == expected_reply


# Test 3 - High urgency emails require human review

def test_high_urgency_requires_human_review():

    email = SAMPLE_EMAILS[2]

    analysis = EmailAnalysis(
        category="technical",
        sentiment="negative",
        urgency="high",
        summary="Customer reports a login issue.",
        key_details=["Login issue"]
    )

    ai_reply = ReplyDraft(
        subject="Regarding your login issue",
        body="Thank you for contacting us.",
        needs_human_review=False
    )

    with patch("app.chains.chains.get_reply_chain") as mock_get_chain:

        mock_get_chain.return_value.invoke.return_value = ai_reply

        result = generate_reply(email, analysis)

        assert result.needs_human_review is True


# Test 4 - Refund emails require human review

def test_refund_requires_human_review():

    email = SAMPLE_EMAILS[3]

    analysis = EmailAnalysis(
        category="refund",
        sentiment="neutral",
        urgency="medium",
        summary="Customer requests a refund.",
        key_details=["Refund request"]
    )

    ai_reply = ReplyDraft(
        subject="Regarding your refund request",
        body="Thank you for contacting us.",
        needs_human_review=False
    )

    with patch("app.chains.chains.get_reply_chain") as mock_get_chain:

        mock_get_chain.return_value.invoke.return_value = ai_reply

        result = generate_reply(email, analysis)

        assert result.needs_human_review is True


# Test 5 - Low risk emails do not require mandatory human review

def test_low_risk_reply():

    email = SAMPLE_EMAILS[1]

    analysis = EmailAnalysis(
        category="feature_request",
        sentiment="positive",
        urgency="low",
        summary="Customer suggests a new feature.",
        key_details=["Dark mode"]
    )

    ai_reply = ReplyDraft(
        subject="Thank you for your suggestion",
        body="We appreciate your feedback.",
        needs_human_review=False
    )

    with patch("app.chains.chains.get_reply_chain") as mock_get_chain:

        mock_get_chain.return_value.invoke.return_value = ai_reply

        result = generate_reply(email, analysis)

        assert result.needs_human_review is False


# Test 6 - Verify the actual reply chain execution

def test_reply_chain_execution():

    email = SAMPLE_EMAILS[0]

    analysis = EmailAnalysis(
        category="billing",
        sentiment="negative",
        urgency="medium",
        summary="Customer reports a duplicate payment.",
        key_details=["Duplicate payment"]
    )

    expected_reply = ReplyDraft(
        subject="Regarding your payment",
        body="Thank you for contacting us.",
        needs_human_review=True
    )

    def fake_model(prompt):

        messages = prompt.to_messages()

        assert email.body in messages[1].content

        assert analysis.model_dump_json() in messages[1].content

        return expected_reply

    get_reply_chain.cache_clear()

    try:

        with patch("app.chains.chains.get_llm") as mock_get_llm:

            mock_llm = Mock()

            mock_get_llm.return_value = mock_llm

            mock_llm.with_structured_output.return_value = (
                RunnableLambda(fake_model)
            )

            result = generate_reply(email, analysis)

            assert result == expected_reply

    finally:

        get_reply_chain.cache_clear()


# Test 7 - Billing emails require mandatory human review

def test_billing_requires_human_review():

    email = SAMPLE_EMAILS[0]

    analysis = EmailAnalysis(
        category="billing",
        sentiment="negative",
        urgency="medium",
        summary="Customer reports a duplicate payment.",
        key_details=["Duplicate payment"]
    )

    ai_reply = ReplyDraft(
        subject="Regarding your payment",
        body="Thank you for contacting us.",
        needs_human_review=False
    )

    with patch("app.chains.chains.get_reply_chain") as mock_get_chain:

        mock_get_chain.return_value.invoke.return_value = ai_reply

        result = generate_reply(email, analysis)

        assert result.needs_human_review is True
