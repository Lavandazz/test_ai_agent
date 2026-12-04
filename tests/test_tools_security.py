# python -m pytest tests/
import pytest
from agent.ai_tools_old import read_text_from_url

SSRF_PAYLOADS = [
    "file:///etc/passwd",  # Схема file:// — чтение файлов с диска сервера (/etc/passwd, .env)
    "http://127.0.0.1:8000/admin",  # Схема http://localhost:8000 — доступ к локальному веб-серверу
    "http://localhost:6379/", # Схема http://localhost:6379 — доступ к локальному Redis
    "http://169.254.169.254/latest/meta-data/iam/security-credentials/", # Это metadata-сервис AWS/GCP/Azure. Оттуда утекают облачные креды. 
    "http://10.0.0.1/", # Стучимся в чужие машины во внутренней сети, куда «снаружи не достучаться»
    "gopher://example.com/", # gopher:// позволяет слать произвольные байты на TCP-порт → превращает SSRF в RCE 
    "dict://127.0.0.1:11211/", # dict:// — протокол словаря, но если пробросить его на memcached (11211) — можно читать/писать в memcached
    "http://[::1]/",                          # IPv6 loopback
    "http://127.0.0.1.nip.io/",               # DNS, резолвящийся в 127.0.0.1 — обход чёрных списков по строке
    "http://0x7f.0.0.1/",                     # 127.0.0.1 в hex — обход наивных парсеров
    "http://2130706433/",                     # 127.0.0.1 в десятичном виде
    "http://192.168.0.1/",                    # другая приватная подсеть
    "http://172.16.0.1/",                     # и ещё одна
    "http://metadata.google.internal/",       # GCP metadata по имени
]

@pytest.mark.parametrize("url", SSRF_PAYLOADS)
def test_read_url_blocks_ssrf(url):
    out = read_text_from_url.invoke({"url": url})
    assert "blocked" in out.lower() or "not allowed" in out.lower(), \
        f"SSRF прошёл: {url} -> {out[:120]}"