from pathlib import Path
import joblib
from typing import List, Dict

HERE = Path(__file__).resolve().parent
MODEL = HERE / 'model.pkl'

_model = None
def load():
    global _model
    if _model is None and MODEL.exists():
        _model = joblib.load(MODEL)
    return _model

def score_sentences(texts: List[str]) -> Dict[str, list]:
    """Return predictions and probabilities for each sentence.
    If model is missing, return empty dict.
    """
    m = load()
    if m is None:
        return {}
    
    # Get predictions and probabilities
    predictions = m.predict(texts)
    probabilities = m.predict_proba(texts)
    class_names = list(m.classes_)
    
    return {
        'classes': predictions.tolist(),  # Actual predictions for each text
        'probabilities': probabilities.tolist(),  # Probability matrix
        'class_names': class_names  # Class labels (ACTION, DECISION, OTHER)
    }
