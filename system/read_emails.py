import imaplib
import email
from email.header import decode_header

def decode_mime_header(value):
    if value is None:
        return ""
    parts = decode_header(value)
    result = ""
    for text, charset in parts:
        if isinstance(text, bytes):
            result += text.decode(charset or "utf-8", errors="ignore")
        else:
            result += text
    return result

imap = imaplib.IMAP4("localhost", 3143)
imap.login("agent@example.com", "agent@example.com")
imap.select("INBOX")

_, data = imap.search(None, "ALL")
ids = data[0].split()
print(f"Всего писем: {len(ids)}\n")

for num in ids:
    _, msg_data = imap.fetch(num, "(RFC822)")
    msg = email.message_from_bytes(msg_data[0][1])
    subject = decode_mime_header(msg["Subject"])
    sender = decode_mime_header(msg["From"])
    print(f"[{num.decode()}] {subject} — от: {sender}")

imap.logout()