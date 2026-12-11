import os
import time
from collections import deque
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, font
import numpy as np

import matplotlib
matplotlib.use("TkAgg", force=True)
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from analysis import compute_g2_per_channel, compute_photon_number_frequencies
from storage import MeasurementStorage


class TimeTagApp:
    def __init__(self, controller, default_dir=None, default_family="sample"):
        self.controller = controller
        self.root = tk.Tk()
        self.root.title("TimeTag Quantum Optics Collector")
        self.root.configure(bg="#121417")

        # Variables de configuración
        self.bin_width_var = tk.IntVar(value=80)       # ps
        self.acq_time_var = tk.IntVar(value=1_000_000) # us (1 s por defecto)
        self.dark_time_var = tk.IntVar(value=2_500_000)# us (2.5 s)
        self.save_dir_var = tk.StringVar(value=default_dir or os.path.abspath("data"))
        self.family_name_var = tk.StringVar(value=default_family)
        self.subtract_dark_plot_var = tk.BooleanVar(value=True)

        # Buffers para gráfica en tiempo real (ventana de 60 puntos)
        self.max_points = 60
        self.start_time = time.time()
        self.time_buffer = deque(maxlen=self.max_points)
        self.rate_buffers = [deque(maxlen=self.max_points) for _ in range(self.controller.num_channels)]
        self.avg_buffers = [deque(maxlen=self.max_points) for _ in range(self.controller.num_channels)]

        self._setup_styles()
        self._build_layout()
        self._init_plot()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.after(150, self.update_live_rates)

    def _setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")
        bg_main = "#121417"
        bg_card = "#1E2229"
        fg_text = "#F0F4F8"

        self.style.configure("TFrame", background=bg_main)
        self.style.configure("Card.TFrame", background=bg_card)
        self.style.configure("TLabelframe", background=bg_card, foreground=fg_text)
        self.style.configure("TLabelframe.Label", background=bg_card, foreground="#61AFEF", font=("Segoe UI", 10, "bold"))
        self.style.configure("TLabel", background=bg_card, foreground=fg_text, font=("Segoe UI", 10))
        self.style.configure("Status.TLabel", background=bg_main, foreground="#98C379", font=("Segoe UI", 11, "bold"))
        self.style.configure("TCheckbutton", background=bg_card, foreground=fg_text)
        self.style.configure(
            "TButton",
            background="#2C313A",
            foreground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            padding=6,
        )
        self.style.map("TButton", background=[("active", "#3E4451"), ("pressed", "#4B5263")])
        self.style.configure("TEntry", fieldbackground="#282C34", foreground="#FFFFFF")

    def _build_layout(self):
        main_container = ttk.Frame(self.root, padding=12)
        main_container.pack(fill="both", expand=True)

        # Panel izquierdo: Controles y telemetría
        left_panel = ttk.Frame(main_container)
        left_panel.pack(side="left", fill="y", padx=(0, 12))

        # 1. Parámetros de adquisición
        acq_frame = ttk.Labelframe(left_panel, text="Parámetros de Adquisición", padding=10)
        acq_frame.pack(fill="x", pady=(0, 8))

        ttk.Label(acq_frame, text="Bin Width (ps):").grid(row=0, column=0, sticky="w", pady=3)
        ttk.Entry(acq_frame, textvariable=self.bin_width_var, width=16).grid(row=0, column=1, sticky="e", pady=3)

        ttk.Label(acq_frame, text="Acq. Time (µs):").grid(row=1, column=0, sticky="w", pady=3)
        ttk.Entry(acq_frame, textvariable=self.acq_time_var, width=16).grid(row=1, column=1, sticky="e", pady=3)

        ttk.Label(acq_frame, text="Dark Time (µs):").grid(row=2, column=0, sticky="w", pady=3)
        ttk.Entry(acq_frame, textvariable=self.dark_time_var, width=16).grid(row=2, column=1, sticky="e", pady=3)

        # 2. Almacenamiento y familia de archivos
        file_frame = ttk.Labelframe(left_panel, text="Guardado de Archivos (.ptu / .csv)", padding=10)
        file_frame.pack(fill="x", pady=(0, 8))

        ttk.Label(file_frame, text="Carpeta destino:").grid(row=0, column=0, sticky="w")
        dir_row = ttk.Frame(file_frame, style="Card.TFrame")
        dir_row.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(2, 6))
        ttk.Entry(dir_row, textvariable=self.save_dir_var, width=26).pack(side="left", fill="x", expand=True)
        ttk.Button(dir_row, text="...", width=3, command=self.browse_directory).pack(side="right", padx=(4, 0))

        ttk.Label(file_frame, text="Familia de archivos:").grid(row=2, column=0, sticky="w")
        ttk.Entry(file_frame, textvariable=self.family_name_var, width=32).grid(row=3, column=0, columnspan=2, sticky="ew", pady=(2, 0))

        # 3. Tabla de g(2) y Dark Counts por canal
        stats_frame = ttk.Labelframe(left_panel, text="Telemetría por Canal", padding=10)
        stats_frame.pack(fill="x", pady=(0, 8))

        headers = ["Canal", "Dark (Hz)", "g(2) Raw", "g(2) Corr"]
        for col, h in enumerate(headers):
            ttk.Label(stats_frame, text=h, font=("Segoe UI", 9, "bold")).grid(row=0, column=col, padx=6, pady=(0, 4))

        self.dark_labels = []
        self.g2_raw_labels = []
        self.g2_corr_labels = []

        for ch in range(self.controller.num_channels):
            ttk.Label(stats_frame, text=f"Ch {ch}").grid(row=ch + 1, column=0, padx=6, pady=2)

            lbl_dark = ttk.Label(stats_frame, text="0.0", width=9, anchor="e")
            lbl_dark.grid(row=ch + 1, column=1, padx=4, pady=2)
            self.dark_labels.append(lbl_dark)

            lbl_g2 = ttk.Label(stats_frame, text="N/A", width=8, anchor="e")
            lbl_g2.grid(row=ch + 1, column=2, padx=4, pady=2)
            self.g2_raw_labels.append(lbl_g2)

            lbl_g2c = ttk.Label(stats_frame, text="N/A", width=8, anchor="e")
            lbl_g2c.grid(row=ch + 1, column=3, padx=4, pady=2)
            self.g2_corr_labels.append(lbl_g2c)

        # 4. Botones de acción
        actions_frame = ttk.Frame(left_panel)
        actions_frame.pack(fill="x", pady=4)

        ttk.Button(actions_frame, text="1. Medir Dark Counts", command=self.trigger_dark_counts).pack(fill="x", pady=3)
        ttk.Button(actions_frame, text="2. Muestrear g(2) (2.5 s, sin guardar)", command=self.trigger_sample_g2).pack(fill="x", pady=3)
        ttk.Button(actions_frame, text="3. Grabar Medición (.ptu + .csv)", command=self.trigger_record).pack(fill="x", pady=3)
        ttk.Button(actions_frame, text="Reiniciar Gráfica", command=self.reset_plot).pack(fill="x", pady=3)

        self.status_label = ttk.Label(left_panel, text="ESTADO: IDLE", style="Status.TLabel", anchor="center")
        self.status_label.pack(fill="x", pady=(8, 0))

        # Panel derecho: Gráfica en tiempo real
        right_panel = ttk.Labelframe(main_container, text="Promedio de Cuentas en Tiempo Real (kcnt/s)", padding=10)
        right_panel.pack(side="right", fill="both", expand=True)

        top_plot_bar = ttk.Frame(right_panel, style="Card.TFrame")
        top_plot_bar.pack(fill="x", pady=(0, 6))

        ttk.Checkbutton(
            top_plot_bar,
            text="Restar Dark Counts en gráfica",
            variable=self.subtract_dark_plot_var
        ).pack(side="left")

        self.live_summary_label = ttk.Label(top_plot_bar, text="Promedio actual: -- kcnt/s")
        self.live_summary_label.pack(side="right")

        self.plot_container = ttk.Frame(right_panel, style="Card.TFrame")
        self.plot_container.pack(fill="both", expand=True)

    def _init_plot(self):
        self.fig = Figure(figsize=(6.8, 4.8), dpi=100, facecolor="#1E2229")
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor("#121417")
        self.ax.tick_params(colors="#ABB2BF")
        for spine in self.ax.spines.values():
            spine.set_color("#3E4451")

        self.ax.set_xlabel("Tiempo transcurrido (s)", color="#ABB2BF")
        self.ax.set_ylabel("Promedio móvil de cuentas (kcnt/s)", color="#ABB2BF")
        self.ax.grid(True, linestyle="--", alpha=0.25, color="#5C6370")

        colors = ["#61AFEF", "#98C379", "#E5C07B", "#E06C75", "#C678DD"]
        self.lines = []
        for ch in range(self.controller.num_channels):
            line, = self.ax.plot([], [], label=f"Ch {ch}", color=colors[ch % len(colors)], linewidth=1.8)
            self.lines.append(line)

        self.ax.legend(loc="upper left", facecolor="#1E2229", edgecolor="#3E4451", labelcolor="#F0F4F8")
        self.fig.tight_layout()

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.plot_container)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def browse_directory(self):
        selected = filedialog.askdirectory(initialdir=self.save_dir_var.get())
        if selected:
            self.save_dir_var.set(selected)

    def reset_plot(self):
        self.start_time = time.time()
        self.time_buffer.clear()
        for ch in range(self.controller.num_channels):
            self.rate_buffers[ch].clear()
            self.avg_buffers[ch].clear()

    def update_live_rates(self):
        """Actualiza el promedio móvil de cuentas y redibuja la gráfica."""
        try:
            if self.subtract_dark_plot_var.get():
                rates_khz = self.controller.get_net_rates() / 1e3
            else:
                rates_khz = self.controller.get_live_rates() / 1e3

            elapsed = time.time() - self.start_time
            self.time_buffer.append(elapsed)

            current_means = []
            for ch in range(self.controller.num_channels):
                self.rate_buffers[ch].append(rates_khz[ch])
                # Promedio móvil sobre los últimos 10 muestreos (~1.5 s)
                recent = list(self.rate_buffers[ch])[-10:]
                moving_avg = float(np.mean(recent))
                self.avg_buffers[ch].append(moving_avg)
                current_means.append(moving_avg)

                self.lines[ch].set_data(self.time_buffer, self.avg_buffers[ch])

            self.ax.relim()
            self.ax.autoscale_view()
            self.canvas.draw_idle()

            summary_str = " | ".join(f"Ch{i}:{m:.2f}" for i, m in enumerate(current_means))
            self.live_summary_label["text"] = f"Prom. (kcnt/s): {summary_str}"
        except Exception as exc:
            self.status_label["text"] = f"ERROR LECTURA: {exc}"

        self.root.after(150, self.update_live_rates)

    def _set_busy(self, text):
        self.status_label["text"] = f"ESTADO: {text}"
        self.root.update_idletasks()

    def trigger_dark_counts(self):
        self._set_busy("MIDIENDO DARK COUNTS...")
        self.root.after(50, self._run_dark_counts)

    def _run_dark_counts(self):
        try:
            dark_hz = self.controller.measure_dark_counts(
                acq_time_us=self.dark_time_var.get(),
                bin_width_ps=self.bin_width_var.get(),
            )
            for ch, val in enumerate(dark_hz):
                self.dark_labels[ch]["text"] = f"{val:.1f}"
            self._set_busy("DARK COUNTS CALIBRADOS")
        except Exception as exc:
            messagebox.showerror("Error Dark Counts", str(exc))
            self._set_busy("IDLE")

    def trigger_sample_g2(self):
        self._set_busy("MUESTREANDO g(2)...")
        self.root.after(50, self._run_sample_g2)

    def _run_sample_g2(self):
        try:
            counts, _ = self.controller.acquire_trace(
                acq_time_us=2_500_000,
                bin_width_ps=self.bin_width_var.get(),
                save_ptu=False,
            )
            g2_raw, g2_corr = compute_g2_per_channel(
                counts,
                dark_rates=self.controller.dark_rates,
                bin_width_ps=self.bin_width_var.get(),
            )
            self._update_g2_labels(g2_raw, g2_corr)
            self._set_busy("IDLE")
        except Exception as exc:
            messagebox.showerror("Error Muestreo g(2)", str(exc))
            self._set_busy("IDLE")

    def trigger_record(self):
        self._set_busy("GRABANDO MEDICIÓN...")
        self.root.after(50, self._run_record)

    def _run_record(self):
        try:
            bin_w = self.bin_width_var.get()
            acq_t = self.acq_time_var.get()
            save_dir = self.save_dir_var.get()
            family = self.family_name_var.get()

            paths = MeasurementStorage.build_file_paths(save_dir, family)
            active_chs = self.controller.get_active_channels()

            counts, times = self.controller.acquire_trace(
                acq_time_us=acq_t,
                bin_width_ps=bin_w,
                save_ptu=True,
                ptu_base_path=paths["ptu_base"],
            )

            g2_raw, g2_corr = compute_g2_per_channel(
                counts,
                dark_rates=self.controller.dark_rates,
                bin_width_ps=bin_w,
            )
            self._update_g2_labels(g2_raw, g2_corr)

            k_vals, freq_mat, prob_mat = compute_photon_number_frequencies(counts)

            metadata = MeasurementStorage.create_metadata_dict(
                family_name=family,
                measurement_type="signal_acquisition",
                bin_width_ps=bin_w,
                acq_time_us=acq_t,
                active_channels=active_chs,
                dark_rates_hz=self.controller.dark_rates,
                g2_raw=g2_raw,
                g2_corr=g2_corr,
            )

            MeasurementStorage.save_trace_csv(paths["trace_csv"], times, counts, metadata)
            MeasurementStorage.save_frequency_csv(paths["freq_csv"], k_vals, freq_mat, prob_mat, metadata)

            self._set_busy(f"GUARDADO: {os.path.basename(paths['ptu_base'])}")
        except Exception as exc:
            messagebox.showerror("Error al Grabar", str(exc))
            self._set_busy("IDLE")

    def _update_g2_labels(self, g2_raw, g2_corr):
        for ch in range(self.controller.num_channels):
            self.g2_raw_labels[ch]["text"] = f"{g2_raw[ch]:.4f}" if not np.isnan(g2_raw[ch]) else "N/A"
            self.g2_corr_labels[ch]["text"] = f"{g2_corr[ch]:.4f}" if not np.isnan(g2_corr[ch]) else "N/A"

    def on_close(self):
        self.controller.close()
        self.root.destroy()

    def run(self):
        self.root.mainloop()