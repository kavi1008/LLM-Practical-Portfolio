# Lab 03: Developing a Tiny Transformer Language Model

## Objective

Build and train a small character-level Transformer on TinyStories, evaluate next-character prediction, compare model settings, generate story continuations, and save a reloadable checkpoint.

## Tasks and implementation

The notebook completes the lab workflow:

- Loads and explores a shuffled sample of up to 20,000 TinyStories records.
- Builds a character vocabulary and shifted input/target sequences, with separate training and validation stories.
- Implements a causal Transformer with token and position embeddings, masked self-attention, feed-forward layers, residual connections, layer normalization, and dropout.
- Trains and evaluates a four-layer baseline model.
- Generates story continuations from prompts and provides a Gradio interface for entering story openings.
- Trains a smaller two-layer model for comparison, then saves and reloads the baseline checkpoint.

Run the notebook from top to bottom in Google Colab with a GPU runtime. The dataset can be loaded from Hugging Face, or from a local JSON sample by setting TINYSTORIES_SAMPLE_PATH.

## Results

Running the notebook saves the training log and loss curve, settings comparison, generated story samples, model checkpoint, and configuration report in results/. Use the results from a completed training run when describing model quality and comparing settings.

## Observations

Record what the generated stories are like, compare the two model settings, and note any training or data-loading issues.

## Learning outcomes

This lab demonstrates character-level next-token prediction, causal self-attention, Transformer training, validation and perplexity, text generation, settings comparison, and saving and reloading model parameters.
# Lab 03: Developing a Tiny Transformer Language Model

## Objective

Build and train a small character-level Transformer on TinyStories, evaluate next-character prediction, compare model settings, generate story continuations, and save a reloadable checkpoint.

## Tasks and implementation

The notebook completes the lab workflow:

- Loads and explores a shuffled sample of up to 20,000 TinyStories records and reports story lengths and examples.
- Builds a character vocabulary and shifted input/target sequences, with separate training and validation stories.
- Implements a causal Transformer with token and position embeddings, masked self-attention, feed-forward layers, residual connections, layer normalization, and dropout.
- Trains the four-layer baseline with AdamW, gradient clipping, and recorded training/validation loss; calculates validation loss and character perplexity.
- Generates story continuations from prompts and provides an optional Gradio chat interface for entering story openings.
- Trains a smaller two-layer model for comparison, then saves and reloads the baseline checkpoint.

Run the notebook from top to bottom in Google Colab with a GPU runtime. The dataset can be loaded from Hugging Face, or from a local JSON sample by setting `TINYSTORIES_SAMPLE_PATH`.

## Results and evidence

The notebook writes the loss curve and training log, settings comparison, generated story samples, model checkpoint, and configuration report to `results/`. Add the actual values and observations after running the notebook; they depend on the training run.

Add two screenshots of notebook output to `screenshots/`:

- `training-loss.png` — the training and validation loss chart.
- `settings-comparison.png` — the model comparison table and generated sample output.

## Observations

After running the notebook, describe the generated text, compare the two model settings, and record any training or data-loading issues you encountered.

## Learning outcomes

This lab demonstrates character-level next-token prediction, causal self-attention, Transformer training, validation and perplexity, text generation, settings comparison, and saving and reloading model parameters.
