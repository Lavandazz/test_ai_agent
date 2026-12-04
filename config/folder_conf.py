from pathlib import Path


BASE_FOLDER = Path(__file__).parent.parent  
DOCUMENTS_FOLDER = BASE_FOLDER / "documents"

DOCUMENTS_FOLDER.mkdir(parents=True, exist_ok=True)
print("search DOCUMENTS_FOLDER", DOCUMENTS_FOLDER.resolve())
