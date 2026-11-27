from datetime import datetime

BANDS = ["delta", "theta", "alpha", "beta", "gamma"]


def _build_band_power_rows(features):
    if not features:
        return "<tr><td colspan='3'>No band-power features extracted.</td></tr>"

    rows = []
    for band in BANDS:
        rel_vals = [v for k, v in features.items() if k.endswith(f"_{band}_rel")]
        abs_vals = [v for k, v in features.items() if k.endswith(f"_{band}_abs")]
        mean_rel = (sum(rel_vals) / len(rel_vals)) if rel_vals else 0.0
        mean_abs = (sum(abs_vals) / len(abs_vals)) if abs_vals else 0.0
        rows.append(
            f"<tr>"
            f"<td><strong>{band.capitalize()}</strong></td>"
            f"<td>{mean_rel:.4f}</td>"
            f"<td>{mean_abs:.3e}</td>"
            f"</tr>"
        )
    return "".join(rows)


def generate_html_report(filename, metadata, prediction, features=None):
    probs_rows = "".join(
        f"<tr><td>{cls}</td><td>{val}%</td></tr>"
        for cls, val in prediction["probabilities"].items()
    )
    band_rows = _build_band_power_rows(features)
    qc_label = "Pass" if metadata.get("qc_passed") else "Review Required"
    qc_color = "#065f46" if metadata.get("qc_passed") else "#92400e"
    qc_bg = "#d1fae5" if metadata.get("qc_passed") else "#fef3c7"

    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8" />
        <style>
            body {{
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
                background: #f1f5f9;
                color: #0f172a;
                margin: 0;
                padding: 32px;
            }}
            .container {{
                max-width: 860px;
                margin: 0 auto;
            }}
            .banner {{
                background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 65%, #0f766e 100%);
                color: #ffffff;
                padding: 24px 28px;
                border-radius: 14px;
                margin-bottom: 20px;
            }}
            .banner h1 {{
                margin: 0 0 6px 0;
                font-size: 24px;
            }}
            .banner p {{
                margin: 0;
                color: #cbd5e1;
                font-size: 14px;
            }}
            .card {{
                background: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 12px;
                padding: 20px 24px;
                margin-bottom: 18px;
                box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
            }}
            .card h2 {{
                margin: 0 0 14px 0;
                font-size: 17px;
                color: #0f172a;
                border-bottom: 1px solid #e2e8f0;
                padding-bottom: 8px;
            }}
            table {{
                border-collapse: collapse;
                width: 100%;
                margin-top: 8px;
            }}
            th, td {{
                border: 1px solid #e2e8f0;
                padding: 10px 12px;
                text-align: left;
                font-size: 14px;
            }}
            th {{
                background: #f8fafc;
                font-weight: 600;
            }}
            .pill {{
                display: inline-block;
                padding: 3px 10px;
                border-radius: 999px;
                font-weight: 600;
                font-size: 13px;
                background: {qc_bg};
                color: {qc_color};
            }}
            .disclaimer {{
                background: #fffbeb;
                border: 1px solid #fde68a;
                border-left: 4px solid #f59e0b;
                color: #78350f;
                padding: 14px 16px;
                border-radius: 8px;
                font-size: 13.5px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="banner">
                <h1>EEGstudio — Research Analysis Report</h1>
                <p><strong>File:</strong> {filename} &nbsp;|&nbsp; <strong>Generated:</strong> {datetime.now().strftime('%d-%m-%Y %H:%M')}</p>
            </div>

            <div class="card">
                <h2>Recording Metadata &amp; Signal QC</h2>
                <table>
                    <tr><th>Channels</th><td>{metadata['channels']}</td></tr>
                    <tr><th>Sampling Rate</th><td>{metadata['sampling_rate']} Hz</td></tr>
                    <tr><th>Duration</th><td>{metadata['duration_seconds']:.2f} s</td></tr>
                    <tr><th>QC Status</th><td><span class="pill">{qc_label}</span></td></tr>
                </table>
            </div>

            <div class="card">
                <h2>Mean Band Power Summary (Across Channels)</h2>
                <table>
                    <tr>
                        <th>Frequency Band</th>
                        <th>Mean Relative Power</th>
                        <th>Mean Absolute Power</th>
                    </tr>
                    {band_rows}
                </table>
            </div>

            <div class="card">
                <h2>Classification Output ({prediction['mode']})</h2>
                <p><strong>Predicted Class:</strong> {prediction['predicted_class']}</p>
                <table>
                    <tr><th>Class</th><th>Probability</th></tr>
                    {probs_rows}
                </table>
            </div>

            <div class="disclaimer">
                <strong>Research Disclaimer:</strong> {prediction['note']}
            </div>
        </div>
    </body>
    </html>
    """
