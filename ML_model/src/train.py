
from pathlib import Path

#saves and loads trained models to and from disk (.joblib files). It is the standard tool for scikit-learn models.
import joblib

import pandas as pd
#simple linear model that outputs a probability. It is fast and easy to interpret
from sklearn.linear_model import LogisticRegression
#many decision trees that vote together. It handles non-linear relationships and needs no scaling
from sklearn.ensemble import RandomForestClassifier
#imports the vectorizer that turns raw URL text into character n-gram TF-IDF features
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    classification_report,
    confusion_matrix,
)

# Project paths
ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "ML_model" / "data" / "processed" / "sets"
MODEL_DIR = ROOT / "ML_model" / "models"
#create the model folder
MODEL_DIR.mkdir(parents=True, exist_ok=True)

# Dataset columns
FEATURES = [
    "URLLength",
    "DomainLength",
    "IsDomainIP",
    "TLDLength",
    "NoOfSubDomain",
    "HasObfuscation",
    "NoOfObfuscatedChar",
    "ObfuscationRatio",
    "NoOfLettersInURL",
    "LetterRatioInURL",
    "NoOfDegitsInURL",
    "DegitRatioInURL",
    "NoOfEqualsInURL",
    "NoOfQMarkInURL",
    "NoOfAmpersandInURL",
    "NoOfOtherSpecialCharsInURL",
    "SpacialCharRatioInURL",
    "IsHTTPS",
]

TARGET = "label"

#in this dataset label 0 = phishing and label 1 = legitimate; metrics will use 0 as the "positive" class
PHISHING_LABEL = 0

# Load training and validation data ONLY
train_df = pd.read_csv(DATA_DIR / "train.csv")
val_df = pd.read_csv(DATA_DIR / "validation.csv")

X_train = train_df[FEATURES]
y_train = train_df[TARGET]

X_val = val_df[FEATURES]
y_val = val_df[TARGET]

# Candidate models
models = {
    #this model is rapped in a pipeline because it is senstive to feature scales
    "logistic_regression": Pipeline([
        ("scaler", StandardScaler()),
        #max_iter gives the optimizer enough iterations to converge(fel courbe bech tchof a7sen ta3wija)
        ("classifier", LogisticRegression(max_iter=1000, random_state=42)),
    ]),

    "random_forest": RandomForestClassifier(
        #300 trees
        n_estimators=300,
        random_state=42,
        #uses all available CPU cores to speed up training
        n_jobs=-1,
    ),
    #a logistic regression that reads the raw URL text instead of the 18 numeric features
    "char_tfidf_logistic_regression": Pipeline([
        #first pipline step
        #convert each URL into TF-IDF weights of character sequences
        ("tfidf", TfidfVectorizer(
            #split URLs into characters (not words)
            analyzer="char",
            #use every sequence of 3 to 5 consecutive characters
            ngram_range=(3, 5),
            #ignore sequences that appear in fewer than 2 URLs (noise)
            min_df=2,
            #keep only the 300,000 most frequent sequences to limit memory and model size
            max_features=300000,
            #dampen repeated sequences with 1 + log(count)
            sublinear_tf=True,
        )),
        # second pipeline step
        #the classifier trained on the TF-IDF weights
        ("classifier", LogisticRegression(
            max_iter=1000,
            random_state=42,
        )),
        ]),
}

# Train, evaluate and save
def evaluate_model(name,model,X,y):       
        #predict returns the hard class (0 or 1) for each validation row.
        predictions = model.predict(X)
        #predict_proba returns a probability per class. [:, 0] keeps only the probability of class 0 (phishing)
        phishing_index= list(model.classes_).index(PHISHING_LABEL)
        probabilities = model.predict_proba(X)[:, phishing_index]
        #keep the output readable
        print(f"\n{'=' * 50}")
        print(f"Model: {name}")
        print("=" * 50)
        #Share of all predictions that are correct
        print(f"Accuracy:  {accuracy_score(y, predictions):.4f}")
        #Of the URLs flagged as phishing, how many really are?
        print(f"Precision: {precision_score(y, predictions,pos_label=PHISHING_LABEL):.4f}")
        #Of the real phishing URLs, how many were caught?
        print(f"Recall:    {recall_score(y, predictions, pos_label=PHISHING_LABEL):.4f}")
        #The harmonic mean of precision and recall, a single balanced number
        print(f"F1-score:  {f1_score(y, predictions, pos_label=PHISHING_LABEL):.4f}")
        #Measures how well the model ranks phishing above legitimate across all possible thresholds (1.0 is perfect, 0.5 is random).
        #It uses probabilities, not hard predictions.
        print(f"ROC-AUC:   {roc_auc_score((y==PHISHING_LABEL).astype(int), probabilities):.4f}")
        #shows exactly where errors occur
        print("\nConfusion Matrix(labels:[0, 1]):")
        print(confusion_matrix(y, predictions,labels=[0, 1]))
        #a text summary with precision,recall,F1 and support(number of samples) for each class
        print("\nClassification Report:")
        print(classification_report(y, predictions, labels=[0, 1]))
        
        # saving
        model_path = MODEL_DIR / f"{name}.joblib"
        joblib.dump(model, model_path)
        print(f"Model saved to: {model_path}")




for name in ["logistic_regression", "random_forest"]:
    #fetch the model from the dictionary by its name
    model = models[name]
    model.fit(X_train, y_train)

    #calls the new function (before: the evaluation code was written inline here)
    evaluate_model(name, model, X_val, y_val)


#the TF-IDF model is trained separately because its input is the URL text, not the numeric table
# Train and evaluate character-level TF-IDF model
#fetch the TF-IDF pipeline from the dictionary
tfidf_model = models["char_tfidf_logistic_regression"]

#training on the "URL" column; the vectorizer learns its vocabulary from training URLs only
tfidf_model.fit(train_df["URL"], y_train)

#evaluation on the validation URLs, with the same metrics as the other models
evaluate_model(
    "char_tfidf_logistic_regression",
    tfidf_model,
    val_df["URL"],
    y_val,
)
