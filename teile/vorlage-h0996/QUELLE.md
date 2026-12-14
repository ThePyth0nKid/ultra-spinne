# Herkunft: H-0996 Hardware (ggldnl)

- Quelle: https://github.com/ggldnl/H-0996-Hardware , Stand Commit `5d695c18c671c21c0c11167e545ec754311dc021` (12.11.2026)
- Lizenz: CERN Open Hardware Licence v2 – Weakly Reciprocal (CERN-OHL-W-2.0), Text in `LICENSE.md`.
- Unverändert übernommen: `stl/` (base, femur, tibia, bracket_A, bracket_B, top_stiffeners, bottom_stiffeners,
  battery_mount, servo_mod, electronics_mount) und `step/` (wie im Original benannt).
- Achtung: Die STEP-Dateien sind ein anderer Stand als die STLs (z. B. `top_stiffeners.step` 146,8 statt 132 mm lang,
  `motor_bracket.step` statt bracket_A/B). Die Ultra-Spinne nutzt die **STLs** – so wie die URDF der Vorlage.
- Unsere Änderungen an Vorlage-Teilen liegen getrennt in `../eigen/` (z. B. `obere_versteifung.stl` = top_stiffeners
  kopfüber + Opferrippen), erzeugt aus `cad/*.py`.
