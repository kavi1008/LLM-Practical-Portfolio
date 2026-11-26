# From Naive RAG to Intelligent University Knowledge Retrieval

**PUSL3205 Lab 5 · Individual activity · Hybrid Retrieval and Reranking**

## Objective

Build a local assistant that answers questions from the lecturer’s Computing Awards Handbook, then compare dense search with hybrid search. The handbook has similar module tables across degrees, so the same code can have a different status in two programmes. For example, the Computer Science table lists `CN302.3` as an elective on PDF page 13, while the Computer Networks table lists it as core on page 16. A good answer needs the matching module code and the right programme.

## Architecture

```mermaid
flowchart LR
    PDF["Lecturer’s handbook"] --> Verify["Verify file fingerprint"]
    Verify --> Text["Extract page text and label degree sections"]
    Text --> Chunks["Fixed word windows with page numbers"]
    Chunks --> Vectors["Qwen3 vectors in ChromaDB"]
    Chunks --> BM25["BM25 word matching"]
    Question["Terminal or Streamlit question"] --> Dense["Dense search"]
    Question --> BM25
    Vectors --> Dense
    Dense -->|Baseline| Top["Five retrieved passages"]
    Dense -->|Hybrid| RRF["Reciprocal Rank Fusion"]
    BM25 --> RRF
    RRF --> Rerank["Rerank with term and exact-code overlap"]
    Rerank --> Top
    Top --> Llama["Llama 3.2 3B through Ollama"]
    Llama --> Reply["Answer with page citations or abstention"]
```

## Method

The 20-page lecturer PDF is the sole corpus. Its SHA-256 fingerprint is checked before ingestion. PyMuPDF extracts the text and retains the order of the table rows as text lines. The repeated footer is removed, leaving 19 content pages and 47 chunks. Each fixed window uses up to 120 source words with 25 words of overlap. The degree heading from the relevant overview is prepended to its chunks for both methods, helping identify table pages that lack a heading of their own. Citations use the physical PDF page number, counting the cover as page 1.

**Dense baseline.** Qwen3 Embedding 0.6B embeds the chunks and the question. ChromaDB returns the five closest chunks by cosine distance.

