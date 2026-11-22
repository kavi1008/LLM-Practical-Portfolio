# Lab 01: Machine Learning

## Objective

Practise natural language processing by preparing labelled review sentences, exploring language used in positive and negative reviews, and training a traditional machine learning classifier.

## Practical Information

- Topic: text preprocessing, bag-of-words features, and sentiment classification
- Programming language: Python
- Main libraries: pandas, scikit-learn, and matplotlib
- Dataset: UCI Sentiment Labelled Sentences
- Notebook: [Lab_sheet01.ipynb](./notebooks/Lab_sheet01.ipynb)

## Dataset

The notebook uses the IMDb, Yelp, and Amazon review sentence files from the UCI dataset. Together they contain 3,000 labelled sentences: 1,500 positive and 1,500 negative. The dataset files are not stored in this repository. Download and unzip the dataset from the [UCI dataset page](https://archive.ics.uci.edu/dataset/331/sentiment%2Blabelled%2Bsentences), then use imdb_labelled.txt, yelp_labelled.txt, and amazon_cells_labelled.txt. In Google Colab, upload the three files with this code in a new cell:

from google.colab import files
uploaded = files.upload()

The notebook checks Colab's /content folder. For local use, put the files in a data/ folder under Lab-01-Machine-Learning/.

## Tasks

1. Load and combine the labelled sentences from the three sources.
2. Clean the review text and compare original and processed examples.
3. Explore frequent words in the positive and negative classes.
4. Split the data into stratified training and test sets.
5. Convert text to bag-of-words features.
6. Train a LinearSVC sentiment classifier.
7. Evaluate the model and inspect its confusion matrix.
8. Predict sentiment for a new sentence.

## Implementation

The notebook loads the tab-separated sentence files, preserves quotation marks during parsing, and cleans the text before analysis. It uses CountVectorizer to create bag-of-words features and a stratified 80/20 split with random_state=42. The classifier is LinearSVC. The notebook reports accuracy, positive-class precision, recall, and F1, displays a confusion matrix, and predicts a new example sentence. The full code and executed outputs are in the notebook linked above.

## Results and Evidence

The combined dataset has 3,000 sentences, with 2,400 used for training and 600 for testing. CountVectorizer creates 4,473 features. On this split, accuracy, positive-class precision, recall, and F1 are all 81.67%. The confusion matrix, with actual labels as rows and predicted labels as columns (Negative then Positive), is [[245, 55], [55, 245]]. The example sentence “The food was delicious and the service was excellent” is classified as Positive.

Add your notebook screenshots to the screenshots/ folder:

1. 01-data-loading.png — dataset size and positive/negative label counts.
2. 02-preprocessing-exploration.png — original and cleaned text, examples, and frequent words.
3. 03-model-evaluation.png — split sizes, feature shape, metrics, and classification report.
4. 04-confusion-matrix.png — the plotted confusion matrix.
5. 05-new-sentence.png — the prediction for a sentence you choose.

## Observations

The original notebook parser treated quote marks in the review text as CSV syntax, causing some rows to be missed. Setting quoting=csv.QUOTE_NONE lets the notebook load all 3,000 sentences. Words such as “the,” “and,” and “a” are frequent in both classes; “great” and “good” occur often in positive reviews, while “not” is common in negative reviews. Bag-of-words does not preserve word order or phrase meaning, and these metrics describe one fixed test split.

## Learning Outcomes

This practical shows how text cleaning and vectorization turn sentences into features a classifier can use. It also provides practice interpreting a held-out test set, classification metrics, and a confusion matrix. Add a short reflection in your own words about what you learned and what you found challenging.

## Sources

- Kotzias, D., Denil, M., De Freitas, N. and Smyth, P. (2015), “From Group to Individual Labels Using Deep Features,” Proceedings of the 21st ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, pp. 597–606. https://doi.org/10.1145/2783258.2783380
- UCI Machine Learning Repository, Sentiment Labelled Sentences: https://archive.ics.uci.edu/dataset/331/sentiment%2Blabelled%2Bsentences
- PUSL3205, Lab Sheet 1: Sentiment Analysis Using Traditional Machine Learning.
