from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class CustomerEmail(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    sender_name : str = Field(min_length = 1)

    subject : str = Field(min_length = 5)

    body : str = Field(min_length = 1)


class EmailAnalysis(BaseModel):

    category : Literal[
        "billing",
        "technical",
        "refund",
        "feature_request",
        "general"
    ]

    sentiment : Literal[
        "positive",
        "neutral",
        "negative"
    ]

    urgency : Literal[
        "low",
        "medium",
        "high"
    ]

    summary : str = Field(min_length = 1)

    key_details : list[str]


class ReplyDraft(BaseModel):

    subject : str = Field(min_length = 1)

    body : str = Field(min_length = 1)

    needs_human_review : bool


class EmailResponse(BaseModel):

    analysis : EmailAnalysis

    reply : ReplyDraft