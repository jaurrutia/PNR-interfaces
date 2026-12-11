import os
import sys
import argparse
from dotenv import load_dotenv

from hardware import MultiHarpController
from analysis import compute_g2_per_channel, compute_photon_number_frequencies
from storage import MeasurementStorage
from gui import TimeTagApp

load_dotenv()


def run_cli(args):
    controller = MultiHarpController(ini_path=args.inipath)
    try:
        if args.dark_time > 0:
            print(f"Measuring dark {args.dark_time} us...")
            controller.measure_dark_counts(acq_time_us=args.dark_time, bin_width_ps=args.binwidth)

        paths = MeasurementStorage.build_file_paths(args.directory, args.family)
        active_chs = controller.get_active_channels()

        counts, times = controller.acquire_trace(
            acq_time_us=args.acqtime,
            bin_width_ps=args.binwidth,
            save_ptu=True,
            ptu_base_path=paths["ptu_base"],
        )

        g2_raw, g2_corr = compute_g2_per_channel(
            counts,
            dark_rates=controller.dark_rates,
            bin_width_ps=args.binwidth,
        )
        k_vals, freq_mat, prob_mat = compute_photon_number_frequencies(counts)

        metadata = MeasurementStorage.create_metadata_dict(
            family_name=args.family,
            measurement_type="cli_acquisition",
            bin_width_ps=args.binwidth,
            acq_time_us=args.acqtime,
            active_channels=active_chs,
            dark_rates_hz=controller.dark_rates,
            g2_raw=g2_raw,
            g2_corr=g2_corr,
        )

        MeasurementStorage.save_trace_csv(paths["trace_csv"], times, counts, metadata)
        MeasurementStorage.save_frequency_csv(paths["freq_csv"], k_vals, freq_mat, prob_mat, metadata)
        print(f"Prefix of generated files: {paths['ptu_base']}")
    finally:
        controller.close()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        parser = argparse.ArgumentParser(description="Collector TimeTag modular (GUI / CLI).")
        parser.add_argument("inipath", help="Path to file MH.ini of MultiHarp device.")
        parser.add_argument("directory", help="Saved files directory.")
        parser.add_argument("family", help="Name of files set (prefix).")
        parser.add_argument("binwidth", type=int, help="Bin width in picoseconds (ps).")
        parser.add_argument("acqtime", type=int, help="Adquisition time in microseconds (us).")
        parser.add_argument("--dark-time", type=int, default=0, help="Optional time in microseconds (us) for dark counts callibration.")
        run_cli(parser.parse_args())
    else:
        default_dir = os.getenv("OUTPUT_DIR") or os.path.abspath("data")
        default_family = os.getenv("OUTPUT_FAMILY") or "experimento"
        ini_file = os.getenv("MH_INI_PATH") or os.path.join("config", "MH.ini")

        hw_controller = MultiHarpController(ini_path=ini_file)
        app = TimeTagApp(hw_controller, default_dir=default_dir, default_family=default_family)
        app.run()