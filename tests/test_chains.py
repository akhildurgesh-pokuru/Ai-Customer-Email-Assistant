
from unittest.mock import patch, Mock

from langchain_core.runnables import RunnableLambda

from app.chains.chains import get_analysis_chain, analyze_email

from app.schemas.schemas import EmailAnalysis

from app.sample_emails.sample_emails import SAMPLE_EMAILS


# Test 1 - Verify the construction of the analysis chain

def test_get_analysis_chain():

    get_analysis_chain.cache_clear()

    try:

        with patch("app.chains.chains.get_llm") as mock_get_llm:

            mock_llm = Mock()

            mock_get_llm.return_value = mock_llm

            mock_llm.with_structured_output.return_value = (
                RunnableLambda(lambda prompt: None)
            )

            chain = get_analysis_chain()

            assert chain is not None

            mock_llm.with_structured_output.assert_called_once_with(
                EmailAnalysis
            )

    finally:

        get_analysis_chain.cache_clear()


# Test 2 - Verify the analyze_email function

def test_analyze_email():

    email = SAMPLE_EMAILS[0]

    expected_analysis = EmailAnalysis(
        category="billing",
        sentiment="negative",
        urgency="high",
        summary="Customer reports a duplicate payment.",
        key_details=["Duplicate payment"]
    )

    with patch("app.chains.chains.get_analysis_chain") as mock_get_chain:

        mock_chain = Mock()

        mock_get_chain.return_value = mock_chain

        mock_chain.invoke.return_value = expected_analysis

        result = analyze_email(email)

        mock_chain.invoke.assert_called_once_with({

            **email.model_dump(),

            "validation_feedback": ""

        })

        assert isinstance(result, EmailAnalysis)

        assert result.category == "billing"

        assert result.sentiment == "negative"

        assert result.urgency == "high"


# Test 3 - Verify the actual analysis chain execution

def test_analysis_chain_execution():

    email = SAMPLE_EMAILS[0]

    expected_analysis = EmailAnalysis(
        category="billing",
        sentiment="negative",
        urgency="high",
        summary="Customer reports a duplicate payment.",
        key_details=["Duplicate payment"]
    )

    def fake_model(prompt):

        messages = prompt.to_messages()

        assert email.sender_name in messages[1].content

        assert email.body in messages[1].content

        return expected_analysis

    get_analysis_chain.cache_clear()

    try:

        with patch("app.chains.chains.get_llm") as mock_get_llm:

            mock_llm = Mock()

            mock_get_llm.return_value = mock_llm

            mock_llm.with_structured_output.return_value = (
                RunnableLambda(fake_model)
            )

            result = analyze_email(email)

            assert result == expected_analysis

    finally:

        get_analysis_chain.cache_clear()
