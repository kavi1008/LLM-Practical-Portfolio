"""Group 1 extension: BM25, dense retrieval, rank fusion and reranking."""

import math
import re
from collections import Counter, defaultdict

CANDIDATES = 12
RRF_CONSTANT = 60
TOKEN_PATTERN = re.compile(r"[^\W_]+(?:[.-][^\W_]+)*")
MULTIMEDIA_CODE = re.compile(r"\bMM\s+(\d{4})\b", re.IGNORECASE)
STOP_WORDS = frozenset("a an and are as at be can do does for from how i in is it me of on or should the to was what when where which who will with you your".split())


def tokenize(text):
    text = MULTIMEDIA_CODE.sub(r"MM\1", text)
    return TOKEN_PATTERN.findall(text.casefold())


class BM25:
    def __init__(self, chunks):
        self.terms = {chunk.id: Counter(tokenize(chunk.page_content)) for chunk in chunks}
        self.lengths = {chunk_id: sum(counts.values()) for chunk_id, counts in self.terms.items()}
        self.average_length = max(1.0, sum(self.lengths.values()) / len(chunks))
        document_frequency = Counter(token for counts in self.terms.values() for token in counts)
        self.idf = {
            token: math.log1p((len(chunks) - frequency + 0.5) / (frequency + 0.5))
            for token, frequency in document_frequency.items()
        }

    def search(self, query_tokens, limit):
        k1, b = 1.5, 0.75
        scores = {}
        for chunk_id, counts in self.terms.items():
            length_factor = k1 * (1 - b + b * self.lengths[chunk_id] / self.average_length)
            score = sum(
                self.idf[token] * counts[token] * (k1 + 1) / (counts[token] + length_factor)
                for token in query_tokens if token in counts
            )
            if score > 0:
                scores[chunk_id] = score
        return sorted(scores, key=lambda chunk_id: (-scores[chunk_id], chunk_id))[:limit]


def reciprocal_rank_fusion(*rankings):
    scores = defaultdict(float)
    for ranking in rankings:
        for rank, chunk_id in enumerate(ranking, start=1):
            scores[chunk_id] += 1 / (RRF_CONSTANT + rank)
    return scores


class HybridRetriever:
    def __init__(self, store, chunks):
        self.store = store
        self.chunks = chunks
        self.bm25 = BM25(chunks.values())

    def retrieve(self, question, top_k):
        dense = self.store.similarity_search(question, k=min(CANDIDATES, len(self.chunks)))
        query_tokens = sorted(set(tokenize(question)))
        lexical = self.bm25.search(query_tokens, CANDIDATES)
        fused = reciprocal_rank_fusion([chunk.id for chunk in dense], lexical)
        if not fused:
            return []

        fusion_max = max(fused.values())
        terms = {token: self.bm25.idf[token] for token in query_tokens
                 if token not in STOP_WORDS and token in self.bm25.idf}
        term_weight = sum(terms.values())
        codes = {token for token in query_tokens
                 if any(char.isdigit() for char in token) and any(char.isalpha() for char in token)}

        scores = {}
        for chunk_id, fusion_score in fused.items():
            chunk_tokens = self.bm25.terms[chunk_id].keys()
            coverage = sum(weight for token, weight in terms.items() if token in chunk_tokens)
            coverage = coverage / term_weight if term_weight else 0.0
            code_coverage = len(codes & chunk_tokens) / len(codes) if codes else 0.0
            scores[chunk_id] = 0.65 * fusion_score / fusion_max + 0.35 * coverage + 0.35 * code_coverage
        ranked = sorted(scores, key=lambda chunk_id: (-scores[chunk_id], chunk_id))
        return [self.chunks[chunk_id] for chunk_id in ranked[:top_k]]
