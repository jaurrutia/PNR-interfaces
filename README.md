# PNR-interfaces

Python GUI interface to collect data with Multiharp hardware with real time visualization of mean photon counts.

Standard libraries are employed with expecio of **snAPI**.


```
timetag_collector/
├── main.py              # Punto de entrada (GUI and  CLI)
├── hardware.py          # snAPI device controller (adquisition, rates and dark counts)
├── analysis.py          # g^(2) calculation, net rate and photon frequency distribution
├── storage.py           # Savinf of .ptu, .csv of time series and .csv of frequency with metadata
└── gui.py               # Tkinter interface with real  cuentas promedio
```