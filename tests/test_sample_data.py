from app.schemas.schemas import CustomerEmail
from app.sample_emails.sample_emails import SAMPLE_EMAILS
from app.guidelines.guidelines import COMPANY_GUIDELINES


def test_sample_emails_exist():

    assert len(SAMPLE_EMAILS) == 5


def test_sample_email_types():

    for email in SAMPLE_EMAILS:

        assert isinstance(email, CustomerEmail)


def test_sample_email_fields():

    for email in SAMPLE_EMAILS:

        assert email.sender_name.strip()
        assert email.subject.strip()
        assert email.body.strip()


def test_company_guidelines():

    assert isinstance(COMPANY_GUIDELINES, str)

    assert COMPANY_GUIDELINES.strip()

    assert "human review" in COMPANY_GUIDELINES.lower()

    assert "refund" in COMPANY_GUIDELINES.lower()