# Lab 5 — Retrieval-Augmented Generation

In this lab, I built an assistant that answers questions about the Computing Awards Handbook. It searches for relevant passages first and gives PDF page numbers with its answers so I can check them against the handbook.

## Individual tasks

I used Ollama to run Llama 3.2 and generate embeddings with Qwen3. I split the handbook into **47 chunks from 19 content pages** and stored them in ChromaDB. I then tried the dense search in the terminal and used the Streamlit chat to test the handbook upload and view the retrieved passages.

For example, I asked what **CS305.3** is called in the Computer Science degree. The answer was **Programming Languages and Compiler Design**, on **PDF page 13**. [Individual notebook](notebooks/Lab05_Individual_Tasks.ipynb) · [Chat screenshot](screenshots/handbook-chat.png) · [Terminal demo](other/results/handbook/terminal-walkthrough.txt)

## Group 1 activity — completed individually

I compared the dense search with a hybrid approach. The hybrid version combines embedding similarity with BM25 keyword search, then reranks the passages. I ran the same **15 questions** with each method. [Group 1 notebook](notebooks/Lab05_Group_Activity.ipynb) · [Evaluation questions](other/data/handbook_questions.json)

## Results

| Metric | Dense search | Hybrid search with reranking |
|---|---:|---:|
| Recall@5 | 100% | 100% |
| MRR@5 | 0.958 | 0.892 |
| Correct answers after review | 12/15 | 14/15 |
| Median response time | 2.49 s | 2.92 s |

Hybrid gave more correct answers in this test. Dense search was faster and placed the first supporting passage higher on average. For **MM 1029**, hybrid moved the passage about the **5-credit** module from second to first. Both methods still missed some required citations, so I learned to check the retrieved passages, the final answer, and its citations separately. [Saved metrics](other/results/handbook/metrics.json) · [Question-by-question comparison](other/results/handbook/comparison.csv) · [Answer review](other/results/handbook/answer-review.csv) · [Passage rankings](other/results/handbook/rankings.json) · [Technical report](other/technical-report.md) · [Verification notes](other/results/handbook/recheck.txt)

## How to run my work

### Google Colab

Download either notebook and the [Colab ZIP](other/Lab05-Colab.zip). Open the notebook in Colab and run the first cell. Upload the ZIP as downloaded, then upload the lecturer’s original `COMPUTING AWARD HANDBOOK_MOHE (2).pdf` when prompted. After the notebook says **Colab is ready**, run the remaining cells in order. The first run downloads both Ollama models. The full comparison runs 30 answers and can take longer on a CPU runtime.

### On a local computer

Open Ollama and run these commands from the portfolio folder using Python 3.12:

```bash
cd Lab-05-RAG-Pipeline/other
python3.12 -m venv rag_env
source rag_env/bin/activate
python -m pip install -r requirements.txt
ollama pull llama3.2:3b
ollama pull qwen3-embedding:0.6b
python -m individual_tasks.check_setup
```

Put the lecturer’s original PDF in `data/handbook/`, then run:

```bash
python ingest.py
python rag_pipeline.py "What is the name of CS305.3 in the Computer Science degree?"
python rag_pipeline.py --mode hybrid "How many credits is MM 1029 worth?"
python -m group_activity.evaluate
```

The evaluation writes fresh results to `results/handbook-reproduction/`. To open the Streamlit chat with both search modes, run the command below, open [the local chat](http://127.0.0.1:8516), and select **Build handbook index**. To use only the dense baseline, add `-- --baseline-only` to the end of the command.

```bash
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8516 --server.headless true --browser.gatherUsageStats false
```

I used AI assistance as permitted for this activity.
