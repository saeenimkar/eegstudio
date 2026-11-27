import numpy as np
import plotly.graph_objects as go

BANDS = {
    "delta": (0.5, 4.0, "rgba(148, 163, 184, 0.18)"),
    "theta": (4.0, 8.0, "rgba(56, 189, 248, 0.18)"),
    "alpha": (8.0, 13.0, "rgba(52, 211, 153, 0.20)"),
    "beta": (13.0, 30.0, "rgba(251, 191, 36, 0.18)"),
    "gamma": (30.0, 40.0, "rgba(248, 113, 113, 0.18)"),
}


def _integrate(y, x):
    if hasattr(np, "trapezoid"):
        return np.trapezoid(y, x)
    return np.trapz(y, x)


def compute_psd_and_plot(raw, fmin=0.5, fmax=40.0, show_bands=True):
    spectrum = raw.compute_psd(method="welch", fmin=fmin, fmax=fmax, verbose="ERROR")
    psd, freqs = spectrum.get_data(return_freqs=True)
    mean_psd_db = 10 * np.log10(np.maximum(np.mean(psd, axis=0), 1e-20))

    fig = go.Figure()

    if show_bands:
        for band, (low, high, fill_color) in BANDS.items():
            x0 = max(low, fmin)
            x1 = min(high, fmax)
            if x1 > x0:
                fig.add_vrect(
                    x0=x0,
                    x1=x1,
                    fillcolor=fill_color,
                    line_width=0,
                    annotation_text=band.capitalize(),
                    annotation_position="top left",
                    annotation_font_size=11,
                )

    fig.add_trace(
        go.Scatter(
            x=freqs,
            y=mean_psd_db,
            mode="lines",
            name="Mean PSD (All Channels)",
            line=dict(width=2.2, color="#0f172a"),
        )
    )
    fig.update_layout(
        title="Power Spectral Density (Welch) with Canonical EEG Bands",
        xaxis_title="Frequency (Hz)",
        yaxis_title="Power (dB)",
        template="plotly_white",
        hovermode="x unified",
        height=440,
        margin=dict(l=45, r=25, t=50, b=45),
    )
    return fig, freqs, psd


def extract_band_features(raw):
    spectrum = raw.compute_psd(method="welch", fmin=0.5, fmax=40.0, verbose="ERROR")
    psd, freqs = spectrum.get_data(return_freqs=True)

    features = {}
    for idx, ch in enumerate(raw.ch_names):
        ch_psd = psd[idx]
        total_power = float(_integrate(ch_psd, freqs))
        for band, (low, high, _) in BANDS.items():
            mask = (freqs >= low) & (freqs < high)
            power = float(_integrate(ch_psd[mask], freqs[mask])) if np.sum(mask) >= 2 else 0.0
            features[f"{ch}_{band}_abs"] = power
            features[f"{ch}_{band}_rel"] = (power / total_power) if total_power > 0 else 0.0

    return features
