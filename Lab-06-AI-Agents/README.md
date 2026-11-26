# Lab 6 — Tool-Using AI Agents

## Objective

Build an Ollama agent that uses desktop tools, recalls facts from SQLite, answers university questions using the Lab 5 handbook, and reads or creates Google Calendar events.

The [A–D walkthrough notebook](notebooks/Lab06_Parts_A_to_D.ipynb) follows the [original Lab Sheet 6](other/Lab-Sheet-06.pdf) and runs the four portfolio parts in order. The [verification transcript](other/results/notebook-verification.txt) records the local run.

## Setup

Open this folder in VS Code and select the interpreter at `.venv/bin/python`. Install the Python dependencies in that environment and keep Ollama running. This lab was implemented on macOS. To run the notebook in VS Code, enable the Jupyter extension and select the same environment as the kernel. Install `ipykernel` in that environment if the editor prompts for it.

```sh
python -m pip install -r other/requirements.txt
ollama pull llama3.2:3b
ollama pull qwen3-embedding:0.6b
```

Run [agent.py](other/agent.py) with **Run Python File** in VS Code to start Part D with the earlier tools available. To run a particular stage from the Lab 6 folder, use `python other/agent.py --part A`, replacing `A` with `B`, `C`, or `D` as needed. Type `exit` to leave the chat.

## Part A — Calculator and desktop tools

The lecturer's sample demonstrates registering a tool with ChatOllama, invoking it, and returning its result to the model. [calculator_agent.py](other/calculator_agent.py) adapts that exercise to macOS. The tool opens Calculator and sends numeric keypad events. It supports two nonnegative decimal operands and one operation (`+`, `-`, `*`, or `/`). LangChain's agent runs the tool-call loop.

| Tool | Test prompt |
|---|---|
| Calculator | Calculate 25 × 4. |
| Date and time | What is the date and time now? |
| TextEdit | Open TextEdit and write Hello Students. |
| File search | Find all PDF files in fixtures. |
| File creation | Create a text file named lab06-test.txt with Hello World. |
| System information | Show my computer specifications. |

Before the file-search test, put a sample PDF into `other/workspace/fixtures/`. File search and creation work inside `other/workspace/`, and file creation preserves existing files of the same name. TextEdit opens the supplied text as a temporary plain-text document.

Evidence: [Ollama model](screenshots/part-a-ollama-model.png), [Calculator result](screenshots/part-a-calculator-test.png), [TextEdit result](screenshots/part-a-textedit-test.jpg), [file created by the agent](other/results/part-a-created-file.txt), and [desktop tool transcript](other/results/part-a-cli.txt).

## Part B — SQLite memory

`remember_fact` saves a key and value, and `memory_search` retrieves it. The database is stored locally in `other/.lab06/memory.sqlite3`. The test asks for the name before it is stored, tells the agent “My name is Alex,” and asks again in a new agent instance using the same database.

Evidence: [memory transcript](other/results/part-b-memory.txt).

## Part C — RAG-powered university agent

`rag_search` calls the original [Lab 5 pipeline](../Lab-05-RAG-Pipeline/rag_pipeline.py) with the Lab 5 handbook index. If the index is missing, run `../Lab-06-AI-Agents/.venv/bin/python ingest.py` from the Lab 5 folder. The RAG tool returns an answer and numbered references with PDF page numbers.

Evidence: [handbook question and answer](other/results/part-c-rag.txt).

## Part D — Google Calendar

[calendar_tools.py](other/calendar_tools.py) implements OAuth, today's schedule in `Asia/Colombo`, and event creation on the signed-in account's primary calendar. The agent previews the event details and accepts `CONFIRM EVENT` or `CANCEL EVENT`. The preview itself performs no calendar write.

### Connect a Google account

1. In Google Cloud Console, select or create a project and enable **Google Calendar API**.
2. In **Google Auth Platform**, configure **Branding** and **Audience**. For an external app in Testing, add your Google account as a test user.
3. Open **Clients**, choose **Create client**, and set the application type to **Desktop app**. Download its JSON and save it in `other/` beside `agent.py` as `credentials.json`.
4. From the Lab 6 folder, run `python other/calendar_tools.py --authorize` using `.venv` and approve the Calendar access in your browser. The local token is saved as `token.json`. Both credential files are ignored by Git.
5. Run Part D and ask “What's on my Google Calendar today?” Then request a test event with a title, date, start time, and end time. Check the preview and type `CONFIRM EVENT` if the details are correct.

Evidence: [event proposal and cancellation](other/results/part-d-proposal.txt) and [local Calendar tests](other/results/part-d-local-tests.txt). The tests use a simulated Google Calendar service. Live schedule lookup and event creation still require account authorization.

## Observations and learning outcomes

- Numeric keypad events made Calculator input work on this Mac after ordinary simulated typing produced the wrong operators.
- SQLite enabled recall across agent instances. The small model sometimes confused storing a fact with looking one up, so the lab's explicit name prompts are routed to the matching tool.
- The RAG tool reused Lab 5's embedding model, index and cited answers.
- Calendar testing demonstrated the difference between proposing a write and issuing a confirmed API request.

## Sources

- [Lecturer's Lab Sheet 6](other/Lab-Sheet-06.pdf) and reference `agent.py`.
- [Lab 5 Computing Awards Handbook and RAG pipeline](../Lab-05-RAG-Pipeline/README.md)
- [Google Calendar Python quickstart](https://developers.google.com/workspace/calendar/api/quickstart/python)
- [Google Calendar events list](https://developers.google.com/workspace/calendar/api/v3/reference/events/list)
- [Google Calendar events insert](https://developers.google.com/workspace/calendar/api/v3/reference/events/insert)
