# Lab 5 · Retrieval-Augmented Generation

I built a handbook assistant that retrieves passages from the lecturer’s Computing Awards Handbook and uses them to answer questions with PDF page citations. The lab has two parts.

| Part | Notebook | Tasks |
| --- | --- | --- |
| Individual tasks | [Individual tasks](notebooks/Lab05_Individual_Tasks.ipynb) | Set up Ollama and ChromaDB, index the handbook, and test the dense baseline and upload. |
| Group 1 topic, completed individually | [Hybrid retrieval and reranking](notebooks/Lab05_Group_Activity.ipynb) | Combine dense retrieval with BM25, fuse and rerank the results, then compare both methods. |

## Run in Google Colab

1. Download the notebook you want to run and the [Colab ZIP](Lab05-Colab.zip). Keep the ZIP as downloaded.
2. Upload the `.ipynb` file to Colab and run the first code cell. Select `Lab05-Colab.zip`, then select the lecturer's original `COMPUTING AWARD HANDBOOK_MOHE (2).pdf` when prompted.
3. Wait for **Colab is ready** and run the remaining cells in order. The first run downloads both Ollama models. Indexing reports progress up to **47/47 chunks**. The 30-answer comparison can take longer on a CPU runtime.

Use the notebook cells to ask questions in hosted Colab. Use the steps below for the Streamlit demo on a local computer.

## Run locally

### 1. Set up Python

Run these commands from the portfolio folder. Use Python 3.12.

```bash
cd Lab-05-RAG-Pipeline
python3.12 -m venv rag_env
source rag_env/bin/activate
python -m pip install -r requirements.txt
```

If `rag_env` already exists, activate it and continue.

### 2. Start Ollama

[Install and open Ollama](https://ollama.com/download), then run the model setup and check.

```bash
ollama pull llama3.2:3b
ollama pull qwen3-embedding:0.6b
python -m individual_tasks.check_setup
```

### 3. Index the handbook

Copy the lecturer's original PDF to `data/handbook/COMPUTING AWARD HANDBOOK_MOHE (2).pdf`. The ingestion script checks that the file matches the original. The PDF is kept out of the Git repository and the Colab ZIP.

```bash
python ingest.py
```

The index should contain **47 chunks from 19 content pages**. The last PDF page contains only the footer.

### 4. Test the baseline

```bash
python rag_pipeline.py "What is the name of CS305.3 in the Computer Science degree?"
```

The expected answer is **Programming Languages and Compiler Design** on PDF page 13.

### 5. Open the chat and test the upload

```bash
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8517 --server.headless true --browser.gatherUsageStats false -- --baseline-only
```

Open [the baseline chat](http://127.0.0.1:8517). Build the index, ask the `CS305.3` question, and open **Handbook passages**. You can also upload the lecturer's exact PDF and rebuild the index to test the upload step.

### 6. Run the Group 1 activity

Activate `rag_env` in a terminal. Use the index from step 3 for the comparison.

```bash
python rag_pipeline.py --mode hybrid "How many credits is MM 1029 worth?"
python -m group_activity.evaluate
```

The expected answer is **5 credits** on PDF page 19. The evaluation runs 15 questions in each mode and writes fresh results to `results/handbook-reproduction/`.

For the two-mode browser demo, run the following command and open [the comparison chat](http://127.0.0.1:8516). Click **Build handbook index** before asking a question.

```bash
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8516 --server.headless true --browser.gatherUsageStats false
```

## Results

| Metric | Dense baseline | Hybrid + reranking |
| --- | ---: | ---: |
| Recall@5 | 100% | 100% |
| MRR@5 | 0.958 | 0.892 |
| Reviewed answer correctness | 12/15 | 14/15 |
| Median end-to-end response time | 2.49 s | 2.92 s |

Hybrid answered more questions correctly in this run. Dense placed the first supporting passage higher on average and had a shorter end-to-end response time. For `MM 1029`, hybrid moved the correct chunk from second to first. Checking the cited pages separately showed that both methods still missed some references.

![Lab 5 chat showing the uploaded handbook, both retrieval modes, and the page 19 citation](screenshots/handbook-chat.png)

- [Technical report and architecture diagram](technical-report.md)
- [Evaluation questions and reference pages](data/handbook_questions.json)
- [Saved metrics](results/handbook/metrics.json), [per-question comparison](results/handbook/comparison.csv), [answer review](results/handbook/answer-review.csv), and [passage rankings](results/handbook/rankings.json)
- [Terminal demo](results/handbook/terminal-walkthrough.txt) and [verification notes](results/handbook/recheck.txt)

The lecturer's handbook supplied the source material for all questions and retrieval. This lab was prepared with AI assistance as permitted for the activity.
