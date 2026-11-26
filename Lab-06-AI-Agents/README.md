# Lab 6 — Tool-Using AI Agents

In this lab, I worked with a local AI agent using Ollama and Llama 3.2. I started with a calculator tool, then added more desktop tools, SQLite memory, a connection to my Lab 5 RAG pipeline, and Google Calendar support.

The [notebook](notebooks/Lab06_Parts_A_to_D.ipynb) goes through Parts A to D in order. I also included the [lab sheet](other/Lab-Sheet-06.pdf) and the [test output](other/results/notebook-verification.txt).

## Part A — Calculator and desktop tools

I used the lecturer’s sample as a guide and adapted the desktop tools for macOS. I used TextEdit for the text editor task. One issue was that the Calculator app received the wrong operator when the script typed the expression. Sending numeric keypad keys fixed it.

| Tool | Test result |
|---|---|
| Calculator | Entered 25 × 4 and displayed **100**. |
| Date and time | Returned the current date and time in Sri Lanka. |
| Text editor | Opened TextEdit with `Hello Students`. |
| File search | Found the sample handbook PDF in the test folder. |
| File creation | Created a text file containing `Hello World`. |
| System information | Returned the macOS version, processor, and memory. |

[Ollama screenshot](screenshots/part-a-ollama-model.png) · [Calculator screenshot](screenshots/part-a-calculator-test.png) · [TextEdit screenshot](screenshots/part-a-textedit-test.jpg) · [Created file](other/results/part-a-created-file.txt) · [Test output](other/results/part-a-cli.txt)

## Part B — SQLite memory

I added SQLite so the agent could save a fact and find it later. The test started with an empty database. After saving the name **Alex**, a new agent instance could still answer “What is my name?” using the same database. This showed me how a local database can keep information between sessions. [Memory test](other/results/part-b-memory.txt)

## Part C — University handbook search

I connected the agent to my [Lab 5 RAG pipeline](../Lab-05-RAG-Pipeline/other/rag_pipeline.py). When asked which Australian university was named as a partner of the Faculty of Computing, the agent answered **Victoria University** and cited **PDF page 2**. The page reference made it possible to check the answer against the handbook. [RAG test](other/results/part-c-rag.txt)

## Part D — Google Calendar

I added tools to check today’s schedule and prepare a new event. The agent shows the title and time before creating the event. Typing `CONFIRM EVENT` approves it and typing `CANCEL EVENT` discards it.

All four local tests passed using a simulated Calendar service. I also tested proposing and cancelling an event. Testing today’s schedule and creating an event on a real Google account still requires Google authorization. [Proposal test](other/results/part-d-proposal.txt) · [Local Calendar tests](other/results/part-d-local-tests.txt)

## How to run my work

I used macOS with Ollama running locally. From the Lab 6 folder, activate your Python environment and run:

```sh
python -m pip install -r other/requirements.txt
ollama pull llama3.2:3b
ollama pull qwen3-embedding:0.6b
python other/agent.py --part A
```

Replace `A` with `B`, `C`, or `D` to try another part. In VS Code, select the same Python environment as the notebook kernel. If you need to rebuild the handbook index, run the Lab 5 `ingest.py` script with that environment.

For the live Calendar test, enable the Google Calendar API in Google Cloud and create a **Desktop app** OAuth client. If the app is in testing, add your account as a test user. Save the downloaded JSON as `other/credentials.json`, then run `python other/calendar_tools.py --authorize` from the Lab 6 folder. The saved OAuth files are ignored by Git.
