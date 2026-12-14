"""Löst 'inherits' UND 'include' (G-Code-Vorlagen) eines Bambu-Profils auf und schreibt eine flache JSON für die Slicer-Kommandozeile.
Optional: eigenes Nutzerprofil (z. B. vom Windows-PC) als letzte Ebene drüberlegen.
Aufruf: python profil_flach.py <machine|process|filament> "<Profilname>" <ziel.json> [nutzerprofil.json]"""
import json, sys, pathlib, ast
BASE = pathlib.Path("/Applications/BambuStudio.app/Contents/Resources/profiles/BBL")
art, name, ziel = sys.argv[1], sys.argv[2], sys.argv[3]
nutzer = sys.argv[4] if len(sys.argv) > 4 else None
def lade(n, ordner=art):
    d = json.loads((BASE / ordner / f"{n}.json").read_text())
    inc = d.pop("include", None)
    if d.get("inherits"):
        basis = lade(d["inherits"], ordner); basis.update(d); d = basis
    if inc:
        for t in (ast.literal_eval(inc) if isinstance(inc, str) else inc):
            tv = json.loads((BASE / ordner / f"{t}.json").read_text())
            for k, v in tv.items():
                if k not in ("name", "instantiation", "type", "from", "setting_id"): d[k] = v
    return d
d = lade(name)
if nutzer:
    u = json.loads(pathlib.Path(nutzer).read_text())
    if u.get("inherits") and u["inherits"] != name: d = lade(u["inherits"])
    d.update({k: v for k, v in u.items() if k not in ("inherits", "name", "from", "setting_id", "base_id", "user_id", "updated_time", "version", "is_custom_defined")})
d.pop("inherits", None); d["name"] = name
pathlib.Path(ziel).write_text(json.dumps(d, indent=1))
keys = {"filament": ["filament_type", "nozzle_temperature", "textured_plate_temp", "hot_plate_temp"], "process": ["layer_height", "wall_loops", "sparse_infill_density"], "machine": ["printer_model", "nozzle_diameter"]}[art]
info = {k: d.get(k) for k in keys}
if art == "machine": info["start_gcode_zeilen"] = str(d.get("machine_start_gcode", "")).count("\n")
print(ziel.split("/")[-1], info)
