import streamlit as st


def apply_styles():
    """Apply clean research styling to EEGstudio."""
    st.markdown(
        """
        <style>
        .main .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }
        div[data-testid="stMetric"] {
            border: 1px solid rgba(128, 128, 128, 0.25);
            border-radius: 10px;
            padding: 12px 16px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_cleaning_banner(step_label="Cleaning & filtering raw EEG signal..."):
    """Render an understated signal-cleaning graphic while processing runs."""
    st.markdown(
        f"""
        <div style="
            border: 1px solid rgba(128, 128, 128, 0.25);
            border-radius: 12px;
            padding: 16px 20px;
            margin: 10px 0;
            background: rgba(128, 128, 128, 0.05);
        ">
            <div style="display: flex; align-items: center; gap: 14px;">
                <svg width="84" height="36" viewBox="0 0 84 36" xmlns="http://www.w3.org/2000/svg">
                    <path d="M2 18 L12 6 L20 30 L28 10 L36 25 L44 14 L52 22 L60 16 L68 19 L82 18"
                          fill="none" stroke="currentColor" stroke-width="2"
                          stroke-linecap="round" stroke-linejoin="round" opacity="0.85"/>
                </svg>
                <div>
                    <div style="font-weight: 600; font-size: 0.98rem;">{step_label}</div>
                    <div style="font-size: 0.85rem; opacity: 0.75;">
                        Validating channels, applying notch &amp; bandpass filters, and preparing spectral views
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
