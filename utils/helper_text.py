from email.header import decode_header

def decode_mime_header(value):
    """
    Декодирует строку MIME-заголовка в формат UTF-8. Использует указанную кодировку или `utf-8` с ошибкой `ignore` для игнорирования некодируемых символов. Возвращает декодированную строку.

    **Пример использования:**

    ```python
    value = b'=?utf-8?q?Hello=2C=20World!?='
    result = decode_mime_header(value)
    print(result)  # Выводит: Hello, World!
    """
    if value is None:
        return ""
    result = ""
    for text, charset in decode_header(value):
        if isinstance(text, bytes):
            result += text.decode(charset or "utf-8", errors="ignore")
        else:
            result += text
    return result
