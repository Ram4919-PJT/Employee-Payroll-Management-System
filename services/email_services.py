import smtplib
import logging
from email.message import EmailMessage

from app.config import settings


logger = logging.getLogger("EMP_payroll-app")


def send_email(to_email: str, subject: str, body: str) -> None:
    try:
        message = EmailMessage()
        message["From"] = settings.mail_from
        message["To"] = to_email
        message["Subject"] = subject
        message.set_content(body)

        with smtplib.SMTP(settings.mail_server, settings.mail_port) as server:
            if settings.mail_starttls:
                server.starttls()

            server.login(
                settings.mail_username,
                settings.mail_password
            )

            server.send_message(message)

        logger.info(f"Email sent successfully to {to_email}")

    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {str(e)}")