# Lab 1: Sentiment Analysis with Traditional Machine Learning

## Objective

Use labelled review sentences to practise text preprocessing, exploratory analysis, bag-of-words features, supervised classification, and evaluation.

## Notebook

Open [Lab_sheet01.ipynb](./notebooks/Lab_sheet01.ipynb). The notebook combines the IMDb, Yelp, and Amazon review sentences, cleans the text, explores frequent words by class, creates a stratified 80/20 train/test split, trains a LinearSVC classifier using CountVectorizer features, reports evaluation metrics, and predicts sentiment for a new sentence.

### Get the data and run the notebook

The dataset files are not stored in this portfolio. Download and unzip the UCI Sentiment Labelled Sentences dataset. Use these three files:

- imdb_labelled.txt
- yelp_labelled.txt
- amazon_cells_labelled.txt

In Google Colab, run this command in a new cell and select the three text files: from google.colab import files; files.upload(). The notebook will find them in Colab's /content directory. If you run it locally, place the files in a data folder under Lab-01-Machine-Learning.

## Results

With the fixed split (random_state=42), the combined dataset contains 3,000 sentences, evenly split between positive and negative. The training set has 2,400 examples and the test set has 600. CountVectorizer creates 4,473 features.

| Metric | Test result |
| --- | ---: |
| Accuracy | 81.67% |
| Precision (positive class) | 81.67% |
| Recall (positive class) | 81.67% |
| F1 score (positive class) | 81.67% |

The confusion matrix (actual labels as rows, predicted labels as columns; Negative then Positive) is [[245, 55], [55, 245]]. The example sentence “The food was delicious and the service was excellent” was predicted as **Positive**. The notebook includes the detailed classification report and confusion matrix plot.

## Observations and limitations

The starter notebook initially loaded only 748 IMDb rows because pandas treated quotation marks in the review text as CSV syntax. Setting quoting=csv.QUOTE_NONE preserves those marks as ordinary text and allows all 3,000 rows to load.

Common words such as “the”, “and”, and “a” occur frequently in both classes. Positive reviews also frequently use words such as “great” and “good”, while “not” is common in negative reviews. The cleaning rule removes punctuation and apostrophes, and bag-of-words does not preserve word order or phrase meaning. This is a baseline from one fixed split, not a guarantee of performance on every review source.

## Screenshots to add

Save your screenshots in the screenshots folder. Capture your own notebook run with outputs visible:

1. 01-data-loading.png — dataset size and positive/negative label counts.
2. 02-preprocessing-exploration.png — original versus cleaned text, examples, and frequent words.
3. 03-model-evaluation.png — train/test sizes, feature shapes, evaluation metrics, and classification report.
4. 04-confusion-matrix.png — the plotted confusion matrix.
5. 05-new-sentence.png — prediction for your chosen test sentence.

## Learning outcomes

The activity demonstrates how text is converted into numerical features for a classifier and how a held-out set and confusion matrix describe performance. Add a short personal reflection about what you found difficult and what you learned.

## AI assistance disclosure

OpenAI Codex was used to diagnose the dataset parsing issue, adapt and execute the notebook, and draft this results summary. Review the notebook and documentation, make sure you understand the work, and complete the signed Generative AI Declaration required by the module before submission.

## Sources

- Kotzias, D., Denil, M., De Freitas, N. and Smyth, P. (2015) ‘From Group to Individual Labels Using Deep Features’, *Proceedings of the 21st ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, pp. 597–606. doi: [10.1145/2783258.2783380](https://doi.org/10.1145/2783258.2783380).
- UCI Machine Learning Repository (n.d.) *Sentiment Labelled Sentences*. Available at: [UCI dataset page](https://archive.ics.uci.edu/dataset/331/sentiment%2Blabelled%2Bsentences) (Accessed: 22 November 2026).
- PUSL3205 (n.d.) *Lab Sheet 1: Sentiment Analysis Using Traditional Machine Learning* [Practical handout].
