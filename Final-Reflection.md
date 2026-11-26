# Final Reflection

## What I learned from training and testing models

In Lab 1, my sentiment classifier reached **81.67% accuracy** on the test set. I found the confusion matrix more useful than the accuracy alone because it showed that the model made 55 mistakes in each direction. Seeing both types of error made it easier to explain the result and think about what the model might be missing. [Lab 1 results](Lab-01-Machine-Learning/README.md#results-and-evidence)

In Lab 3, I applied the same idea to generated text. The loss curve showed how training progressed, while the generated stories gave me a way to judge whether the output made sense. In Lab 4, comparing the original and fine-tuned models on the same customer support questions helped me see why a good training result is only one part of evaluation. The unseen examples were useful because they showed how the models responded to questions outside the selected training examples. [Lab 3 loss curve](Lab-03-Tiny-Transformer/results/training_loss.png) · [Generated stories](Lab-03-Tiny-Transformer/results/generated_stories.md) · [Lab 4 unseen responses](Lab-04-Fine-Tuning/results/unseen_comparison.csv)

## Connecting retrieval and tools

The handbook assistant in Lab 5 was the clearest example of why I need more than one measure. Both retrieval methods found the expected evidence in their top five passages, but the hybrid method gave **14 correct answers out of 15**, compared with **12 out of 15** for dense search. Dense search was faster, and both methods still missed some required citations. I learned to check where the system found the evidence, what it said in the answer, and whether the cited page actually supported it. [Lab 5 evaluation](Lab-05-RAG-Pipeline/README.md#results)

Lab 6 showed how I could reuse that work as one tool in a larger agent. The macOS Calculator initially received the wrong operator, so I used numeric keypad events and checked that the app displayed **100** for **25 × 4**. The SQLite exercise showed how a new agent instance could still recall a saved fact. The Calendar exercise introduced a different concern because creating an event changes something outside the chat. I added a preview and confirmation step. The local tests passed, and checking a real schedule and creating an event on a real account are still pending authorization. [Calculator test](Lab-06-AI-Agents/screenshots/part-a-calculator-test.png) · [Lab 6 verification](Lab-06-AI-Agents/other/results/notebook-verification.txt)

## What I would try next

I would improve the handbook assistant by looking at the answers with missing citations and testing whether smaller chunks or a different reranking setting help. I would keep the original test questions for comparison and add new questions about information the handbook does not contain. Across the labs, the practical habit I want to keep is checking the output against something I can inspect, such as a test label, a handbook page, or the result of a tool action.
