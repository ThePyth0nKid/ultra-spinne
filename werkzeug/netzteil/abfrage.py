"""Kiprim DC310S am Mac auslesen (SCPI über CH340, 115200 Bd). Nur Abfragen, schaltet nie.

Aufruf: werkzeug/netzteil/.venv/bin/python werkzeug/netzteil/abfrage.py [port]
"""
import sys, serial

PORT = sys.argv[1] if len(sys.argv) > 1 else "/dev/cu.usbserial-1120"
FRAGEN = {"*IDN?": "Gerät", "VOLT?": "Soll-Spannung V", "CURR?": "Strombegrenzung A",
          "OUTP?": "Ausgang", "MEAS:VOLT?": "gemessen V", "MEAS:CURR?": "gemessen A",
          "MEAS:POW?": "gemessen W", "SYST:ERR?": "Fehler"}

with serial.Serial(PORT, 115200, timeout=0.5) as s:
    for cmd, name in FRAGEN.items():
        s.reset_input_buffer(); s.write((cmd + "\n").encode())
        print(f"{name:18} {s.read(80).decode(errors='replace').strip()}")
