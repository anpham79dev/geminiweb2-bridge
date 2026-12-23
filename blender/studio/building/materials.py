import bpy

DEFAULT = {
    "id": "default_gray",
    "color": "#b8b8b8",
    "roughness": 0.6,
    "metallic": 0,
    "transmission": 0,
    "emission": 0,
}


def create_materials(specs):
    return {spec["id"]: create_material(spec) for spec in specs}


def create_material(spec):
    material = bpy.data.materials.new(spec["id"])
    material.use_nodes = True
    shader = next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    color = _parse_color(spec["color"])
    values = {
        "Base Color": color,
        "Roughness": spec["roughness"],
        "Metallic": spec["metallic"],
        "Transmission Weight": spec["transmission"],
    }
    if spec["emission"] > 0:
        values |= {"Emission Color": color, "Emission Strength": spec["emission"]}
    for name, value in values.items():
        shader.inputs[name].default_value = value
    return material


def _parse_color(text):
    channels = (int(text[i : i + 2], 16) / 255 for i in (1, 3, 5))
    return (*(_to_linear(c) for c in channels), 1.0)


def _to_linear(channel):
    return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
