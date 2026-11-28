import sys
from pathlib import Path

_ROOT = str(Path(__file__).resolve().parent.parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import streamlit as st
import pandas as pd

from app.styles import apply_styles, render_cleaning_banner
from eeg_engine.upload import load_uploaded_eeg, get_metadata_and_qc
from eeg_engine.filtering import filter_eeg
from eeg_engine.visualization import plot_eeg
from eeg_engine.spectral import compute_psd_and_plot, extract_band_features
from ml_engine.predictor import predict_from_features
from reports.report_generator import generate_html_report

st.set_page_config(page_title="EEGstudio", page_icon="🧠", layout="wide")
apply_styles()

st.title("EEGstudio")
st.caption("EEG Signal Processing, Spectral Analysis & AD/FTD Research Platform")

uploaded_files = st.file_uploader(
    "Upload EEG recording (.edf, .bdf, or .set + .fdt together)",
    type=["edf", "bdf", "set", "fdt"],
    accept_multiple_files=True,
)

if uploaded_files:
    file_key = tuple(sorted(f.name for f in uploaded_files))
    if st.session_state.get("file_key") != file_key:
        try:
            with st.status("Cleaning & loading raw EEG recording...", expanded=True) as status:
                render_cleaning_banner("Ingesting EEG recording & running signal QC...")
                st.write("Reading raw EEG file into memory...")
                raw, main_name = load_uploaded_eeg(uploaded_files)

                st.write("Checking channel count, sampling rate, and signal quality...")
                metadata = get_metadata_and_qc(raw)

                st.session_state["file_key"] = file_key
                st.session_state["main_name"] = main_name
                st.session_state["raw"] = raw
                st.session_state["metadata"] = metadata
                st.session_state.pop("filtered", None)
                st.session_state.pop("features", None)

                status.update(label="Raw EEG loaded and checked", state="complete", expanded=False)
        except Exception as e:
            st.error(f"Could not load EEG: {e}")
            st.stop()

    raw = st.session_state["raw"]
    meta = st.session_state["metadata"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Channels", meta["channels"])
    c2.metric("Sampling Rate", f"{meta['sampling_rate']} Hz")
    c3.metric("Duration", f"{meta['duration_seconds']:.1f} s")
    c4.metric("Basic QC", "Pass" if meta["qc_passed"] else "Review")

    tab1, tab2, tab3, tab4 = st.tabs(["Raw Viewer", "Filtering", "PSD & Features", "AI & Report"])

    with tab1:
        max_dur = max(1, int(meta["duration_seconds"]))
        start_s = st.slider("Start time (s)", 0, max(0, max_dur - 1), 0)
        dur_s = st.slider("Window (s)", 1, min(30, max_dur), min(10, max_dur))
        st.plotly_chart(plot_eeg(raw, start_s, dur_s, "Raw EEG"), use_container_width=True)

    with tab2:
        col_a, col_b, col_c = st.columns(3)
        low = col_a.number_input("High-pass (Hz)", 0.1, 10.0, 0.5)
        high = col_b.number_input("Low-pass (Hz)", 10.0, 100.0, 40.0)
        notch = col_c.number_input("Notch (Hz)", 0.0, 100.0, 50.0)

        if st.button("Apply Filters"):
            with st.status("Cleaning noisy EEG data...", expanded=True) as status:
                render_cleaning_banner(f"Applying {notch} Hz notch & {low}–{high} Hz bandpass filter...")
                st.write("Removing line noise and out-of-band artifacts...")
                st.session_state["filtered"] = filter_eeg(raw, low, high, notch)
                status.update(label="EEG cleaning & filtering complete", state="complete", expanded=False)

        if "filtered" in st.session_state:
            st.plotly_chart(
                plot_eeg(st.session_state["filtered"], 0, min(10, int(meta["duration_seconds"])), "Filtered EEG"),
                use_container_width=True,
            )

    with tab3:
        target_raw = st.session_state.get("filtered", raw)
        fig_psd, _, _ = compute_psd_and_plot(target_raw)
        st.plotly_chart(fig_psd, use_container_width=True)

        if st.button("Extract Band-Power Features"):
            with st.status("Extracting spectral band features...", expanded=True) as status:
                render_cleaning_banner("Computing Welch PSD & Delta/Theta/Alpha/Beta/Gamma features...")
                st.session_state["features"] = extract_band_features(target_raw)
                status.update(label="Band-power features ready", state="complete", expanded=False)

        if "features" in st.session_state:
            df_feat = pd.DataFrame([st.session_state["features"]]).T
            df_feat.columns = ["Value"]
            st.dataframe(df_feat, use_container_width=True)

    with tab4:
        if "features" not in st.session_state:
            st.info("Extract features in the 'PSD & Features' tab first.")
        else:
            pred = predict_from_features(st.session_state["features"])
            st.subheader(f"Result ({pred['mode']}): {pred['predicted_class']}")
            st.warning(pred["note"])
            st.json(pred["probabilities"])

            html_report = generate_html_report(st.session_state["main_name"], meta, pred)
            st.download_button(
                "Download Analysis Report (HTML)",
                data=html_report,
                file_name=f"EEGstudio_Report_{st.session_state['main_name']}.html",
                mime="text/html",
            )
