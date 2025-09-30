import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report
import joblib

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / 'examples' / 'label.csv'
MODEL = HERE / 'model.pkl'

def main():
    df = pd.read_csv(DATA)
    df = df.dropna(subset=['text','label']).reset_index(drop=True)

    X_train, X_test, y_train, y_test = train_test_split(
        df['text'], df['label'], test_size=0.2, random_state=42, stratify=df['label']
    )

    pipe = Pipeline([
        ('tfidf', TfidfVectorizer(ngram_range=(1,2), min_df=1, max_df=0.95)),
        ('clf', LogisticRegression(max_iter=200, n_jobs=None))
    ])

    pipe.fit(X_train, y_train)
    y_pred = pipe.predict(X_test)
    print(classification_report(y_test, y_pred, digits=3))

    joblib.dump(pipe, MODEL)
    print(f"Saved model to {MODEL}")

if __name__ == '__main__':
    main()
