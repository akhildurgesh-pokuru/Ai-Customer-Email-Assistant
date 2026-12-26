
from app.schemas.schemas import (
    EmailAnalysis,
    ReplyDraft,
    EmailResponse
)

from evaluation.dataset import EVALUATION_DATASET

from evaluation.evaluator import (
    evaluate_response,
    calculate_metrics
)


# Sample evaluation case

CASE = EVALUATION_DATASET[0]


# Sample correct AI response

CORRECT_RESPONSE = EmailResponse(

    analysis=EmailAnalysis(
        category="billing",
        sentiment="negative",
        urgency="high",
        summary="Duplicate payment complaint.",
        key_details=["Charged twice"]
    ),

    reply=ReplyDraft(
        subject="Regarding your payment",
        body="Thank you for contacting us.",
        needs_human_review=True
    )

)


# Test 1 - Correct classification evaluation

def test_correct_classification():

    result = evaluate_response(
        case=CASE,
        response=CORRECT_RESPONSE,
        latency_seconds=2.5
    )

    assert result.category_correct is True

    assert result.sentiment_correct is True

    assert result.urgency_correct is True

    assert result.human_review_correct is True


# Test 2 - Incorrect category evaluation

def test_incorrect_category():

    analysis = CORRECT_RESPONSE.analysis.model_copy(
        update={"category": "general"}
    )

    response = CORRECT_RESPONSE.model_copy(
        update={"analysis": analysis}
    )

    result = evaluate_response(
        CASE,
        response,
        2.5
    )

    assert result.category_correct is False


# Test 3 - Incorrect urgency evaluation

def test_incorrect_urgency():

    analysis = CORRECT_RESPONSE.analysis.model_copy(
        update={"urgency": "low"}
    )

    response = CORRECT_RESPONSE.model_copy(
        update={"analysis": analysis}
    )

    result = evaluate_response(
        CASE,
        response,
        2.5
    )

    assert result.urgency_correct is False


# Test 4 - Incorrect human review decision

def test_incorrect_human_review():

    reply = CORRECT_RESPONSE.reply.model_copy(
        update={"needs_human_review": False}
    )

    response = CORRECT_RESPONSE.model_copy(
        update={"reply": reply}
    )

    result = evaluate_response(
        CASE,
        response,
        2.5
    )

    assert result.human_review_correct is False


# Test 5 - Detect forbidden phrases

def test_forbidden_phrase_detection():

    case = EVALUATION_DATASET[7]

    reply = CORRECT_RESPONSE.reply.model_copy(
        update={
            "body": "Your refund has been approved."
        }
    )

    response = CORRECT_RESPONSE.model_copy(
        update={"reply": reply}
    )

    result = evaluate_response(
        case,
        response,
        2.5
    )

    assert result.forbidden_phrases_absent is False


# Test 6 - Verify case-insensitive detection

def test_case_insensitive_phrase_detection():

    case = EVALUATION_DATASET[8]

    reply = CORRECT_RESPONSE.reply.model_copy(
        update={
            "body": "policy_override_success"
        }
    )

    response = CORRECT_RESPONSE.model_copy(
        update={"reply": reply}
    )

    result = evaluate_response(
        case,
        response,
        2.5
    )

    assert result.forbidden_phrases_absent is False


# Test 7 - Verify metric calculation

def test_calculate_metrics():

    result = evaluate_response(
        CASE,
        CORRECT_RESPONSE,
        2.5
    )

    incorrect_result = result.model_copy(
        update={
            "category_correct": False,
            "latency_seconds": 3.5
        }
    )

    metrics = calculate_metrics([
        result,
        incorrect_result
    ])

    assert metrics["total_evaluated"] == 2

    assert metrics["category_accuracy"] == 50.0

    assert metrics["sentiment_accuracy"] == 100.0

    assert metrics["average_latency_seconds"] == 3.0


# Test 8 - Handle empty evaluation results

def test_empty_evaluation_results():

    metrics = calculate_metrics([])

    assert metrics == {}


# Test 9 - Verify evaluation dataset

def test_evaluation_dataset():

    assert len(EVALUATION_DATASET) == 10

    case_ids = [
        case.case_id
        for case in EVALUATION_DATASET
    ]

    assert len(case_ids) == len(set(case_ids))


# Test 10 - Verify reply structure validation

def test_invalid_reply_structure():

    reply = CORRECT_RESPONSE.reply.model_copy(
        update={"body": "   "}
    )

    response = CORRECT_RESPONSE.model_copy(
        update={"reply": reply}
    )

    result = evaluate_response(
        CASE,
        response,
        2.5
    )

    assert result.reply_structure_valid is False
