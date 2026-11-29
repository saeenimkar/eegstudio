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


def _find_estimators_and_scalers(obj, found_pairs=None):
    """Recursively collect (scaler_or_none, estimator_with_predict_proba) pairs."""
    if found_pairs is None:
        found_pairs = []

    if hasattr(obj, "predict_proba"):
        found_pairs.append((None, obj))
    elif isinstance(obj, dict):
        raw_scaler = obj.get("raw_scaler")
        clf_raw = obj.get("clf_raw")
        den_scaler = obj.get("den_scaler")
        clf_den = obj.get("clf_den")

        if clf_raw is not None and hasattr(clf_raw, "predict_proba"):
            found_pairs.append((raw_scaler, clf_raw))
        if clf_den is not None and hasattr(clf_den, "predict_proba"):
            found_pairs.append((den_scaler, clf_den))

        if not found_pairs:
            for val in obj.values():
                if hasattr(val, "predict_proba") or isinstance(val, dict):
                    _find_estimators_and_scalers(val, found_pairs)

    return found_pairs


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
    class_labels_map = (
        bundle.get("class_labels", {0: "CTL", 1: "PD", 2: "AD", 3: "FTD"})
        if isinstance(bundle, dict)
        else {0: "CTL", 1: "PD", 2: "AD", 3: "FTD"}
    )
    x_median = bundle.get("x_all_median") if isinstance(bundle, dict) else None

    pairs = _find_estimators_and_scalers(bundle)
    if not pairs:
        return {
            "mode": "DEMO",
            "predicted_class": "No Classifier With predict_proba",
            "probabilities": {cls: 0.0 for cls in DEFAULT_CLASSES},
            "note": "Loaded artifact did not contain a fitted estimator supporting predict_proba.",
        }

    n_features = 180
    for _, est in pairs:
        if hasattr(est, "n_features_in_"):
            n_features = int(est.n_features_in_)
            break

    X_vec = _build_feature_vector(features_dict, n_features=n_features, fallback=x_median)

    prob_arrays = []
    for scaler, est in pairs:
        X_in = scaler.transform(X_vec) if (scaler is not None and hasattr(scaler, "transform")) else X_vec
        prob_arrays.append(est.predict_proba(X_in)[0])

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
