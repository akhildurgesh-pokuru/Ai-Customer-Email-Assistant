
import logging

from typing import TypeVar

from pydantic import BaseModel, ValidationError

from langchain_core.exceptions import OutputParserException

from langchain_core.runnables import Runnable

from app.exceptions.exceptions import (
    StructuredOutputError,
    RetryExhaustedError
)


logger = logging.getLogger(__name__)

# represents a type that inherits from Pydantic's BaseModel either like Email Analysis or Reply draft
T = TypeVar("T", bound=BaseModel)


# The responsibility of this function is to convert a Python exception into meaningful instructions that Gemini can understand
# instead of just generating response again we send the previous error to the model, so it does not repeat
def build_validation_feedback(error: Exception) -> str:

    if isinstance(error, ValidationError):

        # this stores info about every field that failed validation
        details = []

        # erros() provided by pydantic to retrieve detailed info about validation erros
        #  {
        # "loc": ("sentiment",),
        # "type": "literal_error",
        # "input": "angry"
        # }
        for item in error.errors():

            # extracts the field name [loc] after joining it gives sentiment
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

    # this executes when type is not validation error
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
) -> T:       # here T represents Email Analysis as we are calling from chains.py we are passing data of type email analysis

    feedback = ""

    max_attempts = 2

    for attempt in range(1, max_attempts + 1):

        try:

            current_input = {
                **input_data,    # it is dictionary unpacking used to pass all key value pairs from a dictionary of input data
                "validation_feedback": feedback
            }

            result = chain.invoke(current_input)

            if result is None:

                raise StructuredOutputError(
                    "No structured response was returned."
                )

            # it is handling 2 scenario's , either gemini returns pydantic object or dictionary, it it results
            # pydantic it converts into json using dumps, or else it gives the result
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
