"""Entfernt Metadaten verlustfrei aus JPEG und PNG, ohne neu zu komprimieren (vor jeder Veröffentlichung).

JPEG: COM und APP1/APP3–APP13/APP15 fliegen raus (EXIF, XMP, Blender-Pfad als Kommentar). Bleiben: APP0 nur als „JFIF“,
APP2 nur als ICC-Profil, APP14 (Adobe, Farbraum). Alles nach dem letzten EOI wird abgeschnitten (Vorschau-Anhänge).
PNG: nur die Bild-Chunks bleiben (IHDR, PLTE, tRNS, gAMA, cHRM, sRGB, iCCP, pHYs, sBIT, bKGD, IDAT, IEND); Text-Chunks
(tEXt, zTXt, iTXt), eXIf und tIME fliegen raus.

Aufruf:  python werkzeug/bild_metadaten_weg.py <datei|ordner> …   (ändert die Dateien an Ort und Stelle)
"""
import struct
import sys
import zlib
from pathlib import Path

PNG_SIG = b"\x89PNG\r\n\x1a\n"
PNG_BEHALTEN = {b"IHDR", b"PLTE", b"tRNS", b"gAMA", b"cHRM", b"sRGB", b"iCCP", b"pHYs", b"sBIT", b"bKGD", b"IDAT", b"IEND"}
OHNE_LAENGE = {0x01, 0xD8, *range(0xD0, 0xD8)}          # TEM, SOI, RST0–7


def _behalten_jpeg(m: int, block: bytes) -> bool:
    if m == 0xFE:                                        # COM
        return False
    if m == 0xE0:
        return block[4:9] == b"JFIF\0"                   # JFXX (Vorschaubild) fliegt raus
    if m == 0xE2:
        return block[4:16] == b"ICC_PROFILE\0"
    if m == 0xEE:                                        # Adobe: Farbraum-Hinweis
        return True
    return not (0xE1 <= m <= 0xEF)


def saeubern(daten: bytes) -> bytes:
    """JPEG säubern. Wirft ValueError bei kaputten Dateien (lieber abbrechen als halb säubern)."""
    if daten[:2] != b"\xff\xd8":
        raise ValueError("kein JPEG")
    aus, i, n = bytearray(b"\xff\xd8"), 2, len(daten)
    while i < n:
        if daten[i] != 0xFF:
            raise ValueError(f"Marker erwartet bei Byte {i}")
        while i + 1 < n and daten[i + 1] == 0xFF:        # Füllbytes FF FF …
            i += 1
        if i + 1 >= n:
            raise ValueError("Datei endet im Marker")
        m = daten[i + 1]
        if m in OHNE_LAENGE:
            aus += daten[i:i + 2]; i += 2; continue
        if m == 0xDA:                                    # Start of Scan: Bilddaten bis zum letzten EOI
            ende = daten.rfind(b"\xff\xd9")
            if ende < i:
                raise ValueError("kein EOI nach dem Bildteil")
            aus += daten[i:ende + 2]
            return bytes(aus)
        if i + 4 > n:
            raise ValueError("Datei endet im Segmentkopf")
        laenge = int.from_bytes(daten[i + 2:i + 4], "big")
        if laenge < 2 or i + 2 + laenge > n:
            raise ValueError(f"Segmentlänge {laenge} passt nicht (Byte {i})")
        block = daten[i:i + 2 + laenge]
        if _behalten_jpeg(m, block):
            aus += block
        i += 2 + laenge
    raise ValueError("kein Bildteil gefunden")


def saeubern_png(daten: bytes) -> bytes:
    if daten[:8] != PNG_SIG:
        raise ValueError("kein PNG")
    aus, i, n = bytearray(PNG_SIG), 8, len(daten)
    while i < n:
        if i + 8 > n:
            raise ValueError("PNG endet im Chunk-Kopf")
        laenge = struct.unpack(">I", daten[i:i + 4])[0]
        art = daten[i + 4:i + 8]
        ende = i + 12 + laenge
        if ende > n:
            raise ValueError(f"PNG-Chunk {art!r} abgeschnitten")
        if zlib.crc32(daten[i + 4:i + 8 + laenge]) != struct.unpack(">I", daten[i + 8 + laenge:ende])[0]:
            raise ValueError(f"PNG-Chunk {art!r}: Prüfsumme falsch")
        if art in PNG_BEHALTEN:
            aus += daten[i:ende]
        i = ende
        if art == b"IEND":
            return bytes(aus)
    raise ValueError("PNG ohne IEND")


def saeubern_datei(pfad: Path, daten: bytes) -> bytes:
    endung = pfad.suffix.lower()
    if endung in (".jpg", ".jpeg"):
        return saeubern(daten)
    if endung == ".png":
        return saeubern_png(daten)
    return daten


if __name__ == "__main__":
    dateien = [f for a in sys.argv[1:] for f in ([Path(a)] if Path(a).is_file() else Path(a).rglob("*"))
               if f.is_file() and f.suffix.lower() in (".jpg", ".jpeg", ".png")]
    n = 0
    for f in dateien:
        alt = f.read_bytes(); neu = saeubern_datei(f, alt)
        if neu != alt:
            f.write_bytes(neu); n += 1
    print(f"{n} von {len(dateien)} Bildern gesäubert")
