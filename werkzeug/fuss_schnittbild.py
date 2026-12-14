"""Lernbild: Längsschnitt durch den Fußhalter (rechte Halbschale) mit Schalter, Beinchen, Kabelraum und Rille.
Aufruf: python werkzeug/fuss_schnittbild.py <ziel.png>
"""
import sys
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import trimesh
from build123d import export_stl

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cad"))
import ultra_fuss_v2 as f

RUHE, G = f.GEWAEHLT


def schnitt(teil, x):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "t.stl"
        export_stl(teil, str(p))
        m = trimesh.load(p)
    s = m.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
    return s.to_planar(to_2D=trimesh.transformations.rotation_matrix(0, [0, 0, 1]))[0] if s else None


def main(ziel):
    links, rechts, m = f.halter(G, RUHE)
    rahmen, _ = f.rahmen(G, RUHE)
    fig, ax = plt.subplots(figsize=(7, 9), dpi=150)
    fig.patch.set_facecolor("#0d0f12")
    ax.set_facecolor("#0d0f12")
    for teil, farbe, x in ((rechts, "#e8b341", 0.6), (rahmen, "#4fb3ff", 0.6)):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "t.stl"
            export_stl(teil, str(p))
            mesh = trimesh.load(p)
        s = mesh.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
        if s is None:
            continue
        for ent in s.discrete:
            ax.plot(ent[:, 2], ent[:, 1], color=farbe, lw=1.2)   # waagrecht z, senkrecht y
    # Schalter, Beinchen, Lötstellen als Skizze
    sz = f.S_L / 2
    ax.add_patch(plt.Rectangle((f.ZC - sz, m["schalter_u"]), f.S_L, f.S_H, color="#3fcf8e", alpha=.35))
    for dz in (-5.0, 0.0, 5.0):
        ax.plot([f.ZC + dz, f.ZC + dz], [m["schalter_o"], m["schalter_o"] + 3.0], color="#cfa36a", lw=2)
    for dz in (-5.0, 0.0):
        ax.add_patch(plt.Rectangle((f.ZC + dz - 0.8, m["schalter_o"] + 0.6), 1.6, 2.8, color="#ff5a4f", alpha=.45))
    ax.plot([f.ZC - 5, f.ZC - 5, f.ZC + f.AZ - 0.8, f.ZC + f.AZ - 0.8], [m["schalter_o"] + 3.4, m["kabel_o"] - 0.6, m["kabel_o"] - 0.6, f.Y_OBEN],
            color="#ff5a4f", lw=1.4, ls="--")
    tx = dict(color="#e6e8eb", fontsize=8)
    ax.annotate("Kabelraum 6,0 mm\n(Beinchen ≈ 3 mm + Lötstelle\n+ Schrumpfschlauch)", (f.ZC - 2, m["kabel_o"] - 3), xytext=(f.ZC - 30, m["kabel_o"] + 4),
                arrowprops=dict(arrowstyle="->", color="#8a93a0"), **tx)
    ax.annotate("Rille 2,6 × 1,6 mm\nhinauf zur Tibia", (f.ZC + f.AZ - 0.8, -86), xytext=(f.ZC + f.AZ + 4, -80),
                arrowprops=dict(arrowstyle="->", color="#8a93a0"), **tx)
    ax.annotate("Schalter D2F-L", (f.ZC, m["schalter_u"] + 3), xytext=(f.ZC - 30, m["schalter_u"] - 2),
                arrowprops=dict(arrowstyle="->", color="#8a93a0"), **tx)
    ax.annotate("NC-Beinchen bleibt frei\n(oder kürzen)", (f.ZC + 5, m["schalter_o"] + 2.5), xytext=(f.ZC + f.AZ + 4, m["schalter_o"] - 4),
                arrowprops=dict(arrowstyle="->", color="#8a93a0"), **tx)
    ax.annotate("Rahmen mit Polster\n(Fuß 37,0 mm unter Tibia-Spitze)", (f.ZC, m["polster_u"] + 2), xytext=(f.ZC + f.AZ + 4, m["polster_u"] + 1),
                arrowprops=dict(arrowstyle="->", color="#8a93a0"), **tx)
    ax.set_aspect("equal")
    ax.set_xlim(f.ZC - 34, f.ZC + f.AZ + 26)
    ax.set_ylim(m["polster_u"] - 4, f.Y_OBEN + 4)
    ax.tick_params(colors="#8a93a0", labelsize=7)
    for sp in ax.spines.values():
        sp.set_color("#262c35")
    ax.set_title("Fuß V3 mit Kabelraum, Schnitt durch die Mitte (mm)", color="#e6e8eb", fontsize=10)
    fig.tight_layout()
    fig.savefig(ziel, facecolor=fig.get_facecolor())
    print("→", ziel)


if __name__ == "__main__":
    main(sys.argv[1])
