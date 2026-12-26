
from app.service.service import process_email

from app.sample_emails.sample_emails import SAMPLE_EMAILS


# Select a sample customer email

email = SAMPLE_EMAILS[0]


print("\n===== CUSTOMER EMAIL =====\n")

print("Sender:", email.sender_name)

print("Subject:", email.subject)

print("Body:", email.body)


# Execute the complete customer email workflow

response = process_email(email)


# Display the email analysis

print("\n===== EMAIL ANALYSIS =====\n")

print("Category:", response.analysis.category)

print("Sentiment:", response.analysis.sentiment)

print("Urgency:", response.analysis.urgency)

print("Summary:", response.analysis.summary)

print("Key Details:", response.analysis.key_details)


# Display the generated reply

print("\n===== GENERATED REPLY =====\n")

print("Subject:", response.reply.subject)

print("\nBody:\n")

print(response.reply.body)

print("\nNeeds Human Review:",
      response.reply.needs_human_review)


# Display the complete structured response

print("\n===== COMPLETE JSON RESPONSE =====\n")

print(response.model_dump_json(indent=4))


# Verify the response object type

print("\n===== RESPONSE TYPE =====\n")

print(type(response))
