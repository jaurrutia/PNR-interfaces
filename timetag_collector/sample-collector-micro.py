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
import os
import csv
from dotenv import load_dotenv, dotenv_values 
import argparse
# loading variables from .env file
load_dotenv() 
 

class App(ttk.Frame):
    def __init__(self):
        self.root = Tk()
        self.root.title("TimeTag Sample Collector")
        self.options={}

        #initialize snAPI
        self.sn = snAPI()
        
        self.sn.getDeviceIDs()
        self.sn.getDevice()
        self.sn.initDevice(MeasMode.T2)
        self.sn.loadIniConfig(r"config\MH.ini")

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
        self.outer_frame = ttk.Frame(self.root, width=500, height=550)
        self.inner_frame = ttk.Frame(self.outer_frame, width=500, height=550)
        self.config_frame = ttk.Frame(self.inner_frame, width=500, height=150)

        #- labels
        self.bin_width_frame = ttk.Labelframe(self.config_frame, text="Bin Width (us)", height=50)
        self.acq_time_frame = ttk.Labelframe(self.config_frame, text="Acq. Time (ms)", height=50)
        self.output_file_frame = ttk.Labelframe(self.config_frame, text="Output File Path", height=50)

        self.g2_label_frame = ttk.Labelframe(self.inner_frame, text="g(2)", height=150)
        self.g2_channel0_label = ttk.Label(self.g2_label_frame, text="Channel 0", font=tk.font.Font(size=15), anchor="center")
        self.g2_channel0_text = ttk.Label(self.g2_label_frame, text="N/A", font=tk.font.Font(size=15), width=14, anchor="e", background="#21252B", border=1)
        
        self.g2_channel1_label = ttk.Label(self.g2_label_frame, text="Channel 1", font=tk.font.Font(size=15), anchor="center")
        self.g2_channel1_text = ttk.Label(self.g2_label_frame, text="N/A", font=tk.font.Font(size=15), width=14, anchor="e", background="#21252B", border=1)
        
        self.g2_channel2_label = ttk.Label(self.g2_label_frame, text="Channel 2", font=tk.font.Font(size=15), anchor="center")
        self.g2_channel2_text = ttk.Label(self.g2_label_frame, text="N/A", font=tk.font.Font(size=15), width=14, anchor="e", background="#21252B", border=1)
        
        self.g2_channel3_label = ttk.Label(self.g2_label_frame, text="Channel 3", font=tk.font.Font(size=15), anchor="center")
        self.g2_channel3_text = ttk.Label(self.g2_label_frame, text="N/A", font=tk.font.Font(size=15), width=14, anchor="e", background="#21252B", border=1)
        
        self.g2_channel4_label = ttk.Label(self.g2_label_frame, text="Channel 4", font=tk.font.Font(size=15), anchor="center")
        self.g2_channel4_text = ttk.Label(self.g2_label_frame, text="N/A", font=tk.font.Font(size=15), width=14, anchor="e", background="#21252B", border=1)
        self.photon_count_label_frame = ttk.Labelframe(self.inner_frame, text="mean photon cnt/s", height=50)
        self.photon_count_label = ttk.Label(self.photon_count_label_frame, text="", font=tk.font.Font(size=20), anchor="center")
        self.status_label = ttk.Label(self.inner_frame, text=f"IDLE", font=tk.font.Font(size=12), anchor="center")

        # ----------------------------------------------------------------------------------------------------------------------------------- vars
        self.bin_width_var = tk.IntVar(value=1) # in microseconds
        self.acq_time_var = tk.IntVar(value=1000) # in microsecons
        self.output_file_var = tk.StringVar(value=os.getenv("OUTPUT_FILE"))
        if self.output_file_var.get() == "":
            self.output_file_var.set("default")

        #- entries
        self.bin_width_entry = ttk.Entry(self.bin_width_frame, textvariable=self.bin_width_var, width=30)
        self.acq_time_entry = ttk.Entry(self.acq_time_frame, textvariable=self.acq_time_var, width=30)
        self.output_file_entry = ttk.Entry(self.output_file_frame, textvariable=self.output_file_var, width=60)

        #- buttons
        self.sample_button = ttk.Button(self.inner_frame, text="Sample G2 for 2.5s", command=self.call_sample_correlateG2)
        self.record_button = ttk.Button(self.inner_frame, text="Record", command=self.call_record_correlateG2)
        self.quit_button = ttk.Button(self.inner_frame, text="Quit", command=self.root.destroy)

        #layout
        self.outer_frame.pack(fill="both", expand=True)
        self.inner_frame.place(in_=self.outer_frame, anchor="c", relx=.5, rely=.5)

        self.config_frame.pack(fill=X, expand=True, anchor=CENTER, pady=10)
        self.bin_width_frame.grid(column=0, row=0)
        self.bin_width_entry.pack(fill=X, expand=True)
        self.acq_time_frame.grid(column=1, row=0)
        self.acq_time_entry.pack(fill=X, expand=True)
        self.output_file_frame.grid(column=0, row=1, columnspan=2)
        self.output_file_entry.pack(fill=X, expand=True)

        self.g2_label_frame.pack(fill=X, expand=True)
        self.g2_channel0_label.grid(column=0, row=0)
        self.g2_channel0_text.grid(column=1, row=0)

        self.g2_channel1_label.grid(column=0, row=1)
        self.g2_channel1_text.grid(column=1, row=1)

        self.g2_channel2_label.grid(column=0, row=2)
        self.g2_channel2_text.grid(column=1, row=2)

        self.g2_channel3_label.grid(column=0, row=3)
        self.g2_channel3_text.grid(column=1, row=3)

        self.g2_channel4_label.grid(column=0, row=4)
        self.g2_channel4_text.grid(column=1, row=4)
        
        self.photon_count_label_frame.pack(fill=X, expand=True)
        self.photon_count_label.pack(fill=X, expand=True)
        ttk.Separator(self.inner_frame,orient="horizontal").pack(fill=X, pady=10, expand=True)
        self.status_label.pack(fill=X, expand=True)
        ttk.Separator(self.inner_frame,orient="horizontal").pack(fill=X, pady=10, expand=True)

        self.sample_button.pack(fill=X, expand=True, pady=5)
        self.record_button.pack(fill=X, expand=True, pady=5)
        self.quit_button.pack(fill=X, expand=True, pady=5)

        #set option defaults

        #automatic behaviors
        self.root.after(50, self.get_rates)

        self.root.mainloop()

    def get_rates(self):
        self.photon_count_label["text"]=f"{','.join([str(float(rate/1e6)) for rate in self.sn.getCountRates()])}"
        self.root.after(50, self.get_rates)

    def call_sample_correlateG2(self):
        self.status_label["text"]="SAMPLING"
        self.root.after(50, self.sample_correlateG2)

    def call_record_correlateG2(self):
        self.status_label["text"]="RECORDING"
        self.root.after(50, self.record_correlateG2)

    def record_correlateG2(self):
        import time
        timestr = time.strftime("%Y%m%d-%H%M%S")
        self.sn.setPTUFilePath(f"{os.curdir}\\{timestr}")
        self.sn.timeTrace.setHistorySize(self.acq_time_var.get()*1e-3) # in seconds
        self.sn.timeTrace.setNumBins(int((self.acq_time_var.get()*1e-3)*self.bin_width_var.get()*1e6)) #10E6
        self.sn.timeTrace.measure(self.acq_time_var.get(), waitFinished=True, savePTU=True)
        counts, times = self.sn.timeTrace.getData(False)

        #self.sn.closeDevice(True)
        #self.sn.getFileDevice(f"{os.curdir}\\{timestr}.ptu")
        #self.sn.initDevice(MeasMode.T2)
        #self.sn.loadIniConfig("config\MH.ini")

        #WRITE CSV TO FILE HERE
        loc = f"{os.curdir}\\{timestr}.csv"
        if(self.output_file_var.get() != "default"):
            loc = self.output_file_var.get()
            loc = loc.replace("TIMESTR", timestr)
        with open(loc, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile, delimiter=' ',
                            quotechar='|', quoting=csv.QUOTE_MINIMAL)
            writer.writerow(["Chan0","Chan1","Chan2","Chan3","Chan4"])
            for i in range(len(times)):
                writer.writerow([counts[0][i], counts[1][i], counts[2][i], counts[3][i], counts[4][i]])
        
        self.status_label["text"]="IDLE"

        #self.root.after(50, self.root.destroy)

    def sample_correlateG2(self):
        """Measure G2 correlation function for the selected arms."""
        acq_time_var = 2500 # in microseconds
        self.sn.timeTrace.setHistorySize(acq_time_var*1e-3)
        self.sn.timeTrace.setNumBins(int((acq_time_var*1e-3)*self.bin_width_var.get()*1e6))
        self.sn.timeTrace.measure(acq_time_var, waitFinished=True, savePTU=False)
        counts, times = self.sn.timeTrace.getData(False)

        #channel 0
        arm = counts[0]
        nbar = np.mean(arm)
        g2 = (np.mean(arm*arm) - nbar)/(nbar**2)
        self.g2_channel0_text["text"]="%2.4f" % g2

        #channel 1
        arm = counts[1]
        nbar = np.mean(arm)
        g2 = (np.mean(arm*arm) - nbar)/(nbar**2)
        self.g2_channel1_text["text"]="%2.4f" % g2

        #channel 2
        arm = counts[2]
        nbar = np.mean(arm)
        g2 = (np.mean(arm*arm) - nbar)/(nbar**2)
        self.g2_channel2_text["text"]="%2.4f" % g2

        #channel 3
        arm = counts[3]
        nbar = np.mean(arm)
        g2 = (np.mean(arm*arm) - nbar)/(nbar**2)
        self.g2_channel3_text["text"]="%2.4f" % g2

        #channel 4
        arm = counts[4]
        nbar = np.mean(arm)
        g2 = (np.mean(arm*arm) - nbar)/(nbar**2)
        self.g2_channel4_text["text"]="%2.4f" % g2
        
        self.status_label["text"]="IDLE"

