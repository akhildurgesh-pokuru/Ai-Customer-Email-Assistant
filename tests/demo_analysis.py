
from app.chains.chains import analyze_email

from app.sample_emails.sample_emails import SAMPLE_EMAILS


email = SAMPLE_EMAILS[0]


print("\n===== CUSTOMER EMAIL =====\n")

print("Sender:", email.sender_name)

print("Subject:", email.subject)

print("Body:", email.body)


analysis = analyze_email(email)


print("\n===== EMAIL ANALYSIS =====\n")

print("Category:", analysis.category)

print("Sentiment:", analysis.sentiment)

print("Urgency:", analysis.urgency)

print("Summary:", analysis.summary)

print("Key Details:", analysis.key_details)


print("\n===== RESPONSE TYPE =====\n")

print(type(analysis))


print("\n===== JSON OUTPUT =====\n")

print(analysis.model_dump_json(indent=4))
