# Classical model experiments

`scripts/train_research_models.py` evaluates word, character and combined
TF-IDF pipelines with Logistic Regression, Linear SVM, Multinomial/Complement
Naive Bayes and SGD. Vectorizers are fitted inside each pipeline on the
training partition. The run is bounded and uses the existing group-aware
synthetic-v2 split; it is not independent benchmark validation.
