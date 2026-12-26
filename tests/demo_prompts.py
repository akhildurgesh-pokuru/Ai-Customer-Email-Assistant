from app.prompts.prompts import ANALYSIS_PROMPT, REPLY_PROMPT

from app.sample_emails.sample_emails import SAMPLE_EMAILS

from app.schemas.schemas import EmailAnalysis


# Select a sample email

email = SAMPLE_EMAILS[0]


# Format the analysis prompt

analysis_prompt = ANALYSIS_PROMPT.invoke(
    email.model_dump()
)


print("\n===== ANALYSIS PROMPT =====\n")

for message in analysis_prompt.to_messages():

    print(message.type.upper())

    print(message.content)


# Create a temporary analysis object

analysis = EmailAnalysis(
    category="billing",
    sentiment="negative",
    urgency="high",
    summary="Customer was charged twice.",
    key_details=["Order 4821", "Duplicate payment"]
)


# Format the reply prompt

reply_prompt = REPLY_PROMPT.invoke({

    **email.model_dump(),

    "analysis": analysis.model_dump_json()

})


print("\n===== REPLY PROMPT =====\n")

for message in reply_prompt.to_messages():

    print(message.type.upper())

    print(message.content)