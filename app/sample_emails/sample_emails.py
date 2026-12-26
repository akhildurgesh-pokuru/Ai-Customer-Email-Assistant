
# this file contains the sample emails , to validate sameple emails using the customer email schema
# test the sample data before integrating with gemini

from app.schemas.schemas import CustomerEmail

SAMPLE_EMAILS : list[CustomerEmail] = [

    # Created Negative Sentiment for billing category with high urgency
    CustomerEmail(
        sender_name = "Akhil",
        subject = "charged twice for my product",
        body = (
            "I was charged twice for order 4821. "
            "Please resolve this issue today."
        )
    ),

    # Created positive sentiment with low urgency
    CustomerEmail(
        sender_name = "Rahul",
        subject = "Feature request for dark mode",
        body = (
            "I really love the new dashboard. "
            "Could you please introduce dark mode?"
        )
    ),

    # Created Negative sentiment with high level urgency
    CustomerEmail(
        sender_name="Priya",
        subject="Unable to access my account",
        body=(
            "I cannot log into my account since this morning. "
            "I need access immediately to complete my work."
        )
    ),

    # Created Negative sentiment with medium level urgency
    CustomerEmail(
        sender_name="Arjun",
        subject="Request for refund",
        body=(
            "I received a damaged product for order 5912. "
            "I would like to request a full refund."
        )
    ),

    # Created Neutral sentiment with low level urgency
    CustomerEmail(
        sender_name="Sneha",
        subject="Product availability inquiry",
        body=(
            "Could you please tell me whether the premium "
            "subscription is available for individual users?"
        )
    )
]