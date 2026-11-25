"""Group 1 experiment: compare both retrieval modes on the same handbook."""

import argparse
import csv
import json
import platform
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, median
from time import perf_counter

from ollama import Client

from group_activity.hybrid_retrieval import tokenize
from ingest import (CHUNK_WORDS, EMBED_MODEL, HANDBOOK_NAME, HANDBOOK_SHA256, INDEX_DIR,
                    OLLAMA_URL, OVERLAP_WORDS, ROOT, load_index)
from rag_pipeline import CHAT_MODEL, TOP_K, UNKNOWN, RAGPipeline

MODES = ("dense", "hybrid")


def contains(text, phrase):
    return f" {' '.join(tokenize(phrase))} " in f" {' '.join(tokenize(text))} "


def match_evidence(chunk, evidence):
    return {number for number, (filename, page, quote) in enumerate(evidence)
            if chunk.metadata["source"] == filename and chunk.metadata["page"] == page
            and contains(chunk.page_content, quote)}


def validate_questions(questions, chunks):
    assert len({row["id"] for row in questions}) == len(questions), "Duplicate question IDs"
    for row in questions:
        evidence = row["evidence"]
        all_matches = set().union(*(match_evidence(chunk, evidence) for chunk in chunks))
        if all_matches != set(range(len(evidence))):
            raise ValueError(f"{row['id']} has evidence that is absent from the indexed chunks.")


def evaluate_question(pipeline, row, mode):
    start = perf_counter()
    passages = pipeline.retrieve(row["question"], mode)
    end_retrieval = perf_counter()
    answer = pipeline.answer(row["question"], passages)
    end_answer = perf_counter()
    evidence = row["evidence"]
    matched = [match_evidence(chunk, evidence) for chunk in passages]
    retrieved = set().union(*matched)
    cited = set().union(*(matched[n - 1] for n in answer.citation_numbers))
    first_hit = next((rank for rank, hits in enumerate(matched, 1) if hits), None)
    abstained = answer.text == UNKNOWN
    fact_match = (not abstained and all(any(contains(answer.text, term) for term in alternatives)
                                        for alternatives in row["facts"])) if evidence else abstained
    return {
        "question_id": row["id"], "kind": row["kind"], "mode": mode,
        "question": row["question"], "reference": row["reference"], "answer": answer.text,
        "raw_model_answer": answer.raw_text, "citations": answer.citation_numbers,
        "recall_at_5": len(retrieved) / len(evidence) if evidence else None,
        "reciprocal_rank_at_5": (1 / first_hit if first_hit else 0.0) if evidence else None,
        "fact_match": fact_match, "all_gold_evidence_cited": (cited == set(range(len(evidence))))
        if evidence else None,
        "abstained": abstained, "retrieval_ms": (end_retrieval - start) * 1000,
        "end_to_end_ms": (end_answer - start) * 1000,
        "passages": [{"rank": rank, "id": chunk.id, "text": chunk.page_content,
                      **chunk.metadata, "matched_evidence_indices": sorted(matched[rank - 1])}
                     for rank, chunk in enumerate(passages, 1)],
    }


def summarize(rows):
    answerable = [row for row in rows if row["recall_at_5"] is not None]
    unknown = [row for row in rows if row["recall_at_5"] is None]
    return {
        "questions": len(rows), "answerable": len(answerable), "unanswerable": len(unknown),
        "recall_at_5": mean(row["recall_at_5"] for row in answerable),
        "mrr_at_5": mean(row["reciprocal_rank_at_5"] for row in answerable),
        "fact_match_count": sum(row["fact_match"] for row in rows),
        "all_gold_evidence_cited_count": sum(row["all_gold_evidence_cited"] for row in answerable),
        "correct_abstentions": sum(row["abstained"] for row in unknown),
        "mean_retrieval_ms": mean(row["retrieval_ms"] for row in rows),
        "median_retrieval_ms": median(row["retrieval_ms"] for row in rows),
        "mean_end_to_end_ms": mean(row["end_to_end_ms"] for row in rows),
        "median_end_to_end_ms": median(row["end_to_end_ms"] for row in rows),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index-dir", type=Path, default=INDEX_DIR)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results" / "handbook-reproduction")
    args = parser.parse_args()
    questions = json.loads((ROOT / "data" / "handbook_questions.json").read_text(encoding="utf-8"))
    pipeline = RAGPipeline(load_index(args.index_dir))
    validate_questions(questions, list(pipeline.chunks.values()))
    client = Client(host=OLLAMA_URL)
    model_ids = {entry.model: entry.digest for entry in client.list().models
                 if entry.model in (CHAT_MODEL, EMBED_MODEL)}
    started = datetime.now(timezone.utc).isoformat()
    warmup = "What is the name of the award described in the Computer Networks overview?"
    for mode in MODES:
        pipeline.answer(warmup, pipeline.retrieve(warmup, mode))

    rows = []
    for number, row in enumerate(questions):
        # Alternate which mode runs first to reduce any consistent order advantage.
        modes = MODES if number % 2 == 0 else MODES[::-1]
        for mode in modes:
            result = evaluate_question(pipeline, row, mode)
            rows.append(result)
            print(f"{row['id']} {mode:6s} {result['end_to_end_ms']:6.0f} ms  {result['answer']}", flush=True)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "answers.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    csv_columns = [key for key in rows[0] if key not in {"passages", "raw_model_answer", "citations"}]
    with (args.output_dir / "comparison.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=csv_columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    record = {
        "started_utc": started, "platform": platform.platform(), "python": platform.python_version(),
        "model_ids": model_ids, "chunk_words": CHUNK_WORDS, "overlap_words": OVERLAP_WORDS,
        "source_pdf": HANDBOOK_NAME, "source_sha256": HANDBOOK_SHA256,
        "content_pages": len({chunk.metadata["page"] for chunk in pipeline.chunks.values()}),
        "top_k": TOP_K, "chunks": len(pipeline.chunks),
        "methods": {mode: summarize([row for row in rows if row["mode"] == mode]) for mode in MODES},
    }
    (args.output_dir / "metrics.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record["methods"], indent=2))


if __name__ == "__main__":
    main()
