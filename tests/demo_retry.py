
import logging

from langchain_core.runnables import RunnableLambda

from app.retry.retry import invoke_with_retry

from app.schemas.schemas import EmailAnalysis


logging.basicConfig(level=logging.WARNING)


attempt_count = 0


# Simulate the behaviour of the Gemini model

def fake_model(input_data):

    global attempt_count

    attempt_count += 1

    print(f"\n===== ATTEMPT {attempt_count} =====")

    print(
        "Validation Feedback:",
        input_data["validation_feedback"]
    )

    # Return an invalid response during the first attempt

    if attempt_count == 1:

        return {
            "category": "billing",
            "sentiment": "negative",
            "urgency": "critical",
            "summary": "Duplicate payment",
            "key_details": ["Payment issue"]
        }

    # Return a valid response during the second attempt

    return {
        "category": "billing",
        "sentiment": "negative",
        "urgency": "high",
        "summary": "Duplicate payment",
        "key_details": ["Payment issue"]
    }


# Convert the Python function into a LangChain Runnable

chain = RunnableLambda(fake_model)


# Execute the chain using the retry mechanism

result = invoke_with_retry(
    chain=chain,
    input_data={
        "sender_name": "Anita",
        "subject": "Duplicate payment",
        "body": "I was charged twice."
    },
    schema=EmailAnalysis,
    operation="Email analysis"
)


print("\n===== FINAL VALIDATED RESULT =====\n")

print(result.model_dump_json(indent=4))

print("\nTotal Attempts:", attempt_count)