**Hybrid retrieval.** ChromaDB supplies up to 12 dense candidates and BM25 supplies up to 12 word-matching candidates. The tokenizer retains dotted module codes and treats forms such as `MM 1029` as one term. Reciprocal Rank Fusion adds `1 / (60 + rank)` for each list a candidate appears in. A separate reranking step combines normalized fusion score (weight 0.65), IDF-weighted query-term overlap (0.35), and exact module-code overlap (0.35). The top five go to the generator. [BM25, Robertson and Zaragoza (2009)](https://doi.org/10.1561/1500000019), [Reciprocal Rank Fusion, Cormack, Clarke and Büttcher (2009)](https://doi.org/10.1145/1571941.1572114).

**Answer generation.** Both modes use the same LangChain prompt and local `llama3.2:3b` model, with temperature 0 and seed 42. The prompt asks for a short answer using only the retrieved handbook passages. The app verifies that citation numbers point to actual supplied passages and displays the corresponding PDF pages. A valid number can still point to the wrong evidence, so citation coverage is measured separately.

## Evaluation

The test set contains 15 questions with reference answers. Six ask about exact module codes, four paraphrase the handbook, two require evidence from two pages, and three ask about details the handbook omits. Each answerable question records the physical page and the supporting excerpt. A passage counts only when it comes from the annotated page and contains that excerpt. [Evaluation questions](data/handbook_questions.json).

- **Recall@5** measures how many of the required excerpts were retrieved in the first five passages. For a two-page question, finding one of the two excerpts gives 0.5.
- **MRR@5** averages the reciprocal of the first matching rank. A rank-1 hit gives 1, rank 2 gives 0.5, and a miss gives 0. Retrieval metrics exclude the three questions without evidence.
- **Answer correctness** was checked answer by answer against the requested facts. An answer must supply every requested fact, or clearly abstain if the handbook has no answer. Correctness grades the content. Citation coverage checks whether the response cites all the annotated excerpts. Extra or misleading citations are noted in the review.
- **Latency** was measured from question to passages and from question to final answer. Each mode was warmed up and run once per question. The mode that went first alternated. The measured time excludes downloading models and indexing the handbook.

The run used Python 3.12.16 on an Apple Silicon Mac. The output includes the model digests and the source PDF fingerprint so the same inputs can be checked when repeating the experiment. [Run record](results/handbook/metrics.json).

## Results

| Metric | Dense baseline | Hybrid + reranking |
| --- | ---: | ---: |
| Recall@5 (12 answerable) | 1.000 | 1.000 |
| MRR@5 (12 answerable) | 0.958 | 0.892 |
| Correct answers and abstentions (all 15) | 12/15 (80.0%) | 14/15 (93.3%) |
| Correct answers on exact-code questions | 4/6 | 5/6 |
| All annotated supporting passages cited (12 answerable) | 9/12 | 9/12 |
| Correct abstentions (3 unanswerable) | 3/3 | 3/3 |
| Mean retrieval time | 35.2 ms | 38.6 ms |
| Median retrieval time | 32.3 ms | 33.0 ms |
| Mean end-to-end time | 2.59 s | 3.04 s |
| Median end-to-end time | 2.49 s | 2.92 s |

The hybrid mode answered two more questions correctly overall. For `CS403.3` and `CN302.3`, dense mode returned an abstention even though it retrieved the right row first. Hybrid mode returned the correct core status in the requested degrees. For `MM 1029`, the five-credit Dissertation row moved from second to first. Both modes still found every annotated excerpt within the top five. [Per-question comparison](results/handbook/comparison.csv), [answer review](results/handbook/answer-review.csv).

Dense retrieval had the higher MRR. The hybrid mode moved the 90-day Multimedia internship excerpt from rank 1 to rank 5 and the Computer Science elective approval note from rank 1 to rank 2. This shows the trade-off when search rewards exact overlap, since a question such as “mandatory workplace placement” can paraphrase “mandatory 90-day internship.” The hybrid mode also abstained on the `CS305.3` name even though it had the matching row at rank 1. [Saved rankings and model outputs](results/handbook/rankings.json).

Citation quality is a remaining problem. Hybrid correctly classified `CN302.3` for Computer Networks but also cited the Computer Science table. On the Software Engineering internship question, hybrid gave the six credits and the GPA rule but cited only page 11 for the rule. The six-credit row is on page 10. These errors explain why correct answers increased while full reference citation coverage stayed at 9/12. [Saved rankings and model outputs](results/handbook/rankings.json).

A second run with a freshly rebuilt Chroma index reproduced all 30 answers, retrieved passage rankings and citations. Median end-to-end time on the second run was 2.88 s for dense and 3.25 s for hybrid. The order of the median retrieval times reversed between runs, so the small retrieval timing difference needs more repeats to interpret. [Independent recheck](results/handbook/recheck.txt).

## Limitations and learning points

The experiment uses 15 questions from one handbook, with two timing runs per method on the same Mac. The rankings and response times are specific to this dataset and machine. The effects of BM25, fusion and final reranking were measured together. Separate comparisons and more paraphrased questions would help isolate the strengths of each step. Fixed word windows can also duplicate or cut table rows. The section headings help distinguish degrees, but the generator can still mix passages with similar tables.

This lab separates retrieval from answer generation. Recall measures whether the right evidence reaches Llama. MRR measures how early it arrives. Answer and citation checks show whether Llama actually uses the evidence correctly. Those measurements can move in different directions on the same run.

## Live demonstration

Run the [Group 1 activity](../README.md#on-a-local-computer). Ask about `CS305.3` in dense mode and `MM 1029` in hybrid mode. Show the handbook passages on pages 13 and 19. Try the upload with the original lecturer file, then ask an unanswerable tuition question. [Group 1 notebook](../notebooks/Lab05_Group_Activity.ipynb), [browser screenshot](../screenshots/handbook-chat.png), [terminal demonstration](results/handbook/terminal-walkthrough.txt).
