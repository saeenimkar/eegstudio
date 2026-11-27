def filter_eeg(raw, low_freq=0.5, high_freq=40.0, notch_freq=50.0):
    """Return a filtered copy of the raw EEG recording."""
    filtered = raw.copy()
    if notch_freq and notch_freq > 0:
        filtered.notch_filter(freqs=[notch_freq], verbose="ERROR")
    filtered.filter(l_freq=low_freq, h_freq=high_freq, verbose="ERROR")
    return filtered
