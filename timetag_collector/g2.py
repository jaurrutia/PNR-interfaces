import tkinter as tk
from snAPI.Main import *
import matplotlib

matplotlib.use('TkAgg',force=True)
from matplotlib import pyplot as plt
print("Switched to:",matplotlib.get_backend())
import time
from tkinter import font
from tkinter import *
from tkinter import ttk
import numpy as np

class App(ttk.Frame):
    def __init__(self):
        #Initialize root Tk instance
        self.root = Tk()
        self.root.title("G2 Tool")
        self.options={}

        #initialize snAPI
        self.sn = snAPI()
        self.sn.getDeviceIDs()
        self.sn.getDevice()
        self.sn.initDevice(MeasMode.T2)
        self.sn.loadIniConfig(r"config\MH.ini")

        # Initialize style
        self.style = ttk.Style()
        self.style.theme_use("clam")
        # Create style used by default for all Frames
        self.style.configure('TFrame', background='black')
        self.style.configure('TLabelframe', background='black')
        self.style.configure('TLabelframe.Label', background='black', foreground="white")
        self.style.configure('TLabel', background='black', foreground="white")
        self.style.configure('TButton',borderwidth=0, bordercolor="#000")
        self.style.configure('TEntry', borderwidth=0, bordercolor="#000", relief="solid", lightcolor="#000", darkcolor="#000")
        self.style.map("TButton", bordercolor=[("!active", "#000")], background=[('!active', "#21252B"), ('pressed', '#51555B'), ("active", "#282C34")], foreground=[('!active', '#fff'), ('pressed', '#fff'), ('active', '#fff')])
        self.style.map("TEntry", bordercolor=[("focus", "#000")], borderwidth=[("focus", 0)], fieldbackground=[('!active', "#21252B"), ('pressed', '#51555B'), ("active", "#282C34")], foreground=[('!active', '#fff'), ('pressed', '#fff'), ('active', '#fff')])


        #initialize components
        #- frames
        self.outer_frame = ttk.Frame(self.root, width=700, height=500)
        self.inner_frame = ttk.Frame(self.outer_frame, width=700, height=500)
        self.config_frame = ttk.Frame(self.inner_frame, width=700, height=200)

        #- labels
        self.bin_width_frame = ttk.Labelframe(self.config_frame, text="Bin Width (us)", height=50)
        self.acq_time_frame = ttk.Labelframe(self.config_frame, text="Acq. Time (ms)", height=50)

        self.arm1_frame = ttk.Labelframe(self.config_frame, text="Arm 1 Channel (0-4)", height=50)
        self.arm2_frame = ttk.Labelframe(self.config_frame, text="Arm 2 Channel (0-4)", height=50)

        self.arm_label = ttk.Label(self.config_frame, text="If arm channels are the same, self correlation is performed", font=tk.font.Font(size=10), anchor="center")

        self.g2_label_frame = ttk.Labelframe(self.inner_frame, text="g(2)", height=50)
        self.g2_label = ttk.Label(self.g2_label_frame, text="N/A", font=tk.font.Font(size=40), anchor="center")
        self.photon_count_label_frame = ttk.Labelframe(self.inner_frame, text="counts per bin/s", height=50)
        self.photon_count_label = ttk.Label(self.photon_count_label_frame, text="", font=tk.font.Font(size=40), anchor="center")
        self.status_label = ttk.Label(self.inner_frame, text=f"IDLE", font=tk.font.Font(size=12), anchor="center")

        #- vars
        self.bin_width_var = tk.IntVar(value=1)
        self.acq_time_var = tk.IntVar(value=500)

        self.arm1_var = tk.IntVar(value=1)
        self.arm2_var = tk.IntVar(value=1)

        #- entries
        self.bin_width_entry = ttk.Entry(self.bin_width_frame, textvariable=self.bin_width_var, width=25)
        self.acq_time_entry = ttk.Entry(self.acq_time_frame, textvariable=self.acq_time_var, width=25)

        self.arm1_entry = ttk.Entry(self.arm1_frame, textvariable=self.arm1_var, width=25)
        self.arm2_entry = ttk.Entry(self.arm2_frame, textvariable=self.arm2_var, width=25)

        #- buttons
        self.collect_button = ttk.Button(self.inner_frame, text="Read g(2)", command=self.call_correlateG2)
        self.auto_collect_button = ttk.Button(self.inner_frame, text="Auto-Collect Disabled", command=self.toggle_auto_collect)
        self.quit_button = ttk.Button(self.inner_frame, text="Quit", command=self.root.destroy)

        #layout
        self.outer_frame.pack(fill="both", expand=True)
        self.inner_frame.place(in_=self.outer_frame, anchor="c", relx=.5, rely=.5)

        self.config_frame.pack(fill=X, expand=True, anchor=CENTER)
        self.bin_width_frame.grid(column=0, row=0)
        self.bin_width_entry.pack(fill=X, expand=True)
        self.acq_time_frame.grid(column=1, row=0)
        self.acq_time_entry.pack(fill=X, expand=True)
        self.arm1_frame.grid(column=0, row=1)
        self.arm1_entry.pack(fill=X, expand=True)
        self.arm2_frame.grid(column=1, row=1)
        self.arm2_entry.pack(fill=X, expand=True)

        self.arm_label.grid(column=0, columnspan=2, row=2, pady=5)

        self.g2_label_frame.pack(fill=X, expand=True)
        self.g2_label.pack(fill=X, expand=True)
        self.photon_count_label_frame.pack(fill=X, expand=True)
        self.photon_count_label.pack(fill=X, expand=True)
        ttk.Separator(self.inner_frame,orient="horizontal").pack(fill=X, pady=10, expand=True)
        self.status_label.pack(fill=X, expand=True)
        ttk.Separator(self.inner_frame,orient="horizontal").pack(fill=X, pady=10, expand=True)

        self.collect_button.pack(fill=X, expand=True, pady=5)
        self.auto_collect_button.pack(fill=X, expand=True, pady=5)
        self.quit_button.pack(fill=X, expand=True, pady=5)

        #set option defaults
        self.options["auto_collect"]=False

        #automatic behaviors
        self.root.after(50, self.get_rates)

        self.root.mainloop()

    def toggle_auto_collect(self):
        self.options["auto_collect"]= not self.options["auto_collect"]
        if(self.options["auto_collect"] == True):
            self.auto_collect_button["text"] = "Auto-Collect Enabled"
            self.acq_time_entry["state"]=DISABLED
            self.bin_width_entry["state"]=DISABLED
            self.collect_button["state"]=DISABLED
            self.root.after(100, self.call_correlateG2)
        else:
            self.auto_collect_button["text"] = "Auto-Collect Disabled"
            self.acq_time_entry["state"]=ACTIVE
            self.bin_width_entry["state"]=ACTIVE
            self.collect_button["state"]=ACTIVE

    def get_rates(self):
        self.photon_count_label["text"]=f"{','.join([str(float(rate/1e6)) for rate in self.sn.getCountRates()])}"
        self.root.after(50, self.get_rates)

    def call_correlateG2(self):
        self.status_label["text"]="COLLECTING"
        self.root.after(50, self.correlateG2)

    def correlateG2(self):
        #sn.correlation.setG2Parameters(1, 1, 1e10, 1e6)
        self.sn.timeTrace.setHistorySize(self.acq_time_var.get()/1000)
        self.sn.timeTrace.setNumBins(int(self.acq_time_var.get()/1000*self.bin_width_var.get()*1e6))
        self.sn.timeTrace.measure(self.acq_time_var.get(), waitFinished=True, savePTU=False)
        counts, times = self.sn.timeTrace.getData(False)
        if self.arm1_var.get() == self.arm2_var.get():
            arm = counts[self.arm1_var.get()]
            nbar = np.mean(arm)
            g2 = (np.mean(arm*arm) - nbar)/(nbar**2)
            self.g2_label["text"]="%2.4f" % g2
        else:
            arm1 = counts[self.arm1_var.get()]
            arm2 = counts[self.arm2_var.get()]
            nbar1 = np.mean(arm1)
            nbar2 = np.mean(arm2)
            g2 = (np.mean(arm1*arm2))/(nbar1*nbar2)
            self.g2_label["text"]="%2.4f" % g2

        if(self.options["auto_collect"] == True):
            self.auto_collect_button["text"] = "Auto-Collect Enabled"
            self.collect_button["state"]=DISABLED
            self.root.after(333, self.call_correlateG2)
        
        self.status_label["text"]="IDLE"

if(__name__ == "__main__"):
    App()