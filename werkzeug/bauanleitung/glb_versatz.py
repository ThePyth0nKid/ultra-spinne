"""GLB-Nacharbeit: Ruhelage animierter Knoten = letzter Translations-Schlüssel (montierter Zustand).

Der Blender-glTF-Export schreibt bei NLA-Streifen ohne aktive Action als Ruhelage 0 – die Teile standen im Nullpunkt,
model-viewer zeigte das Modell winzig (13.12.2026). Geändert wird nur der JSON-Block (node.translation); die
Binärdaten bleiben unberührt (der Export teilt gleiche Schlüsselreihen zwischen Knoten). Läuft auch in Blender-Python.
"""
import json
import struct
import sys


def ruhe_auf_ende(pfad):
    b = bytearray(open(pfad, "rb").read())
    jl = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + jl])
    bin0 = 20 + jl + 8
    n = 0
    for an in j.get("animations", []):
        for ch in an["channels"]:
            if ch["target"]["path"] != "translation":
                continue
            a = j["accessors"][an["samplers"][ch["sampler"]]["output"]]
            bv = j["bufferViews"][a["bufferView"]]
            o = bin0 + bv.get("byteOffset", 0) + a.get("byteOffset", 0) + (a["count"] - 1) * 12
            j["nodes"][ch["target"]["node"]]["translation"] = list(struct.unpack("<3f", bytes(b[o:o + 12])))
            n += 1
    if n:
        js = json.dumps(j, separators=(",", ":")).encode()
        js += b" " * ((4 - len(js) % 4) % 4)          # GLB: JSON-Block auf 4 Byte aufgefüllt
        rest = bytes(b[20 + jl:])
        neu = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + len(rest)) + struct.pack("<II", len(js), 0x4E4F534A) + js + rest
        open(pfad, "wb").write(neu)
    return n


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(p, ruhe_auf_ende(p))
