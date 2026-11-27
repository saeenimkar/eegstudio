import os
import tempfile
from pathlib import Path
import numpy as np
import mne


def load_eeg(file_path):
    """Load a single EEG file from disk (.edf, .bdf, or .set)."""
    path = Path(file_path)
    ext = path.suffix.lower()

    if ext in {".edf", ".bdf"}:
        raw = mne.io.read_raw(path, preload=True, verbose="ERROR")
    elif ext == ".set":
        raw = mne.io.read_raw_eeglab(path, preload=True, verbose="ERROR")
    else:
        raise ValueError(f"Unsupported EEG format: {ext}")

    return raw


def load_uploaded_eeg(uploaded_files):
    """Save Streamlit uploaded files to a temp directory and load into RAM."""
    with tempfile.TemporaryDirectory() as temp_dir:
        main_file_path = None
        for uf in uploaded_files:
            dest = os.path.join(temp_dir, uf.name)
            with open(dest, "wb") as f:
                f.write(uf.getbuffer())
            if uf.name.lower().endswith((".edf", ".bdf", ".set")):
                main_file_path = dest

        if not main_file_path:
            raise ValueError("Upload an .edf, .bdf, or .set file (include .fdt if required).")

        raw = load_eeg(main_file_path)
        return raw, os.path.basename(main_file_path)


def get_metadata_and_qc(raw):
    """Extract metadata and run basic signal-quality checks."""
    data = raw.get_data()
    sfreq = float(raw.info["sfreq"])
    n_samples = int(raw.n_times)
    has_nans = bool(np.isnan(data).any() or np.isinf(data).any())
    flat_channels = [
        ch for i, ch in enumerate(raw.ch_names) if np.std(data[i]) < 1e-12
    ]

    return {
        "channels": len(raw.ch_names),
        "sampling_rate": sfreq,
        "duration_seconds": n_samples / sfreq if sfreq > 0 else 0.0,
        "samples": n_samples,
        "channel_names": list(raw.ch_names),
        "channel_types": list(raw.get_channel_types()),
        "has_nans": has_nans,
        "flat_channels": flat_channels,
        "qc_passed": (not has_nans) and (len(flat_channels) == 0),
    }
