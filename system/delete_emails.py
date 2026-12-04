import imaplib

# Подключение к GreenMail
imap = imaplib.IMAP4("localhost", 3143)
imap.login("agent@example.com", "agent@example.com")
imap.select("INBOX")

# 1. Находим все письма
status, data = imap.search(None, "ALL")
mail_ids = data[0].split()

if not mail_ids:
    print("Ящик уже пуст.")
else:
    # 2. Помечаем каждое письмо флагом \Deleted
    #    (обратите внимание на скобки вокруг флага — это требование GreenMail)
    for num in mail_ids:
        imap.store(num, "+FLAGS", "(\\Deleted)")
    
    # 3. Окончательно удаляем все помеченные письма
    imap.expunge()
    print(f"Удалено писем: {len(mail_ids)}")

imap.logout()