timetag_collector/
├── main.py              # Punto de entrada (Interfaz Gráfica y modo CLI)
├── hardware.py          # Controlador del dispositivo snAPI (adquisición, rates y dark counts)
├── analysis.py          # Cálculo de g(2), tasas netas y distribución de frecuencia de fotones
├── storage.py           # Guardado de .ptu, .csv de trazas y .csv de frecuencias con metadatos
└── gui.py               # Interfaz Tkinter con gráfica en tiempo real de cuentas promedio
