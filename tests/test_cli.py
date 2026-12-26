
from unittest.mock import patch

from app.cli.cli import (
    display_menu,
    select_sample_email,
    enter_new_email,
    display_response,
    handle_email,
    main
)

from app.schemas.schemas import (
    CustomerEmail,
    EmailAnalysis,
    ReplyDraft,
    EmailResponse
)

from app.sample_emails.sample_emails import SAMPLE_EMAILS

from app.exceptions.exceptions import RetryExhaustedError


# Sample complete response

EXPECTED_RESPONSE = EmailResponse(

    analysis=EmailAnalysis(
        category="billing",
        sentiment="negative",
        urgency="high",
        summary="Customer reports a duplicate payment.",
        key_details=["Duplicate payment"]
    ),

    reply=ReplyDraft(
        subject="Regarding your payment",
        body="Dear Anita, thank you for contacting us.",
        needs_human_review=True
    )

)


# Test 1 - Verify the main menu is displayed

def test_display_menu(capsys):

    display_menu()

    output = capsys.readouterr().out

    assert "Select a sample customer email" in output

    assert "Enter a new customer email" in output

    assert "Exit" in output


# Test 2 - Select a valid sample email

def test_select_valid_sample_email():

    with patch("builtins.input", return_value="1"):

        email = select_sample_email()

        assert email == SAMPLE_EMAILS[0]


# Test 3 - Reject an invalid sample email number

def test_invalid_sample_number():

    with patch("builtins.input", return_value="99"):

        email = select_sample_email()

        assert email is None


# Test 4 - Reject non-numeric sample selection

def test_invalid_sample_input():

    with patch("builtins.input", return_value="hello"):

        email = select_sample_email()

        assert email is None


# Test 5 - Collect a new multiline customer email

def test_enter_new_email():

    with patch(
        "builtins.input",
        side_effect=[
            "Akhil",
            "Login issue",
            "Hello Support Team,",
            "I cannot access my account.",
            "Please help me.",
            "END"
        ]
    ):

        email = enter_new_email()

        assert isinstance(email, CustomerEmail)

        assert email.sender_name == "Akhil"

        assert email.subject == "Login issue"

        assert email.body == (
            "Hello Support Team,\n"
            "I cannot access my account.\n"
            "Please help me."
        )


# Test 6 - Reject an empty email body

def test_empty_email_body():

    with patch(
        "builtins.input",
        side_effect=[
            "Akhil",
            "Login issue",
            "END"
        ]
    ):

        email = enter_new_email()

        assert email is None


# Test 7 - Verify the AI response is displayed

def test_display_response(capsys):

    display_response(EXPECTED_RESPONSE)

    output = capsys.readouterr().out

    assert "Category: billing" in output

    assert "Sentiment: negative" in output

    assert "Urgency: high" in output

    assert "Regarding your payment" in output

    assert "Human Review Required: Yes" in output


# Test 8 - Verify CLI calls the service layer

def test_handle_email(capsys):

    email = SAMPLE_EMAILS[0]

    with patch("app.cli.cli.process_email") as mock_service:

        mock_service.return_value = EXPECTED_RESPONSE

        handle_email(email)

        mock_service.assert_called_once_with(email)

        output = capsys.readouterr().out

        assert "Processing customer email" in output

        assert "SUGGESTED REPLY" in output


# Test 9 - Handle service layer failures

def test_handle_email_failure(capsys):

    email = SAMPLE_EMAILS[0]

    with patch("app.cli.cli.process_email") as mock_service:

        mock_service.side_effect = RetryExhaustedError(
            "Email analysis failed after 2 attempts."
        )

        handle_email(email)

        output = capsys.readouterr().out

        assert "Email processing failed" in output

        assert "Email analysis failed after 2 attempts" in output


# Test 10 - Verify application exits correctly

def test_main_exit(capsys):

    with patch("builtins.input", return_value="3"):

        main()

        output = capsys.readouterr().out

        assert "Thank you for using" in output


# Test 11 - Handle invalid main menu selection

def test_invalid_menu_choice(capsys):

    with patch(
        "builtins.input",
        side_effect=["9", "3"]
    ):

        main()

        output = capsys.readouterr().out

        assert "Invalid choice" in output

        assert "Thank you for using" in output


# Test 12 - Process multiple emails independently

def test_multiple_email_processing():

    with patch(
        "builtins.input",
        side_effect=[
            "1",
            "1",
            "1",
            "2",
            "3"
        ]
    ):

        with patch("app.cli.cli.handle_email") as mock_handler:

            main()

            assert mock_handler.call_count == 2

            first_email = (
                mock_handler.call_args_list[0].args[0]
            )

            second_email = (
                mock_handler.call_args_list[1].args[0]
            )

            assert first_email == SAMPLE_EMAILS[0]

            assert second_email == SAMPLE_EMAILS[1]
