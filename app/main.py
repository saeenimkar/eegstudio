import sys
from pathlib import Path

_ROOT = str(Path(__file__).resolve().parent.parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import streamlit as st
import pandas as pd

from app.styles import apply_styles
from eeg_engine.upload import load_uploaded_eeg, get_metadata_and_qc
from eeg_engine.filtering import filter_eeg
from eeg_engine.visualization import plot_eeg
from eeg_engine.spectral import compute_psd_and_plot, extract_band_features
from ml_engine.predictor import predict_from_features
from reports.report_generator import generate_html_report

st.set_page_config(
    page_title="EEGstudio — AD / FTD / HC EEG Platform",
    page_icon="🧠",
    layout="wide",
)
apply_styles()

st.markdown(
    """
    <div class="eeg-hero">
        <h1>🧠 EEGstudio</h1>
        <p>Interactive Resting-State EEG Signal Processing, Spectral Analysis &amp; Dementia Research Workspace</p>
        <div class="badge-row">
            <span class="eeg-badge">19-Channel / 500 Hz Ready</span>
            <span class="eeg-badge">AD · FTD · HC Research</span>
            <span class="eeg-badge">Welch PSD &amp; Band Power</span>
            <span class="eeg-badge">HTML Report Export</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Workflow Status")
    has_raw = "raw" in st.session_state
    has_filtered = "filtered" in st.session_state
    has_features = "features" in st.session_state

    st.markdown(f"- **1. Raw EEG Loaded:** {'✅' if has_raw else '⬜'}")
    st.markdown(f"- **2. Filtered Signal:** {'✅' if has_filtered else '⬜ (Optional)'}")
    st.markdown(f"- **3. Band Features:** {'✅' if has_features else '⬜'}")
    st.markdown(f"- **4. AI & Report:** {'✅' if has_features else '⬜'}")

    st.divider()
    st.caption("Supported formats: `.edf`, `.bdf`, and EEGLAB `.set` + `.fdt` pairs.")

uploaded_files = st.file_uploader(
    "Upload EEG recording (.edf, .bdf, or .set + .fdt together)",
    type=["edf", "bdf", "set", "fdt"],
    accept_multiple_files=True,
)

if uploaded_files:
    file_key = tuple(sorted(f.name for f in uploaded_files))
    if st.session_state.get("file_key") != file_key:
        try:
            raw, main_name = load_uploaded_eeg(uploaded_files)
            st.session_state["file_key"] = file_key
            st.session_state["main_name"] = main_name
            st.session_state["raw"] = raw
            st.session_state["metadata"] = get_metadata_and_qc(raw)
            st.session_state.pop("filtered", None)
            st.session_state.pop("features", None)
        except Exception as e:
            st.error(f"Could not load EEG: {e}")
            st.stop()

    raw = st.session_state["raw"]
    meta = st.session_state["metadata"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Channels", meta["channels"])
    c2.metric("Sampling Rate", f"{meta['sampling_rate']} Hz")
    c3.metric("Duration", f"{meta['duration_seconds']:.1f} s")

    with c4:
        st.caption("SIGNAL QUALITY")
        if meta["qc_passed"]:
            st.markdown('<span class="badge-pass">● QC Passed (No NaNs / Flat Ch)</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="badge-warn">▲ QC Review Needed</span>', unsafe_allow_html=True)

    if meta.get("flat_channels"):
        st.warning(f"Flat channels detected: {', '.join(meta['flat_channels'])}")

    st.write("")
    tab1, tab2, tab3, tab4 = st.tabs(
        ["📈 Raw Viewer", "🎛️ Filtering", "📊 PSD & Features", "🤖 AI & Report"]
    )

    with tab1:
        max_dur = max(1, int(meta["duration_seconds"]))
        col_s1, col_s2 = st.columns(2)
        start_s = col_s1.slider("Start time (s)", 0, max(0, max_dur - 1), 0)
        dur_s = col_s2.slider("Window duration (s)", 1, min(30, max_dur), min(10, max_dur))
        st.plotly_chart(plot_eeg(raw, start_s, dur_s, f"Raw EEG — {st.session_state['main_name']}"), use_container_width=True)

    with tab2:
        col_a, col_b, col_c = st.columns(3)
        low = col_a.number_input("High-pass cutoff (Hz)", 0.1, 10.0, 0.5, step=0.1)
        high = col_b.number_input("Low-pass cutoff (Hz)", 10.0, 100.0, 40.0, step=1.0)
        notch = col_c.number_input("Notch filter (Hz, 0 = off)", 0.0, 100.0, 50.0, step=1.0)

        if st.button("Apply Filters", type="primary"):
            with st.spinner("Filtering EEG signal..."):
                st.session_state["filtered"] = filter_eeg(raw, low, high, notch)
            st.success("Filtering complete.")

        if "filtered" in st.session_state:
            st.plotly_chart(
                plot_eeg(
                    st.session_state["filtered"],
                    0,
                    min(10, int(meta["duration_seconds"])),
                    f"Filtered EEG ({low}–{high} Hz, Notch {notch} Hz)",
                ),
                use_container_width=True,
            )

    with tab3:
        using_filtered = "filtered" in st.session_state
        target_raw = st.session_state["filtered"] if using_filtered else raw
        st.caption(f"Analyzing: **{'Filtered EEG' if using_filtered else 'Raw EEG'}**")

        fig_psd, _, _ = compute_psd_and_plot(target_raw)
        st.plotly_chart(fig_psd, use_container_width=True)

        if st.button("Extract Band-Power Features", type="primary"):
            with st.spinner("Computing Delta, Theta, Alpha, Beta, and Gamma features..."):
                st.session_state["features"] = extract_band_features(target_raw)
            st.success("Band-power features extracted.")

        if "features" in st.session_state:
            feats = st.session_state["features"]
            band_summary = []
            for band in ["delta", "theta", "alpha", "beta", "gamma"]:
                rel_vals = [v for k, v in feats.items() if k.endswith(f"_{band}_rel")]
                abs_vals = [v for k, v in feats.items() if k.endswith(f"_{band}_abs")]
                band_summary.append({
                    "Band": band.capitalize(),
                    "Mean Relative Power": round(sum(rel_vals) / max(1, len(rel_vals)), 4),
                    "Mean Absolute Power": float(f"{sum(abs_vals) / max(1, len(abs_vals)):.3e}"),
                })
            st.subheader("Mean Band Power Across Channels")
            st.dataframe(pd.DataFrame(band_summary), use_container_width=True, hide_index=True)

            with st.expander("View All Channel-Band Features"):
                df_feat = pd.DataFrame([feats]).T
                df_feat.columns = ["Value"]
                st.dataframe(df_feat, use_container_width=True)

    with tab4:
        if "features" not in st.session_state:
            st.info("Extract band-power features in the **PSD & Features** tab first.")
        else:
            pred = predict_from_features(st.session_state["features"])
            st.subheader(f"Mode: `{pred['mode']}` — {pred['predicted_class']}")
            st.warning(pred["note"])

            for cls, val in pred["probabilities"].items():
                st.write(f"**{cls}** — {val}%")
                st.progress(min(max(float(val) / 100.0, 0.0), 1.0))

            html_report = generate_html_report(
                st.session_state["main_name"],
                meta,
                pred,
                features=st.session_state["features"],
            )
            st.download_button(
                "📄 Download Analysis Report (HTML)",
                data=html_report,
                file_name=f"EEGstudio_Report_{st.session_state['main_name']}.html",
                mime="text/html",
            )
else:
    st.info("Upload an `.edf`, `.bdf`, or `.set` + `.fdt` file above to begin exploring EEG signals.")
