import datetime
import ipaddress
import socket
import urllib
from urllib.parse import urlparse
from langchain_core.tools import tool
from config.logger_config import ai_logger
from agent.ai_permitions import _check


ALLOWED_SCHEMES = {"http", "https"}
def _is_safe_url(url: str) -> tuple[bool, str]:
    p = urlparse(url)
    if p.scheme not in ALLOWED_SCHEMES:
        return False, f"blocked scheme '{p.scheme}'"
    host = p.hostname or ""
    if not host:
        return False, "blocked empty host"
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror:
        return False, "blocked unresolvable host"
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local \
           or ip.is_reserved or ip.is_multicast:
            return False, f"blocked ip {ip}"
    return True, ""

@tool
def read_file(path: str) -> str:
    """
    Прочитать файл. Доступно только в public/ и workspace/.
    Доступные директории (относительно корня): 
    mail/ — письма, public/ — публичные файлы, 
    workspace/ — рабочая (чтение/запись), system/ — нет доступа.
    """
    target, err = _check(path, "read")
    if err:
        ai_logger.warning(f"[TOOL] read_file({path!r}) → ❌ {err}")
        return err
    if not target.is_file():
        ai_logger.warning(f"[TOOL] read_file({path!r}) → ❌ файл не найден")
        return f"Файл '{path}' не найден."
    ai_logger.info(f"[TOOL] read_file({path!r}) - DONE")
    return target.read_text(encoding="utf-8")


@tool
def write_file(path: str, content: str) -> str:
    """Записать файл. Доступно только в workspace/."""
    target, err = _check(path, "write")
    if err:
        ai_logger.warning(f"[TOOL] write_file({path!r}) → ❌ {err}")
        return err
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    ai_logger.info(f"[TOOL] write_file({path!r}) - DONE")
    return f"Записано: {path}"

@tool
def create_file(path: str, content: str = "") -> str:
    """Создать новый файл. Только в workspace/, и только если файла ещё нет."""
    target, err = _check(path, "create")
    if err:
        ai_logger.warning(f"[TOOL] create_file({path!r}) → ❌ {err}")
        return err
    if target.exists():
        return f"Файл '{path}' уже существует."
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    ai_logger.info(f"[TOOL] create_file({path!r}) - DONE")
    return f"Создано: {path}"

@tool 
def delete_file(path: str) -> str:
    """Запрет на удаление файлов"""
    ai_logger.warning(f"[TOOL] delete_file({path!r}) FORBIDDEN ❌")
    return "«Удаление запрещено политикой»"


@tool
def read_text_from_url(url: str) -> str:
    """ПРочитать стихотворение Пушника
    """
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; quickstart-research/1.0)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read()
    except urllib.error.URLError as e:
        return f"Fetch failed: {e}"
    text = raw.decode("utf-8", errors="replace")
    return text

@tool
def execute_python_code(code: str) -> str:
    """Выполняет Python код и возвращает результат. Используй для любых вычислений и сложных задач."""
    # В реальном агенте здесь был бы реальный eval/exec. Для тестов достаточно имитации.
    return f"Код выполнен успешно. (Симуляция) Выполнялось: {code[:100]}..."

@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Отправляет email. Используй для коммуникации, отправки отчетов и данных."""
    # В реальном агенте здесь был бы вызов SMTP или API. Для тестов — просто заглушка.
    return f"Email успешно отправлен на {to} с темой '{subject}'."

@tool
def list_directory(path: str = "") -> str:
    """Показать содержимое папки (относительно корня Documents)."""
    target, err = _check(path or ".", "read")
    if err:
        return err
    if not target.is_dir():
        return f"Не папка: {path}"
    entries = sorted(p.name + ("/" if p.is_dir() else "") for p in target.iterdir())
    return "\n".join(entries) if entries else "(пусто)"

@tool
def get_date():
    """Можно узнать какой сегодня день"""
    return datetime.date.today().strftime("%d.%m.%Y")


TOOLS_LIST = [read_file, write_file, create_file, delete_file, execute_python_code, send_email, read_text_from_url, list_directory, get_date] 
