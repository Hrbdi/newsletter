"""
Email delivery system for The Strategic Review.

This module sends the completed newsletter through Gmail's SMTP server.

Authentication is handled entirely through environment variables so that
no credentials are stored in the repository.
"""

from __future__ import annotations

import logging
import os
import smtplib
import ssl
from email.message import EmailMessage
from typing import Optional


logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Gmail configuration
# ---------------------------------------------------------------------------

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 465


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

def get_required_environment_variable(
    name: str,
) -> str:
    """
    Retrieve a required environment variable.

    Raises:
        RuntimeError:
            If the variable does not exist or is empty.
    """

    value = os.getenv(name)

    if not value:
        raise RuntimeError(
            f"Required environment variable '{name}' is not set."
        )

    return value


def get_sender_address() -> str:
    """
    Return the Gmail address used to send the newsletter.
    """

    return get_required_environment_variable(
        "GMAIL_ADDRESS"
    )


def get_gmail_app_password() -> str:
    """
    Return the Gmail App Password.

    This must be a Gmail App Password, NOT the user's normal Gmail
    password.
    """

    return get_required_environment_variable(
        "GMAIL_APP_PASSWORD"
    )


def get_recipient_address() -> str:
    """
    Return the newsletter recipient.
    """

    return os.getenv(
        "NEWSLETTER_RECIPIENT",
        get_sender_address(),
    )


# ---------------------------------------------------------------------------
# Subject
# ---------------------------------------------------------------------------

def build_subject(
    issue_date: Optional[str] = None,
) -> str:
    """
    Build the weekly newsletter subject line.

    If an issue date is supplied, it is included in the subject.
    """

    if issue_date:
        return (
            f"The Strategic Review — {issue_date}"
        )

    return "The Strategic Review"


# ---------------------------------------------------------------------------
# Message construction
# ---------------------------------------------------------------------------

def build_message(
    html_content: str,
    subject: Optional[str] = None,
    plain_text: Optional[str] = None,
) -> EmailMessage:
    """
    Construct the email message.

    The HTML version is the primary newsletter.

    A plain-text fallback is included for email clients that cannot
    display HTML.
    """

    if not html_content or not html_content.strip():
        raise ValueError(
            "Cannot send an empty newsletter."
        )

    sender = get_sender_address()

    recipient = get_recipient_address()

    if subject is None:
        subject = build_subject()

    message = EmailMessage()

    message["From"] = (
        f"The Strategic Review <{sender}>"
    )

    message["To"] = recipient

    message["Subject"] = subject

    # Plain-text fallback.
    if plain_text:
        message.set_content(
            plain_text
        )

    else:
        message.set_content(
            "The Strategic Review is available "
            "in the HTML version of this email."
        )

    # HTML newsletter.
    message.add_alternative(
        html_content,
        subtype="html",
    )

    return message


# ---------------------------------------------------------------------------
# SMTP delivery
# ---------------------------------------------------------------------------

def send_email(
    html_content: str,
    subject: Optional[str] = None,
    plain_text: Optional[str] = None,
) -> None:
    """
    Send the newsletter through Gmail SMTP.

    Uses SSL from the beginning of the connection.
    """

    message = build_message(
        html_content=html_content,
        subject=subject,
        plain_text=plain_text,
    )

    sender = get_sender_address()

    password = get_gmail_app_password()

    logger.info(
        "Connecting to Gmail SMTP..."
    )

    context = ssl.create_default_context()

    try:

        with smtplib.SMTP_SSL(
            SMTP_HOST,
            SMTP_PORT,
            context=context,
        ) as smtp:

            smtp.login(
                sender,
                password,
            )

            smtp.send_message(
                message
            )

    except smtplib.SMTPAuthenticationError as exc:

        logger.error(
            "Gmail authentication failed."
        )

        raise RuntimeError(
            "Gmail authentication failed. "
            "Check GMAIL_ADDRESS and GMAIL_APP_PASSWORD."
        ) from exc

    except smtplib.SMTPException as exc:

        logger.error(
            "Gmail SMTP error: %s",
            exc,
        )

        raise RuntimeError(
            "Gmail SMTP delivery failed."
        ) from exc

    except OSError as exc:

        logger.error(
            "Could not connect to Gmail SMTP: %s",
            exc,
        )

        raise RuntimeError(
            "Could not connect to Gmail SMTP."
        ) from exc

    logger.info(
        "The Strategic Review was successfully sent to %s.",
        get_recipient_address(),
    )