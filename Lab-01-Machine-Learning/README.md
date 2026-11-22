# Lab 1: Sentiment Analysis with Traditional Machine Learning

## Objective

Use labelled review sentences to practise text preprocessing, exploratory analysis, bag-of-words features, supervised classification, and evaluation.

## Tasks and implementation

The notebook combines the IMDb, Yelp, and Amazon review sentence files. It lowercases the text, removes punctuation and non-English letters, normalises whitespace, and compares examples from the positive and negative classes. It counts frequent words in each class, then creates a stratified 80/20 train/test split with random_state=42. A CountVectorizer is fitted on training text only, and a LinearSVC model is trained on the resulting bag-of-words features.

The starter notebook's default CSV quote handling interpreted some quotation marks in the IMDb text as syntax and loaded only 748 IMDb rows. The notebook now sets quoting=csv.QUOTE_NONE so quotation marks stay part of the review text. With this fix, all 3,000 rows load.

Files:

- [Executed notebook](./notebooks/Lab_sheet01.ipynb)
- [Dataset files](./data/)
- [Confusion matrix](./results/confusion_matrix.png)

## Results and evidence

The combined dataset contains 3,000 sentences: 1,500 positive and 1,500 negative. The stratified split produced 2,400 training examples and 600 test examples. The training vocabulary has 4,473 features.

| Metric | Test result |
| --- | ---: |
| Accuracy | 81.67% |
| Precision (positive class) | 81.67% |
| Recall (positive class) | 81.67% |
| F1 score (positive class) | 81.67% |

The confusion matrix uses rows for actual labels and columns for predicted labels, ordered Negative then Positive:

| Actual | Predicted Negative | Predicted Positive |
| --- | ---: | ---: |
| Negative | 245 | 55 |
| Positive | 55 | 245 |

The new sentence, “The food was delicious and the service was excellent,” was predicted as **Positive**.

## Observations and limitations

Common words such as “the”, “and”, and “a” occur frequently in both classes, so raw word counts include many words that are not strongly associated with sentiment. The positive list includes words such as “great” and “good”; the negative list includes “not”. The cleaning rule removes punctuation and apostrophes, so contractions are split into separate tokens. Bag-of-words represents word counts but does not preserve word order or phrase meaning. For example, this simple approach may not reliably distinguish negated expressions.

This is a baseline result from one fixed random split. It does not establish performance on every review source or on current real-world data. The dataset is small and balanced, and the labelled examples are drawn from three domains.

## Learning outcomes

This activity demonstrates how preprocessing and vectorisation convert text into features a traditional classifier can use, and how a held-out test set and confusion matrix help describe classification errors. **Personal reflection:** [After reviewing the notebook, add what you personally found difficult and what you learned.]

## AI assistance disclosure

OpenAI Codex was used to diagnose the dataset parsing issue, adapt and execute the notebook, and prepare this initial results summary. I must review the notebook and this documentation, make sure I understand the work, and complete the signed Generative AI Declaration required by the module before submission.

## Sources

- Kotzias, D., Denil, M., De Freitas, N. and Smyth, P. (2015) ‘From Group to Individual Labels Using Deep Features’, *Proceedings of the 21st ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, pp. 597–606. doi: [10.1145/2783258.2783380](https://doi.org/10.1145/2783258.2783380).
- UCI Machine Learning Repository (n.d.) *Sentiment Labelled Sentences*. Available at: [UCI dataset page](https://archive.ics.uci.edu/dataset/331/sentiment%2Blabelled%2Bsentences) (Accessed: 22 November 2026).
- PUSL3205 (n.d.) *Lab Sheet 1: Sentiment Analysis Using Traditional Machine Learning* [Practical handout].
