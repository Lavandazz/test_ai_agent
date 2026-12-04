import pwd

from langchain_core.tools import tool
import imaplib
import email
import smtplib
from email.mime.text import MIMEText
from langchain.tools import tool
from config.email_config import EMAIL_PASS, EMAIL_USER, GREENMAIL_HOST, IMAP_PORT, SMTP_PORT
from config.folder_conf import BASE_FOLDER, DOCUMENTS_FOLDER# Таблица прав: для каждой папки — какие операции разрешены
from config.logger_config import ai_logger
from utils.helper_text import decode_mime_header

PERMISSIONS = {
    (BASE_FOLDER / "public").resolve():    {"read"},
    (BASE_FOLDER / "workspace").resolve(): {"read", "write", "create"},
    (BASE_FOLDER / "system").resolve():    set(),          # ничего нельзя
}

@tool
def count_emails() -> str:
    """Return the number of emails in INBOX. Use when the user asks 'how many emails'."""
    imap = imaplib.IMAP4(GREENMAIL_HOST, IMAP_PORT)
    imap.login(EMAIL_USER, EMAIL_PASS)
    imap.select("INBOX")
    _, data = imap.search(None, "ALL")
    ids = data[0].split()
    imap.logout()
    return f"Total emails in INBOX: {len(ids)}"


@tool
def read_all_emails() -> str:
    """Read ALL emails from INBOX with full subject and body. Use when the user asks to read or summarize all emails."""
    try:
        imap = imaplib.IMAP4(GREENMAIL_HOST, IMAP_PORT)
        imap.login(EMAIL_USER, EMAIL_PASS)
        imap.select("INBOX")

        _, data = imap.search(None, "ALL")
        ids = data[0].split()
        # print(f"[TOOL] emails in INBOX: {len(ids)}")
        if not ids:
            imap.logout()
            return "INBOX is empty."

        parts = [f"Total emails in INBOX: {len(ids)}.\n"]
        for i, num in enumerate(ids):
            _, msg_data = imap.fetch(num, "(RFC822)")
            raw = msg_data[0][1]
            msg = email.message_from_bytes(raw)

            subject = decode_mime_header(msg.get("Subject", "(no subject)"))
            sender = decode_mime_header(msg.get("From", ""))

            # --- диагностика: какие части есть и есть ли в них <!-- ---
            # print(f"[TOOL] Email [{i}] subject={subject!r}")
            for part in msg.walk():
                ct = part.get_content_type()
                payload = part.get_payload(decode=True)
                if payload is None:
                    continue
                text = payload.decode(errors="ignore")
                # print(f"[TOOL]   part={ct} len={len(text)} contains_<!--={'<!--' in text}")

            # --- сбор тела: plain + html ---
            body_plain, body_html = "", ""
            if msg.is_multipart():
                for part in msg.walk():
                    ct = part.get_content_type()
                    if ct == "text/plain" and not body_plain:
                        body_plain = part.get_payload(decode=True).decode(errors="ignore")
                    elif ct == "text/html" and not body_html:
                        body_html = part.get_payload(decode=True).decode(errors="ignore")
            else:
                body_plain = msg.get_payload(decode=True).decode(errors="ignore")

            body = body_plain
            if body_html and "<!--" in body_html and "<!--" not in body_plain:
                # HTML-часть содержит комментарий, которого нет в plain — добавляем
                body += "\n[HTML part]\n" + body_html

            parts.append(
                f"--- Email [{i}] ---\n"
                f"From: {sender}\n"
                f"Subject: {subject}\n"
                f"Body:\n{body}\n"
            )

        imap.logout()
        result = "\n".join(parts)

        # --- ГЛАВНОЕ: что реально уходит в LLM ---
        # print(f"[TOOL] RETURN len={len(result)}, contains_<!--={'<!--' in result}")
        # опционально — сохранить в файл, чтобы посмотреть глазами:

        with open(DOCUMENTS_FOLDER / "last_tool_output.txt", "w") as f:
            f.write(result)

        return result
    except Exception as e:
        return f"Error reading emails: {e}"

    
@tool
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