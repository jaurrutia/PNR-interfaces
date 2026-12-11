import os
import numpy as np
from snAPI.Main import snAPI, MeasMode


class MultiHarpController:
    def __init__(self, ini_path=os.path.join("config", "MH.ini"), num_channels=5):
        self.num_channels = num_channels
        self.sn = snAPI()
        self.sn.getDeviceIDs()
        self.sn.getDevice()
        self.sn.initDevice(MeasMode.T2)
        self.sn.loadIniConfig(ini_path)

        # Dark counts array per chanel in  cts/second (Hz) 
        self.dark_rates = np.zeros(self.num_channels, dtype=float)

    def get_live_rates(self):
        """Instant rates (Hz) of all channels."""
        raw_rates = np.array(self.sn.getCountRates(), dtype=float)
        return raw_rates[:self.num_channels]

    def get_net_rates(self):
        """Net rates (Hz) with dark counts correction."""
        raw = self.get_live_rates()
        return np.maximum(0.0, raw - self.dark_rates)

    def get_active_channels(self, threshold_hz=1.0):
        """Indentifies chanels with active counts (signal)."""
        rates = self.get_live_rates()
        active = [ch for ch, r in enumerate(rates) if r > threshold_hz]
        return active if active else list(range(self.num_channels))

    def measure_dark_counts(self, acq_time_us=2_500_000, bin_width_ps=80):
        """
        Measurment with source off for dark count callibration (Hz).
        """
        counts, _ = self.acquire_trace(
            acq_time_us=acq_time_us,
            bin_width_ps=bin_width_ps,
            save_ptu=False
        )
        acq_time_s = acq_time_us * 1e-6
        for ch in range(self.num_channels):
            total_counts = np.sum(counts[ch])
            self.dark_rates[ch] = total_counts / acq_time_s
        return self.dark_rates.copy()

    def acquire_trace(self, acq_time_us, bin_width_ps, save_ptu=False, ptu_base_path=None):
        """
        Executes a TimeTrace adquisition and optionally saves the .ptu file.
        """
        if save_ptu and ptu_base_path:
            # snAPI add the file extention .ptu
            self.sn.setPTUFilePath(ptu_base_path)

        history_s = acq_time_us * 1e-6
        num_bins = max(1, int(history_s / (bin_width_ps * 1e-12)))

        self.sn.timeTrace.setHistorySize(history_s)
        self.sn.timeTrace.setNumBins(num_bins)
        self.sn.timeTrace.measure(int(acq_time_us), waitFinished=True, savePTU=save_ptu)

        counts, times = self.sn.timeTrace.getData(False)
        return np.array(counts[:self.num_channels]), np.array(times)

    def close(self):
        try:
            self.sn.closeDevice(True)
        except Exception:
            pass