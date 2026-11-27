import streamlit as st


CUSTOM_CSS = """
<style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
        max-width: 1280px;
    }

    .eeg-hero {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 60%, #0f766e 100%);
        color: #f8fafc;
        padding: 1.4rem 1.75rem;
        border-radius: 14px;
        border: 1px solid rgba(255, 255, 255, 0.12);
        margin-bottom: 1.25rem;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.16);
    }

    .eeg-hero h1 {
        color: #ffffff;
        margin: 0 0 0.25rem 0;
        font-size: 2rem;
        font-weight: 700;
        letter-spacing: -0.02em;
    }

    .eeg-hero p {
        color: #cbd5e1;
        margin: 0;
        font-size: 0.98rem;
    }

    .badge-row {
        margin-top: 0.75rem;
        display: flex;
        flex-wrap: wrap;
        gap: 0.45rem;
    }

    .eeg-badge {
        display: inline-block;
        padding: 0.22rem 0.65rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        background: rgba(255, 255, 255, 0.14);
        color: #f1f5f9;
        border: 1px solid rgba(255, 255, 255, 0.18);
    }

    .badge-pass {
        background: rgba(16, 185, 129, 0.18);
        color: #065f46;
        border: 1px solid rgba(16, 185, 129, 0.35);
        padding: 0.2rem 0.6rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
    }

    .badge-warn {
        background: rgba(245, 158, 11, 0.18);
        color: #92400e;
        border: 1px solid rgba(245, 158, 11, 0.35);
        padding: 0.2rem 0.6rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
    }

    .section-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }

    div[data-testid="stMetric"] {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        padding: 0.8rem 1rem;
        border-radius: 12px;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0;
        padding: 0.55rem 1rem;
        font-weight: 600;
    }
</style>
"""


def apply_styles():
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
