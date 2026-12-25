
class EmailAssistantError(Exception):
    """Base exception for the email assistant."""


class StructuredOutputError(EmailAssistantError):
    """The AI returned an invalid structured response."""


class RetryExhaustedError(EmailAssistantError):
    """The AI failed to produce valid output after retrying."""
