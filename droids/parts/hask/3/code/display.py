"""A small screen of separate round LEDs, drawn dot by dot."""

import bpy
import numpy as np

# Letters of 5 x 7 dots, one number a column, its lowest bit the top.
LETTERS = {c: bytes.fromhex(h) for c, h in {
    "0": "3E5149453E", "1": "00427F4000", "2": "4261514946", "3": "2141454B31", "4": "1814127F10", "5": "2745454539", "6": "3C4A494930", "7": "0171090503", "8": "3649494936", "9": "064949291E",
    "A": "7E1111117E", "B": "7F49494936", "C": "3E41414122", "D": "7F4141221C", "E": "7F49494941", "F": "7F09090101", "G": "3E41415132", "H": "7F0808087F", "I": "00417F4100", "J": "2040413F01",
    "K": "7F08142241", "L": "7F40404040", "M": "7F0204027F", "N": "7F0408107F", "O": "3E4141413E", "P": "7F09090906", "Q": "3E4151215E", "R": "7F09192946", "S": "4649494931", "T": "01017F0101",
    "U": "3F4040403F", "V": "1F2040201F", "W": "7F2018207F", "X": "6314081463", "Y": "0304780403", "Z": "6151494543", "%": "2313086462", ".": "0000606000", ":": "0000363600", "-": "0808080808", "°": "0609090600", " ": "0000000000"}.items()}
AMBER, GREEN, BLUE, RED, DIM = (1.0, 0.30, 0.02), (0.10, 1.0, 0.16), (0.04, 0.50, 1.0), (1.0, 0.04, 0.02), (0.20, 0.09, 0.03)


class Dots:
    def __init__(self, wide, high):
        self.wide, self.high = wide, high
        self.light = np.zeros((high, wide, 3), np.float32)

    def text(self, x, y, words, colour, big=1):
        for c in words:
            for i, column in enumerate(LETTERS[c]):
                for j in range(7):
                    if column >> j & 1:
                        self.light[y + j * big:y + (j + 1) * big, x + i * big:x + (i + 1) * big] = colour
            x += 6 * big
        return x

    def bar(self, x, y, wide, high, part, colour):
        """In blocks of two, the ones not reached dim."""
        for i in range(0, wide, 3):
            self.light[y:y + high, x + i:x + i + 2] = colour if i < part * wide else np.array(colour) * 0.07

    def graph(self, x, y, wide, high, values, colour):
        before = None
        for i, v in enumerate(values[:wide]):
            top = int(round((1 - v) * (high - 1)))
            self.light[y + top:y + high, x + i] = np.array(colour) * 0.10
            a, b = sorted((top, top if before is None else before))
            self.light[y + a:y + b + 1, x + i] = colour
            before = top


