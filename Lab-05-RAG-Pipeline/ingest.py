"""Index the lecturer's handbook with Qwen3 and ChromaDB."""

import argparse
import hashlib
import os
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

import pymupdf
from httpx import TimeoutException
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings
from ollama import ResponseError

ROOT = Path(__file__).resolve().parent
HANDBOOK_NAME = "COMPUTING AWARD HANDBOOK_MOHE (2).pdf"
HANDBOOK_SHA256 = "e420ab94c4409ebdb2981b46a0bf883483aa6aff57a6c837bc6f461cb4fd86e3"
HANDBOOK_PATH = ROOT / "data" / "handbook" / HANDBOOK_NAME
INDEX_DIR = ROOT / ".chroma" / "lecturer-handbook"
OLLAMA_URL = os.environ.get("LAB5_OLLAMA_URL", "http://127.0.0.1:11434")
OLLAMA_TIMEOUT = 300
EMBED_MODEL = "qwen3-embedding:0.6b"
EMBED_BATCH_SIZE = 4
CHUNK_WORDS = 120
OVERLAP_WORDS = 25
PAGE_FOOTER = "COMPUTING AWARDS HANDBOOK NSBM|Faculty of Computing"


class QueryEmbeddings(OllamaEmbeddings):
    def embed_query(self, text: str) -> list[float]:
        return super().embed_query(
            "Instruct: Given a university question, retrieve passages that answer it."
            f"\nQuery: {text}"
        )


def open_store(name, index_dir=None, *, create=True):
    return Chroma(
        collection_name=name,
        embedding_function=QueryEmbeddings(
            model=EMBED_MODEL, base_url=OLLAMA_URL, client_kwargs={"timeout": OLLAMA_TIMEOUT}
        ),
        persist_directory=str(index_dir) if index_dir is not None else None,
        collection_configuration={"hnsw": {"space": "cosine"}},
        create_collection_if_not_exists=create,
    )


def read_handbook(data):
    if hashlib.sha256(data).hexdigest() != HANDBOOK_SHA256:
        raise ValueError("This lab uses the exact PDF supplied by the lecturer. Choose that handbook.")
    pages = []
    section = ""
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        for page_number, page in enumerate(pdf, start=1):
            lines = [" ".join(line.split()) for line in page.get_text(sort=True).splitlines()]
            lines = [line for line in lines if line and line != PAGE_FOOTER]
            if not lines:
                continue
            # Table pages follow the degree overview but do not repeat its heading.
            if lines[0].startswith("Bachelor of Science"):
                section = lines[0]
            pages.append(Document(
                page_content="\n".join(lines),
                metadata={"source": HANDBOOK_NAME, "page": page_number,
                          "section": section, "handbook_sha256": HANDBOOK_SHA256},
            ))
    if not pages:
        raise ValueError("No text was extracted from the handbook.")
    return pages


def split_pages(pages):
    chunks = []
    for page in pages:
        # Keep the original line breaks so module names and values stay readable.
        words = list(re.finditer(r"\S+", page.page_content))
        for part, start in enumerate(range(0, len(words), CHUNK_WORDS - OVERLAP_WORDS), 1):
            metadata = {**page.metadata, "chunk": part}
            chunk_id = f"{metadata['source']}::{metadata['page']}::{part}"
            stop = min(start + CHUNK_WORDS, len(words))
            content = page.page_content[words[start].start():words[stop - 1].end()]
            if metadata.get("section"):
                content = f"Programme section: {metadata['section']}\n\n{content}"
            chunks.append(Document(
                id=chunk_id,
                page_content=content,
                metadata=metadata,
            ))
            if stop == len(words):
                break
    return chunks


def build_index(chunks, index_dir=None, *, batch_size=EMBED_BATCH_SIZE, show_progress=False):
    if not chunks:
        raise ValueError("No text chunks were created.")
    if batch_size < 1:
        raise ValueError("The embedding batch size must be at least 1.")
    name = f"pdfs-{uuid4().hex}"
    store = open_store(name, index_dir)
    try:
        for start in range(0, len(chunks), batch_size):
            batch = chunks[start:start + batch_size]
            store.add_documents(batch, ids=[chunk.id for chunk in batch])
            if show_progress:
                print(f"Indexed {start + len(batch)}/{len(chunks)} chunks.", flush=True)
        if index_dir is not None:
            # Publish a new collection only after the full batch has been saved.
            with NamedTemporaryFile(mode="w", dir=index_dir, delete=False) as manifest:
                manifest.write(name + "\n")
            Path(manifest.name).replace(index_dir / "active.txt")
    except Exception:
        store.delete_collection()
        raise
    return store


def load_index(index_dir=INDEX_DIR):
    try:
        name = (index_dir / "active.txt").read_text(encoding="utf-8").strip()
    except FileNotFoundError as error:
        raise ValueError("Run python ingest.py to build the index first.") from error
    return open_store(name, index_dir, create=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", nargs="?", type=Path, default=HANDBOOK_PATH,
                        help="Path to the original lecturer-supplied handbook")
    parser.add_argument("--index-dir", type=Path, default=INDEX_DIR)
    parser.add_argument("--batch-size", type=int, default=EMBED_BATCH_SIZE,
                        help="Chunks per Ollama request")
    args = parser.parse_args()
    try:
        pages = read_handbook(args.pdf.read_bytes())
        chunks = split_pages(pages)
        build_index(chunks, args.index_dir, batch_size=args.batch_size, show_progress=True)
    except TimeoutException:
        parser.exit(1, "Ollama timed out while embedding the handbook. Retry with python ingest.py --batch-size 1.\n")
    except (OSError, ValueError, ConnectionError, ResponseError) as error:
        parser.exit(1, f"Ingestion failed: {error}\n")
    print(f"Indexed the lecturer's handbook: {len(pages)} content pages, {len(chunks)} chunks.")
    print(f"Chroma index: {args.index_dir.resolve()}")


if __name__ == "__main__":
    main()
