"""Build the RAG index from seed documents.

Usage:
    python -m scripts.build_index
"""

from app.config import settings
from app.rag import build_and_save_index


def main() -> None:
    print(f"Building index from {settings.DATA_DIR} -> {settings.INDEX_PATH} ...")
    build_and_save_index(settings.DATA_DIR, settings.INDEX_PATH)
    print("Done.")


if __name__ == "__main__":
    main()
