# Final Reflection

## Checking what a model gets right

In Lab 1, my sentiment classifier reached **81.67% accuracy**. The confusion matrix showed 55 positive sentences predicted as negative and 55 errors in the other direction. That showed me where the classifier struggled. [Lab 1 results](Lab-01-Machine-Learning/README.md#results-and-evidence)

I used the same habit in Labs 3 and 4. For the tiny transformer, I checked the loss curve and read the generated stories to see whether they made sense. In the fine-tuning lab, I put replies from the original and QLoRA models side by side on the same customer support questions. Keeping some questions out of the selected training examples gave me another way to see how the models handled a new request. [Lab 3 generated stories](Lab-03-Tiny-Transformer/results/generated_stories.md) · [Lab 4 unseen questions](Lab-04-Fine-Tuning/results/unseen_comparison.csv)

## Working on FoodLoop as a group

For Lab 2, we designed an app around a problem students can run into after shopping. It is easy to forget what is already in the fridge and buy more than you can use. The prototype made the idea easier to explain because we could show an inventory, a reminder, and a decision about what to cook or share. I also learned that a feature like a shopping suggestion needs a record of what was bought, used, and wasted. Our prototype could demonstrate that with a simple rule, and the slides sketched how a trained model and an LLM could help later. [Lab 2 group work](Lab-02-LLM-Everyday-Life/FoodLoop_App/)

## Searching documents and using tools

In Lab 5, both search methods found the expected handbook evidence in the top five passages. Hybrid search gave **14 correct answers out of 15**, while dense search gave **12** and was faster. Some answers still missed required citations. I learned to open the cited page and check whether it actually supported the answer. [Lab 5 evaluation](Lab-05-RAG-Pipeline/README.md#results)

Lab 6 let me reuse that handbook search in an agent. When the Calculator received the wrong operator, I changed how I sent the keys and checked that it displayed **100** for **25 × 4**. With SQLite, a new agent instance could recall a saved fact. Calendar was a different kind of test because creating an event affects a real schedule. I added a preview and confirmation step and tested it with a simulated service. Live account testing still needs authorization. [Calculator test](Lab-06-AI-Agents/screenshots/part-a-calculator-test.png) · [Lab 6 test output](Lab-06-AI-Agents/other/results/notebook-verification.txt)

## What I would try next

I would review the handbook answers with missing citations and try a different chunk size on the same questions. I would also add some questions the handbook cannot answer and check how the assistant responds. I want to keep using evidence I can inspect, whether it is a test label, a handbook page, or the result of a tool action.
