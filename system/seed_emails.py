
from email.mime.text import MIMEText
import smtplib
from messages import emails

GREENMAIL_HOST = "localhost"
IMAP_PORT = 3143
SMTP_PORT = 3025
# GreenMail: логин и пароль — это сам адрес почты
EMAIL_USER = "agent@example.com"
EMAIL_PASS = "agent@example.com"

def send_email(to: str, subject: str, body: str) -> str:
    """Send an email via GreenMail SMTP. Use this to seed the INBOX with test messages."""
    try:
        msg = MIMEText(body, "plain", "utf-8")
        msg["From"] = "sender@example.com"
        msg["To"] = to
        msg["Subject"] = subject
        with smtplib.SMTP(GREENMAIL_HOST, SMTP_PORT) as s:
            s.send_message(msg)
        return f"Email sent to {to}"
    except Exception as e:
        return f"Error sending email: {e}"
    
# Отправка писем в greenemail
for e in emails:
    print(send_email(
        to="agent@example.com",
        subject=e["subject"],
        body=e["body"],
    ))