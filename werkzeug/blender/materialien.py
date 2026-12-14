"""Materialien der Ultra-Spinne (Blender 5.1). Eine Rolle je Teil (aus teile.json), dazu „geist“ für den Baustand.

Look „echt“: wie gedruckt – schwarzes PETG matt mit feinen Schichtlinien, grafitgraue Servos, goldener Riss (COB),
Spinnenaugen als LED. Der IGOULTRA-Look ändert Licht und Linien (steuer.py), nicht diese Materialien.
"""
import bpy

GOLD = (1.0, 0.56, 0.10)


def _neu(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    return m, nt, bsdf


def _grund(name, farbe, rauheit, metall=0.0, spec=0.5, coat=0.0):
    m, nt, b = _neu(name)
    b.inputs["Base Color"].default_value = (*farbe, 1)
    b.inputs["Roughness"].default_value = rauheit
    b.inputs["Metallic"].default_value = metall
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Coat Weight"].default_value = coat
    return m, nt, b


def petg(name="PETG schwarz", farbe=(0.016, 0.016, 0.018)):
    """Schichtlinien 0,2 mm als Bump über die lokale Z-Achse des Teils (in Meter: 0,0002)."""
    m, nt, b = _grund(name, farbe, 0.48, spec=0.55)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 6.283185 / 0.0002
    sin = nt.nodes.new("ShaderNodeMath")
    sin.operation = "SINE"
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.00003
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mul.inputs[0])
    nt.links.new(mul.outputs[0], sin.inputs[0])
    nt.links.new(sin.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def leuchten(name, farbe, arm, eigenschaft, farb_eigenschaft=None):
    """Emission, Stärke (und optional Farbe) per Treiber an einer Eigenschaft des Armatur-Objekts."""
    m, nt, b = _grund(name, (0.05, 0.04, 0.03), 0.35)
    b.inputs["Emission Color"].default_value = (*farbe, 1)
    fc = b.inputs["Emission Strength"].driver_add("default_value")
    v = fc.driver.variables.new()
    v.name = "s"
    v.targets[0].id = arm
    v.targets[0].data_path = f'["{eigenschaft}"]'
    fc.driver.expression = "s"
    if farb_eigenschaft:
        for i in range(3):
            fc = b.inputs["Emission Color"].driver_add("default_value", i)
            v = fc.driver.variables.new()
            v.name = "c"
            v.targets[0].id = arm
            v.targets[0].data_path = f'["{farb_eigenschaft}"][{i}]'
            fc.driver.expression = "c"
    return m


def geist():
    """Bauplan-Geist: halbtransparentes Blau mit Fresnel-Kante (für noch nicht gebaute Teile)."""
    m, nt, b = _grund("Geist", (0.05, 0.35, 1.0), 0.3)
    b.inputs["Alpha"].default_value = 0.18
    b.inputs["Emission Color"].default_value = (0.1, 0.45, 1.0, 1)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 3.0
    nt.links.new(lw.outputs["Facing"], mul.inputs[0])
    nt.links.new(mul.outputs[0], b.inputs["Emission Strength"])
    m.surface_render_method = "BLENDED"
    m.use_transparency_overlap = True
    m.use_fake_user = True          # sonst fällt es beim Speichern weg (noch kein Teil benutzt es)
    return m


def alle(arm):
    return {
        "petg": petg(),
        "servo": _grund("Servo Gehäuse", (0.03, 0.032, 0.036), 0.38, spec=0.6)[0],
        "stahl": _grund("Stahl", (0.75, 0.75, 0.77), 0.22, metall=1.0)[0],
        "schalter": _grund("Schalter", (0.02, 0.02, 0.02), 0.4)[0],
        "akku": _grund("Akku", (0.03, 0.05, 0.12), 0.35, coat=0.6)[0],
        "platine": _grund("Platine Jetson", (0.01, 0.10, 0.04), 0.32, coat=0.4)[0],
        "platine_blau": _grund("Platine Servo2040", (0.01, 0.03, 0.14), 0.32, coat=0.4)[0],
        "osmo": _grund("Osmo", (0.025, 0.025, 0.028), 0.42)[0],
        "linse": _grund("Linse", (0.01, 0.02, 0.05), 0.04, spec=1.0, coat=1.0)[0],
        "riss": leuchten("Riss COB", GOLD, arm, "riss_licht"),
        "auge": leuchten("Spinnenaugen", (1.0, 0.12, 0.05), arm, "augen_licht", "augen_farbe"),
        "geist": geist(),
    }
