
from app.prompts.prompts import ANALYSIS_PROMPT, REPLY_PROMPT
from app.llm.llm import get_llm
from functools import lru_cache
from langchain_core.runnables import Runnable
from app.schemas.schemas import EmailAnalysis, CustomerEmail, ReplyDraft
from app.retry.retry import invoke_with_retry


@lru_cache
def get_analysis_chain() -> Runnable:

    llm = get_llm()

    structured_llm = llm.with_structured_output(
        EmailAnalysis
    )

    chain = ANALYSIS_PROMPT | structured_llm

    return chain


def analyze_email(email : CustomerEmail) -> EmailAnalysis:

    chain = get_analysis_chain()

    result = invoke_with_retry(
        chain=chain,
        input_data=email.model_dump(),
        schema=EmailAnalysis,
        operation="Email analysis"
    )

    return result



@lru_cache
def get_reply_chain() -> Runnable:

    llm = get_llm()

    structured_llm = llm.with_structured_output(
        ReplyDraft
    )

    chain = REPLY_PROMPT | structured_llm

    return chain


def generate_reply(email : CustomerEmail, analysis : EmailAnalysis) -> ReplyDraft:

    chain = get_reply_chain()

    input_data = {

        **email.model_dump(),

        "analysis": analysis.model_dump_json()

    }

    result = invoke_with_retry(
        chain=chain,
        input_data=input_data,
        schema=ReplyDraft,
        operation="Reply generation"
    )

    # Enforce mandatory human review

    if (
        analysis.urgency == "high"
        or analysis.category == "refund"
        or analysis.category == "billing"
    ):

        result = result.model_copy(
            update={"needs_human_review": True}
        )

    return result