def look(name, frames, at, size, rate=8, strength=1.3):
    """The material: at = its lower left corner, size = (wide, high), both in metres from the middle of its bone.

    The frames stand below one another in one little picture, a point of it for each LED; the material makes the round
    dots, and moves on to the next frame `rate` times a second at 60 pictures a second, round and round.
    """
    many, high, wide = len(frames), frames[0].high, frames[0].wide
    strip = np.ones((many * high, wide, 4), np.float32)
    strip[..., :3] = np.concatenate([one.light for one in frames])
    image = bpy.data.images.new(name, wide, many * high, float_buffer=True)
    image.colorspace_settings.name = "Non-Color"
    image.pixels.foreach_set(strip[::-1].ravel())
    image.pack()
    made = bpy.data.materials.new(name)
    made.use_nodes = True
    n, link = made.node_tree.nodes, made.node_tree.links.new

    def math(kind, *values):
        m = n.new("ShaderNodeMath")
        m.operation = kind
        for k, v in enumerate(values):
            if isinstance(v, (int, float)):
                m.inputs[k].default_value = v
            else:
                link(v, m.inputs[k])
        return m.outputs[0]

    where, apart, back, show, clock = (n.new("ShaderNode" + k) for k in ("TexCoord", "SeparateXYZ", "CombineXYZ", "TexImage", "Value"))
    link(where.outputs["Object"], apart.inputs[0])
    u, v = (math("MULTIPLY_ADD", apart.outputs[axis], 1 / size[k], -at[k] / size[k]) for k, axis in enumerate("XZ"))
    clock.outputs[0].driver_add("default_value").driver.expression = f"frame * {rate / 60}"
    now = math("FLOORED_MODULO", math("FLOOR", math("ADD", clock.outputs[0], 0.001)), many)
    link(u, back.inputs[0])
    link(math("DIVIDE", math("ADD", v, math("SUBTRACT", many - 1, now)), many), back.inputs[1])
    show.image, show.interpolation = image, "Closest"
    link(back.outputs[0], show.inputs[0])
    a, b = (math("SUBTRACT", math("FRACT", math("MULTIPLY", t, dots)), 0.5) for t, dots in ((u, wide), (v, high)))
    far = math("SQRT", math("ADD", math("MULTIPLY", a, a), math("MULTIPLY", b, b)))
    dot = math("MINIMUM", math("MAXIMUM", math("MULTIPLY", math("SUBTRACT", 0.45, far), 10.0), 0.0), 1.0)
    p = n["Principled BSDF"]
    lit = n.new("ShaderNodeVectorMath")
    lit.operation = "ADD"
    link(show.outputs[0], lit.inputs[0])
    lit.inputs[1].default_value = (0.0035,) * 3                 # one that is off can still be seen
    link(lit.outputs[0], p.inputs["Emission Color"])
    link(math("MULTIPLY", dot, strength), p.inputs["Emission Strength"])
    p.inputs["Base Color"].default_value = (0.004, 0.004, 0.005, 1)
    p.inputs["Roughness"].default_value = 0.35
    p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.6, 0.06
    return made


def vitals(name="H-31", many=96):
    """What a droid says of itself: how warm, how full, how busy. One round of it, its end joining its start."""
    turn = 2 * np.pi * np.arange(many) / many
    load = 0.40 + 0.15 * np.sin(3 * turn) + 0.10 * np.sin(7 * turn + 1) + 0.05 * np.sin(17 * turn + 2) + 0.06 * np.sin(23 * turn)
    for at, high in ((20, 0.30), (62, 0.42)):                    # now and then it has to work
        far = (np.arange(many) - at + many / 2) % many - many / 2
        load += high * np.exp(-(far / 4.5) ** 2)
    load = np.clip(load, 0.04, 0.97)
    late = np.exp(-np.arange(many) / 14.0)                       # it warms up after that, and slowly cools
    warm = np.array([(late * load[(k - np.arange(many)) % many]).sum() for k in range(many)]) / late.sum()
    warm = 41.2 + 2.6 * (warm - warm.min()) / np.ptp(warm)
    frames = []
    for k in range(many):
        d = Dots(104, 58)
        d.text(1, 1, name, AMBER)
        if k % 8 < 4:
            d.light[3:6, 61:64] = GREEN
        d.text(67, 1, "SYS OK", GREEN)
        d.light[10, 1:103] = DIM
        whole, part = f"{warm[k]:.1f}".split(".")
        x = d.text(1, 14, whole, AMBER, 2)
        d.text(x, 13, "°C", AMBER)
        d.text(x - 2, 21, "." + part, AMBER)
        d.text(1, 31, "CORE", np.array(AMBER) * 0.35)
        used = 0.60 + 0.06 * (load[(k - 3) % many] > 0.6)
        for row, (word, part, colour) in enumerate((("BAT", 0.87, GREEN), ("CPU", load[k], BLUE), ("MEM", used, BLUE))):
            d.text(46, 13 + 9 * row, word, np.array(colour) * 0.55)
            d.bar(67, 14 + 9 * row, 36, 5, part, colour)
        d.graph(1, 41, 102, 16, load[(k - 101 + np.arange(102)) % many], AMBER)
        d.light[41:57:5, 1:103:4] = np.maximum(d.light[41:57:5, 1:103:4], np.array(DIM) * 0.6)
        frames.append(d)
    return frames
