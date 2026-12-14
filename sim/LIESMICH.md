# Simulation: erzeugte Dateien

`ultra.urdf` und `pose_stehend.json` werden auf deinem Rechner erzeugt. Sie verweisen mit absoluten Pfaden auf die
Netze der Vorlage, darum liegen sie nicht im Repo. Voraussetzung: Vorlage geholt (siehe README, Abschnitt „Grundlage“).

```bash
# URDF mit den Massen der Ultra-Spinne (QY3240MG, PETG, Jetson, Osmo, Akku)
.cad/bin/python werkzeug/urdf_ultra.py vorlage/H-0996-Simulation/Hexapod-Hardware/hexapod.urdf sim/ultra.urdf

# Spinne in der Physik aufstellen, Lage jedes Teils als JSON (läuft in der Umgebung der Vorlage-Simulation)
cd vorlage/H-0996-Simulation
PYTHONPATH=. python ../../werkzeug/spinne_pose.py ../../sim/pose_stehend.json --urdf ../../sim/ultra.urdf
```

Danach baut `werkzeug/blender/aktualisieren.sh` den 3D-Zwilling (`docs/3d_zwilling.md`).
