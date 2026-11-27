import numpy as np
import plotly.graph_objects as go


def plot_eeg(raw, start_sec=0.0, duration_sec=10.0, title="EEG Signals"):
    sfreq = float(raw.info["sfreq"])
    start_idx = int(start_sec * sfreq)
    stop_idx = min(raw.n_times, int((start_sec + duration_sec) * sfreq))

    data, times = raw.get_data(start=start_idx, stop=stop_idx, return_times=True)
    fig = go.Figure()

    offset = 0.0
    for i, ch in enumerate(raw.ch_names):
        sig_uv = data[i] * 1e6
        fig.add_trace(
            go.Scatter(x=times, y=sig_uv + offset, mode="lines", name=ch, line=dict(width=1))
        )
        offset += max(float(np.ptp(sig_uv)) * 1.2, 50.0)

    fig.update_layout(
        title=title,
        xaxis_title="Time (s)",
        yaxis_title="Amplitude + Channel Offset (µV)",
        height=650,
        margin=dict(l=40, r=20, t=40, b=40),
    )
    return fig
