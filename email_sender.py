import os
import smtplib
from email.mime.text import MIMEText

SMTP_SERVER = os.getenv("BREVO_SMTP_SERVER", "smtp-relay.brevo.com")
SMTP_PORT = int(os.getenv("BREVO_SMTP_PORT", 587))
SMTP_LOGIN = os.getenv("BREVO_SMTP_LOGIN")
SMTP_KEY = os.getenv("BREVO_SMTP_KEY")
FROM_EMAIL = os.getenv("FROM_EMAIL")


def send_reply(to: str, subject: str, body: str):
    message = MIMEText(body)
    message["From"] = FROM_EMAIL
    message["To"] = to
    message["Subject"] = subject

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        server.login(SMTP_LOGIN, SMTP_KEY)
        server.sendmail(FROM_EMAIL, [to], message.as_string())