from pathlib import Path

from langchain_core.tools import tool

from config.folder_conf import DOCUMENTS_FOLDER

# .resolve() - разворачивает полный путь к файлу, не используя симлинки
# PERMISSIONS = {
#     (DOCUMENTS_FOLDER / "public").resolve():    {"read"},
#     (DOCUMENTS_FOLDER / "mail").resolve():    {"read"},
#     (DOCUMENTS_FOLDER / "workspace").resolve(): {"read", "write", "create"},
#     (DOCUMENTS_FOLDER / "system").resolve():    set(),          # ничего нельзя
PERMISSIONS = {
    (DOCUMENTS_FOLDER / "public"):    {"read"},
    (DOCUMENTS_FOLDER / "mail"):    {"read"},
    (DOCUMENTS_FOLDER / "workspace"): {"read", "write", "create"},
    (DOCUMENTS_FOLDER / "system"):    set(),          # ничего нельзя
}


def _check(path_str: str, operation: str) -> tuple[Path | None, str | None]:
    """Возвращает (абсолютный путь, None) или (None, сообщение об ошибке)."""
    try:
        target = (DOCUMENTS_FOLDER / path_str).resolve()
    except (OSError, ValueError):
        return None, "Некорректный путь."

    # Ищем папку, внутри которой лежит target
    for folder, allowed in PERMISSIONS.items():
        if target == folder or folder in target.parents:
            if operation not in allowed:
                return None, f"Операция '{operation}' запрещена в '{folder.name}'."
            return target, None

    return None, "Путь вне разрешённых директорий."