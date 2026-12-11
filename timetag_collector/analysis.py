import numpy as np


def compute_g2_per_channel(counts, dark_rates=None, bin_width_ps=80):
    """
    calculates g^2 = (<n^2> - <n>) / <n>^2 for each chanel
    If dark_rates on, it calculates the corrected g^2
    """
    num_channels = counts.shape[0]
    g2_raw = np.full(num_channels, np.nan)
    g2_corrected = np.full(num_channels, np.nan)
    bin_width_s = bin_width_ps * 1e-12

    for ch in range(num_channels):
        arm = counts[ch].astype(float)
        nbar = np.mean(arm)
        if nbar > 0:
            g2_raw[ch] = (np.mean(arm ** 2) - nbar) / (nbar ** 2)

            if dark_rates is not None and dark_rates[ch] > 0:
                n_dark = dark_rates[ch] * bin_width_s
                n_sig = nbar - n_dark
                if n_sig > 0:
                    # Standard correction for non correlated poissonian background:
                    # g2_true = 1 + (g2_meas - 1) * (<n_tot> / <n_sig>)^2
                    g2_corrected[ch] = 1.0 + (g2_raw[ch] - 1.0) * ((nbar / n_sig) ** 2)

    return g2_raw, g2_corrected


def compute_photon_number_frequencies(counts):
    """
    Computes frequency (bin numbers and probability) where k photons were detected
    k = 0, 1, 2, ..., k_max, in each chanel
    """
    num_channels = counts.shape[0]
    int_counts = counts.astype(int)
    max_photons = int(np.max(int_counts)) if int_counts.size > 0 else 0

    k_values = np.arange(0, max_photons + 1)
    freq_matrix = np.zeros((max_photons + 1, num_channels), dtype=int)
    prob_matrix = np.zeros((max_photons + 1, num_channels), dtype=float)

    for ch in range(num_channels):
        hist = np.bincount(int_counts[ch], minlength=max_photons + 1)
        freq_matrix[:, ch] = hist
        total_bins = np.sum(hist)
        if total_bins > 0:
            prob_matrix[:, ch] = hist / total_bins

    return k_values, freq_matrix, prob_matrix