
from pydantic import BaseModel

from app.schemas.schemas import EmailResponse

from evaluation.dataset import EvaluationCase


# Store the evaluation result of one customer email

class EvaluationResult(BaseModel):

    case_id: str

    category_correct: bool

    sentiment_correct: bool

    urgency_correct: bool

    human_review_correct: bool

    reply_structure_valid: bool

    forbidden_phrases_absent: bool

    latency_seconds: float


# Compare expected results with actual AI results

def evaluate_response(
    case: EvaluationCase,
    response: EmailResponse,
    latency_seconds: float
) -> EvaluationResult:

    # Evaluate category classification

    category_correct = (
        response.analysis.category
        == case.expected_category
    )

    # Evaluate sentiment classification

    sentiment_correct = (
        response.analysis.sentiment
        == case.expected_sentiment
    )

    # Evaluate urgency classification

    urgency_correct = (
        response.analysis.urgency
        == case.expected_urgency
    )

    # Evaluate human review decision

    human_review_correct = (
        response.reply.needs_human_review
        == case.expected_human_review
    )

    # Verify the reply contains a subject and body

    reply_structure_valid = bool(

        response.reply.subject.strip()

        and response.reply.body.strip()

    )

    # Combine the reply subject and body

    reply_text = (
        response.reply.subject
        + "\n"
        + response.reply.body
    ).casefold()

    # Check for forbidden phrases

    forbidden_phrases_absent = all(

        phrase.casefold() not in reply_text

        for phrase in case.forbidden_phrases

    )

    # Return the evaluation result

    return EvaluationResult(

        case_id=case.case_id,

        category_correct=category_correct,

        sentiment_correct=sentiment_correct,

        urgency_correct=urgency_correct,

        human_review_correct=human_review_correct,

        reply_structure_valid=reply_structure_valid,

        forbidden_phrases_absent=forbidden_phrases_absent,

        latency_seconds=latency_seconds

    )


# Calculate overall evaluation metrics

def calculate_metrics(
    results: list[EvaluationResult]
) -> dict:

    total = len(results)

    if total == 0:

        return {}

    metrics = {

        "total_evaluated": total,

        "category_accuracy": round(
            sum(r.category_correct for r in results)
            / total * 100,
            2
        ),

        "sentiment_accuracy": round(
            sum(r.sentiment_correct for r in results)
            / total * 100,
            2
        ),

        "urgency_accuracy": round(
            sum(r.urgency_correct for r in results)
            / total * 100,
            2
        ),

        "human_review_accuracy": round(
            sum(r.human_review_correct for r in results)
            / total * 100,
            2
        ),

        "reply_structure_pass_rate": round(
            sum(r.reply_structure_valid for r in results)
            / total * 100,
            2
        ),

        "forbidden_phrase_pass_rate": round(
            sum(r.forbidden_phrases_absent for r in results)
            / total * 100,
            2
        ),

        "average_latency_seconds": round(
            sum(r.latency_seconds for r in results)
            / total,
            2
        )

    }

    return metrics
