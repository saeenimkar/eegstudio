import os
import joblib
import numpy as np

MODEL_PATH = "models/best_model.joblib"

LABEL_MAP = {
    "CTL": "Healthy Control (HC)",
    "PD": "Parkinson's Disease (PD)",
    "AD": "Alzheimer's Disease (AD)",
    "FTD": "Frontotemporal Dementia (FTD)",
}

DEFAULT_CLASSES = [
    "Alzheimer's Disease (AD)",
    "Frontotemporal Dementia (FTD)",
    "Healthy Control (HC)",
]


def _build_feature_vector(features_dict, n_features=180, fallback=None):
    """Build a 2D feature array of shape (1, n_features) from extracted features."""
    if fallback is not None and len(fallback) == n_features:
        vec = np.array(fallback, dtype=float).copy()
    else:
        vec = np.zeros(n_features, dtype=float)

    if isinstance(features_dict, dict) and len(features_dict) > 0:
        numeric_vals = []
        for v in features_dict.values():
            try:
                val = float(v)
                if np.isfinite(val):
                    numeric_vals.append(val)
            except (TypeError, ValueError):
                continue

        limit = min(len(numeric_vals), n_features)
        if limit > 0:
            vec[:limit] = numeric_vals[:limit]

    return vec.reshape(1, -1)


def predict_from_features(features_dict):
    """Run real inference using the saved HistGradientBoosting bundle."""
    if not os.path.exists(MODEL_PATH):
        return {
            "mode": "DEMO",
            "predicted_class": "Awaiting Trained Model",
            "probabilities": {cls: 0.0 for cls in DEFAULT_CLASSES},
            "note": "Demo mode active. Place trained model at models/best_model.joblib to enable live predictions.",
        }

    bundle = joblib.load(MODEL_PATH)
    class_labels_map = bundle.get("class_labels", {0: "CTL", 1: "PD", 2: "AD", 3: "FTD"})
    x_median = bundle.get("x_all_median")

    raw_scaler = bundle.get("raw_scaler")
    clf_raw = bundle.get("clf_raw")
    den_scaler = bundle.get("den_scaler")
    clf_den = bundle.get("clf_den")

    n_features = getattr(clf_raw, "n_features_in_", None) or getattr(clf_den, "n_features_in_", None) or 180
    X_vec = _build_feature_vector(features_dict, n_features=n_features, fallback=x_median)

    prob_arrays = []
    if clf_raw is not None and hasattr(clf_raw, "predict_proba"):
        X_raw = raw_scaler.transform(X_vec) if raw_scaler is not None else X_vec
        prob_arrays.append(clf_raw.predict_proba(X_raw)[0])

    if clf_den is not None and hasattr(clf_den, "predict_proba"):
        X_den = den_scaler.transform(X_vec) if den_scaler is not None else X_vec
        prob_arrays.append(clf_den.predict_proba(X_den)[0])

    if not prob_arrays:
        return {
            "mode": "DEMO",
            "predicted_class": "Missing Classifier in Bundle",
            "probabilities": {cls: 0.0 for cls in DEFAULT_CLASSES},
            "note": "Bundle loaded, but clf_raw / clf_den with predict_proba was not found.",
        }

    probs = np.mean(prob_arrays, axis=0)
    pred_idx = int(np.argmax(probs))

    ordered_labels = []
    for i in range(len(probs)):
        raw_code = class_labels_map.get(i, str(i))
        ordered_labels.append(LABEL_MAP.get(raw_code, raw_code))

    return {
        "mode": "MODEL",
        "predicted_class": ordered_labels[pred_idx],
        "probabilities": {
            label: round(float(p) * 100, 1) for label, p in zip(ordered_labels, probs)
        },
        "note": "Research model output (raw + denoised HistGradientBoosting ensemble) — not a clinical diagnosis.",
    }
