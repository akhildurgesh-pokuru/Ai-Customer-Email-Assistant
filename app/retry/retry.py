
import logging

from typing import TypeVar

from pydantic import BaseModel, ValidationError

from langchain_core.exceptions import OutputParserException

from langchain_core.runnables import Runnable

from app.exceptions import (
    StructuredOutputError,
    RetryExhaustedError
)


logger = logging.getLogger(__name__)


T = TypeVar("T", bound=BaseModel)


# Generate feedback based on the validation error

def build_validation_feedback(error: Exception) -> str:

    if isinstance(error, ValidationError):

        details = []

        for item in error.errors():

            field = ".".join(
                str(part) for part in item["loc"]
            )

            details.append(
                f"Field: {field}; Error type: {item['type']}"
            )

        return (
            "The previous response failed schema validation. "
            + "; ".join(details)
            + ". Correct these fields using the required schema."
        )

    return (
        "The previous response could not be parsed into "
        "the required schema. Return all required fields "
        "using the correct data types and allowed values."
    )


# Execute the chain and retry once if validation fails

def invoke_with_retry(
    chain: Runnable,
    input_data: dict,
    schema: type[T],
    operation: str
) -> T:

    feedback = ""

    max_attempts = 2

    for attempt in range(1, max_attempts + 1):

        try:

            current_input = {
                **input_data,
                "validation_feedback": feedback
            }

            result = chain.invoke(current_input)

            if result is None:

                raise StructuredOutputError(
                    "No structured response was returned."
                )

            validated_result = schema.model_validate(
                result.model_dump()
                if isinstance(result, BaseModel)
                else result
            )

            return validated_result

        except (
            ValidationError,
            OutputParserException,
            StructuredOutputError
        ) as error:

            logger.warning(
                "%s failed validation on attempt %s/%s (%s)",
                operation,
                attempt,
                max_attempts,
                type(error).__name__
            )

            if attempt == max_attempts:

                raise RetryExhaustedError(
                    f"{operation} failed after "
                    f"{max_attempts} attempts."
                ) from error

            feedback = build_validation_feedback(error)

    raise RuntimeError("Unexpected retry loop termination.")
