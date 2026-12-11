import os
import csv
import time
import datetime


class MeasurementStorage:
    @staticmethod
    def build_file_paths(directory, family_name, timestamp_str=None):
        """
        Complete paths for the files family of one measurement:
        - <dir>/<family>_<timestamp>        (for .ptu)
        - <dir>/<family>_<timestamp>_trace.csv
        - <dir>/<family>_<timestamp>_freq.csv
        """
        os.makedirs(directory, exist_ok=True)
        if timestamp_str is None:
            timestamp_str = time.strftime("%Y%m%d-%H%M%S")

        clean_family = family_name.strip() or "measurement"
        base_name = f"{clean_family}_{timestamp_str}"
        base_path = os.path.join(directory, base_name)

        return {
            "timestamp_str": timestamp_str,
            "ptu_base": base_path,
            "ptu_file": f"{base_path}.ptu",
            "trace_csv": f"{base_path}_trace.csv",
            "freq_csv": f"{base_path}_freq.csv",
        }

    @staticmethod
    def _write_metadata_header(writer, metadata):
        """Structure header with experimental parameters."""
        writer.writerow(["# METADATA"])
        for key, value in metadata.items():
            writer.writerow([f"# {key}", value])
        writer.writerow(["# DATA_START"])

    @classmethod
    def save_trace_csv(cls, filepath, times, counts, metadata):
        """
        Save counts per bin as a time series with whole metadata.
        """
        num_channels = counts.shape[0]
        header = ["Bin_Index", "Time_s"] + [f"Chan{ch}" for ch in range(num_channels)]

        with open(filepath, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, delimiter=",")
            cls._write_metadata_header(writer, metadata)
            writer.writerow(header)

            for i in range(len(times)):
                row = [i, f"{times[i]:.12e}"] + [int(counts[ch][i]) for ch in range(num_channels)]
                writer.writerow(row)

    @classmethod
    def save_frequency_csv(cls, filepath, k_values, freq_matrix, prob_matrix, metadata):
        """
        Saves the frequency distribution of photons detected by bien (k = 0, 1, 2...).
        """
        num_channels = freq_matrix.shape[1]
        header = (
            ["Photons_Per_Bin"]
            + [f"Freq_Chan{ch}" for ch in range(num_channels)]
            + [f"Prob_Chan{ch}" for ch in range(num_channels)]
        )

        with open(filepath, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, delimiter=",")
            cls._write_metadata_header(writer, metadata)
            writer.writerow(header)

            for idx, k in enumerate(k_values):
                freqs = [int(freq_matrix[idx, ch]) for ch in range(num_channels)]
                probs = [f"{prob_matrix[idx, ch]:.8e}" for ch in range(num_channels)]
                writer.writerow([int(k)] + freqs + probs)

    @staticmethod
    def create_metadata_dict(
        family_name,
        measurement_type,
        bin_width_ps,
        acq_time_us,
        active_channels,
        dark_rates_hz,
        g2_raw,
        g2_corr,
    ):
        """Builds standard directory for experimental parameters"""
        iso_now = datetime.datetime.now().astimezone().isoformat()
        return {
            "Timestamp_ISO": iso_now,
            "Family_Name": family_name,
            "Measurement_Type": measurement_type,
            "Bin_Width_ps": bin_width_ps,
            "Acquisition_Time_us": acq_time_us,
            "Acquisition_Time_s": acq_time_us * 1e-6,
            "Active_Channels": ";".join(map(str, active_channels)),
            "Dark_Counts_Hz": ";".join(f"{r:.2f}" for r in dark_rates_hz),
            "g2_Raw": ";".join(f"{val:.4f}" for val in g2_raw),
            "g2_DarkCorrected": ";".join(f"{val:.4f}" for val in g2_corr),
        }