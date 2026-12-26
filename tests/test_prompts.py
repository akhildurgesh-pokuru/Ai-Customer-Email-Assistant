from app.prompts.prompts import ANALYSIS_PROMPT, REPLY_PROMPT

from app.sample_emails.sample_emails import SAMPLE_EMAILS

from app.guidelines.guidelines import COMPANY_GUIDELINES

from app.schemas.schemas import EmailAnalysis


def test_analysis_prompt_variables():

    assert set(ANALYSIS_PROMPT.input_variables) == {
        "sender_name",
        "subject",
        "body"
    }


def test_analysis_prompt_formatting():

    email = SAMPLE_EMAILS[0]

    result = ANALYSIS_PROMPT.invoke(
        email.model_dump()
    )

    messages = result.to_messages()

    assert len(messages) == 2

    assert messages[0].type == "system"

    assert messages[1].type == "human"

    assert email.sender_name in messages[1].content

    assert email.subject in messages[1].content

    assert email.body in messages[1].content


def test_reply_prompt_variables():

    assert set(REPLY_PROMPT.input_variables) == {
        "sender_name",
        "subject",
        "body",
        "analysis"
    }


def test_company_guidelines_integration():

    assert (
        REPLY_PROMPT.partial_variables["guidelines"]
        == COMPANY_GUIDELINES
    )


def test_reply_prompt_formatting():

    email = SAMPLE_EMAILS[0]

    analysis = EmailAnalysis(
        category="billing",
        sentiment="negative",
        urgency="high",
        summary="Customer was charged twice.",
        key_details=["Order 4821"]
    )

    result = REPLY_PROMPT.invoke({

        **email.model_dump(),

        "analysis": analysis.model_dump_json()

    })

    messages = result.to_messages()

    assert COMPANY_GUIDELINES in messages[0].content

    assert email.body in messages[1].content

    assert analysis.model_dump_json() in messages[1].content