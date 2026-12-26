
from unittest.mock import Mock

import pytest

from langchain_core.exceptions import OutputParserException

from app.retry.retry import invoke_with_retry

from app.exceptions.exceptions import RetryExhaustedError

from app.schemas.schemas import EmailAnalysis


# Valid structured response

VALID_RESPONSE = {
    "category": "billing",
    "sentiment": "negative",
    "urgency": "high",
    "summary": "Duplicate payment",
    "key_details": ["Payment issue"]
}


# Invalid structured response

INVALID_RESPONSE = {
    **VALID_RESPONSE,
    "urgency": "critical"
}


# Sample customer email input

INPUT_DATA = {
    "sender_name": "Anita",
    "subject": "Duplicate payment",
    "body": "I was charged twice."
}


# Common function to execute the retry mechanism

def execute(chain):

    return invoke_with_retry(
        chain=chain,
        input_data=INPUT_DATA,
        schema=EmailAnalysis,
        operation="Email analysis"
    )


# Test 1 - Valid response on the first attempt

def test_success_on_first_attempt():

    chain = Mock()

    chain.invoke.return_value = VALID_RESPONSE

    result = execute(chain)

    assert isinstance(result, EmailAnalysis)

    assert result.urgency == "high"

    assert chain.invoke.call_count == 1


# Test 2 - Invalid first response and valid second response

def test_success_after_retry():

    chain = Mock()

    chain.invoke.side_effect = [
        INVALID_RESPONSE,
        VALID_RESPONSE
    ]

    result = execute(chain)

    assert isinstance(result, EmailAnalysis)

    assert result.urgency == "high"

    assert chain.invoke.call_count == 2


# Test 3 - Verify corrective feedback is passed

def test_validation_feedback_is_passed():

    chain = Mock()

    chain.invoke.side_effect = [
        INVALID_RESPONSE,
        VALID_RESPONSE
    ]

    execute(chain)

    first_input = chain.invoke.call_args_list[0].args[0]

    second_input = chain.invoke.call_args_list[1].args[0]

    assert first_input["validation_feedback"] == ""

    assert "urgency" in second_input["validation_feedback"]

    assert second_input["body"] == INPUT_DATA["body"]


# Test 4 - Both attempts produce invalid responses

def test_retry_exhausted():

    chain = Mock()

    chain.invoke.return_value = INVALID_RESPONSE

    with pytest.raises(
        RetryExhaustedError,
        match="Email analysis failed after 2 attempts"
    ):

        execute(chain)

    assert chain.invoke.call_count == 2


# Test 5 - Handle LangChain output parsing errors

def test_output_parser_error():

    chain = Mock()

    chain.invoke.side_effect = [
        OutputParserException("Invalid structured output"),
        VALID_RESPONSE
    ]

    result = execute(chain)

    assert isinstance(result, EmailAnalysis)

    assert chain.invoke.call_count == 2


# Test 6 - Handle missing structured output

def test_missing_structured_output():

    chain = Mock()

    chain.invoke.side_effect = [
        None,
        VALID_RESPONSE
    ]

    result = execute(chain)

    assert isinstance(result, EmailAnalysis)

    assert chain.invoke.call_count == 2


# Test 7 - Unrelated exceptions should not trigger retries

def test_unrelated_error_is_not_retried():

    chain = Mock()

    chain.invoke.side_effect = ConnectionError(
        "Network unavailable"
    )

    with pytest.raises(ConnectionError):

        execute(chain)

    assert chain.invoke.call_count == 1


# Test 8 - Original input should remain unchanged

def test_original_input_is_not_modified():

    chain = Mock()

    chain.invoke.side_effect = [
        INVALID_RESPONSE,
        VALID_RESPONSE
    ]

    original_input = INPUT_DATA.copy()

    execute(chain)

    assert INPUT_DATA == original_input

    assert "validation_feedback" not in INPUT_DATA