if(__name__ == "__main__"):
    if len(sys.argv) > 1:
        parser = argparse.ArgumentParser(description='Collect timetagged sample data - CLI mode.')
        parser.add_argument('inipath', help="path to MH.ini file that configures the multiharp device.")
        parser.add_argument('destination', help="path where output will be saved.")
        parser.add_argument('binwidth', type=int, help="bin width in nanooseconds.")
        parser.add_argument('acqtime', type=int, help="acquisition time in microseconds.")

        args = parser.parse_args()

        timestr = time.strftime("%Y%m%d-%H%M%S")
        sn = snAPI()
        sn.getDeviceIDs()
        sn.getDevice()
        sn.initDevice(MeasMode.T2)
        sn.loadIniConfig(args.inipath)
        sn.setPTUFilePath(f"{os.curdir}\\{timestr}")
        sn.timeTrace.setHistorySize(args.acqtime/1000000)
        sn.timeTrace.setNumBins(int(args.acqtime/1000000*args.binwidth*1e9))
        sn.timeTrace.measure(args.acqtime, waitFinished=True, savePTU=True)
        counts, times = sn.timeTrace.getData(False)

        #WRITE CSV TO FILE HERE
        loc = f"{os.curdir}\\{timestr}.csv"
        if(args.destination != "default"):
            loc = args.destination
        with open(loc, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile, delimiter=' ',
                            quotechar='|', quoting=csv.QUOTE_MINIMAL)
            writer.writerow(["Chan0","Chan1","Chan2","Chan3","Chan4"])
            for i in range(len(times)):
                writer.writerow([counts[0][i], counts[1][i], counts[2][i], counts[3][i], counts[4][i]])
    else:
        App()
