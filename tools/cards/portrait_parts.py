"""Elementy wspólne dla portretów: rogi, skrzydła, kosmyki, latarnie i drewno."""

from pixel_art import Art


def horn(art: Art, path: str, ramp="horn", every=4.5, **options):
    options = {"puff": 5, "light": (-0.4, -0.85), "bias": -0.08} | options
    mask = art.tube(path, ramp, **options)
    art.bands(path, every, -1, mask)
    return mask


def lock(art: Art, path: str, ramp="hair", **options):
    options = {"puff": 3, "bias": -0.1} | options
    mask = art.tube(path, ramp, **options)
    art.grain(path, mask)
    return mask


def wing(art: Art, membrane: str, bones: list[str], claw: str, veins=(), ramp="wing", bone="bone", horn_ramp="horn", bias=0.0):
    """Błona z fałdami przy kościach, na niej kości, na końcu pazur na zgięciu."""
    mask = art.shape(membrane, ramp, puff=14, light=(-0.2, -0.6), bias=bias)
    for path in bones[1:]:
        # Cień obok kości układa błonę w fałdy.
        shifted = ", ".join(f"{float(x) + 2} {float(y) + 1}" for x, y, _ in (p.split() for p in path.split(",")))
        art.crease(shifted, -1, mask)
    for vein in veins:
        art.crease(vein, 1, mask)
    for path in bones[::-1]:
        art.tube(path, bone, puff=2)
    art.tube(claw, horn_ramp, puff=2, bias=0.2)
    return mask


def plank(art: Art, outline: str, first: str, last: str, count=4, ramp="wood", **options):
    mask = art.shape(outline, ramp, **({"puff": 4} | options))
    art.strands(first, last, count, [-1, 1, -1], mask)
    return mask


def lantern(art: Art, x: int, y: int, height=9, metal="metal", light="light"):
    """Wisząca latarnia; (x, y) to środek górnej krawędzi szkła."""
    h = height
    art.shape(f"{x - 5} {y}!, {x + 5} {y}!, {x + 4} {y + h}!, {x - 4} {y + h}!", light, puff=4, light=(0, 0), bias=0.1, outline=None)
    art.shift(art.area(f"{x - 2} {y + 2}!, {x + 2} {y + 2}!, {x + 2} {y + h - 1}!, {x - 2} {y + h - 1}!"), 2)
    art.shape(f"{x - 6} {y}!, {x - 2} {y - 4}!, {x + 2} {y - 4}!, {x + 6} {y}!", metal, puff=2)
    art.shape(f"{x - 5} {y + h}!, {x + 5} {y + h}!, {x + 4} {y + h + 2}!, {x - 4} {y + h + 2}!", metal, puff=2)
    for column in (x - 5, x, x + 4):
        art.line(f"{column} {y}, {column} {y + h}", metal, 1)
    art.line(f"{x} {y - 7}, {x} {y - 4}", metal, 2)


def candle(art: Art, x: int, y: int, height=9, wax="wax", light="light"):
    """Świeca z płomieniem; (x, y) to dół świecy."""
    art.shape(f"{x - 2} {y - height}!, {x + 3} {y - height}!, {x + 3} {y}!, {x - 2} {y}!", wax, puff=2)
    art.line(f"{x} {y - height - 1}, {x} {y - height}", wax, 0)
    art.flame(f"{x + 0.5} {y - height - 8}!, {x + 2.5} {y - height - 3}, {x + 0.5} {y - height}, {x - 1.5} {y - height - 3}", light, 0.8, base=3)
