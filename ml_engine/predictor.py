import os
import joblib
import pandas as pd

MODEL_PATH = "models/best_model.joblib"
CLASSES = ["Alzheimer's Disease (AD)", "Frontotemporal Dementia (FTD)", "Healthy Control (HC)"]


def predict_from_features(features_dict):
    """Run real inference if trained model exists; otherwise return demo placeholder."""
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
        df = pd.DataFrame([features_dict])
        probs = model.predict_proba(df)[0]
        pred_idx = int(probs.argmax())
        return {
            "mode": "MODEL",
            "predicted_class": CLASSES[pred_idx],
            "probabilities": {cls: round(float(p) * 100, 1) for cls, p in zip(CLASSES, probs)},
            "note": "Research model output — not a clinical diagnosis.",
        }

    return {
        "mode": "DEMO",
        "predicted_class": "Awaiting Trained Model",
        "probabilities": {
            "Alzheimer's Disease (AD)": 0.0,
            "Frontotemporal Dementia (FTD)": 0.0,
            "Healthy Control (HC)": 0.0,
        },
        "note": "Demo mode active. Drop trained model into models/best_model.joblib to enable live predictions.",
    }
