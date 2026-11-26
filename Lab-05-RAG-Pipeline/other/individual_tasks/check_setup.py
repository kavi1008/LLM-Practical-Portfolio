"""Check the Python environment, ChromaDB and both local Ollama models."""

import platform

import chromadb
from ollama import Client, ResponseError

from ingest import EMBED_MODEL, OLLAMA_URL
from rag_pipeline import CHAT_MODEL


def main():
    print(f"Python {platform.python_version()}")
    print(f"ChromaDB {chromadb.__version__} imported successfully.")
    try:
        models = {item.model for item in Client(host=OLLAMA_URL, timeout=10).list().models}
    except (OSError, ResponseError) as error:
        raise SystemExit(f"Start Ollama and try again. {error}") from error

    missing = [model for model in (CHAT_MODEL, EMBED_MODEL) if model not in models]
    if missing:
        commands = "\n".join(f"ollama pull {model}" for model in missing)
        raise SystemExit(f"Install the missing models first:\n{commands}")
    print(f"Ollama is responding at {OLLAMA_URL} with {CHAT_MODEL} and {EMBED_MODEL}.")


if __name__ == "__main__":
    main()
