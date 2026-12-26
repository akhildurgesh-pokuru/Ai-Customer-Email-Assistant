
from app.chains.chains import analyze_email, generate_reply

from app.sample_emails.sample_emails import SAMPLE_EMAILS


# Select a customer email

email = SAMPLE_EMAILS[0]


print("\n===== CUSTOMER EMAIL =====\n")

print("Sender:", email.sender_name)

print("Subject:", email.subject)

print("Body:", email.body)


# Step 1 - Analyze the customer email

analysis = analyze_email(email)


print("\n===== EMAIL ANALYSIS =====\n")

print(analysis.model_dump_json(indent=4))


# Step 2 - Generate the customer reply

reply = generate_reply(email, analysis)


print("\n===== GENERATED REPLY =====\n")

print("Subject:", reply.subject)

print("\nBody:\n")

print(reply.body)

print("\nNeeds Human Review:", reply.needs_human_review)


print("\n===== RESPONSE TYPE =====\n")

print(type(reply))


print("\n===== REPLY JSON =====\n")

print(reply.model_dump_json(indent=4))
