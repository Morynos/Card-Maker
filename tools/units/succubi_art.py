"""Rysunki sześciu Sukubów: głowy i tułowia jako siatki znaków, ruch jako pozy szkieletu.

Każda postać patrzy w prawo w ujęciu 3/4 i ma ok. 34 px wzrostu bez rogów, jak alchemik (Matka jest wyższa).
Kolory pochodzą z palet portretów w tools/cards, więc model i karta to ta sama postać.
"""

import math
import sys
from dataclasses import dataclass
from pathlib import Path

from pixel_figure import Figure, grid

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cards"))
import portrait_brawler, portrait_fire, portrait_frost, portrait_hunter, portrait_mother, portrait_tavern  # noqa: E402

SIZE = (72, 60)
PIVOT = (36, 55)


@dataclass(frozen=True)
class Pose:
    name: str
    lift: int = 0  # tułów i głowa w pionie, ujemne = w górę
    lean: int = 0  # tułów i głowa w poziomie, dodatnie = w stronę wroga
    near: tuple = (-2, 0)  # stopa bliżej widza
    far: tuple = (3, 0)
    swing: int = 0  # wymach rąk w marszu
    flap: float = 0.0  # skrzydła i tkaniny


POSES = {
    "idle": [Pose("rest"), Pose("breathe", lift=1, flap=0.4)],
    "walk": [
        Pose("step", near=(5, 0), far=(-4, -1), swing=-3, flap=0.5),
        Pose("pass", lift=-1, near=(1, 0), far=(1, -3), flap=-0.3),
        Pose("step", near=(-5, -1), far=(5, 0), swing=3, flap=0.5),
        Pose("pass", lift=-1, near=(0, -3), far=(2, 0), flap=-0.3),
    ],
    "attack": [
        Pose("windup", lean=-3, near=(-4, 0), far=(2, 0), flap=1.0),
        Pose("strike", lift=1, lean=4, near=(-5, 0), far=(7, 0), flap=-1.0),
        Pose("recover", lean=1, near=(-3, 0), far=(4, 0), flap=0.2),
    ],
}


def ramps(module, **extra) -> dict[str, list[str]]:
    return {name: text.split() for name, text in (module.RAMPS | extra).items()}


HAIR = {"k": ("hair", 0), "h": ("hair", 1), "r": ("hair", 2), "a": ("hair", 3), "o": ("hair", 4)}
FACE = {
    "x": ("skin", 0), "s": ("skin", 2), "t": ("skin", 3), "f": ("skin", 4), "F": ("skin", 5),
    "e": ("eye", 0), "l": ("lip", 1), "w": ("tooth", 3),
}
HORN = {"K": ("horn", 0), "G": ("horn", 1), "g": ("horn", 2), "I": ("horn", 3), "J": ("horn", 4)}


class Succubus:
    palette: dict[str, list[str]]
    size = SIZE
    pivot = PIVOT
    # Dodatkowe zasoby i węzły sceny modelu, np. cząsteczki.
    scene_resources = ""
    scene_nodes = ""
    hip = -11  # wysokość bioder
    shoulder = -19

    def __init__(self, pose: Pose):
        self.pose = pose
        self.f = Figure(self.size, self.pivot, self.palette)
        self.dx, self.dy = pose.lean, pose.lift
        self.draw()

    # Pomocnicze

    def leg(self, foot, hip_x, skin, boot, tone=3, width=3.0, boot_height=5):
        x, y = foot
        top = (hip_x + self.pose.lean * 0.4, self.hip + self.dy)
        # Kolano wysuwa się do przodu, gdy stopa jest w górze albo z przodu.
        bend = 1.5 if y < 0 or x > hip_x else 0.3
        knee = ((top[0] + x) / 2 + bend, (top[1] + y) / 2 - 0.5)
        ankle = (x, y - 2)
        self.f.limb([top, knee, ankle], width + 0.4, skin, tone, end_width=width - 0.4)
        shaft = (x + (knee[0] - x) * boot_height / 7, y - 1 - boot_height)
        self.f.limb([shaft, (x, y - 2)], width, boot, tone)
        self.f.limb([(x, y - 1.6), (x + 2.2, y - 1.6)], 2.0, boot, tone)

    def legs(self, skin, boot, **options):
        self.leg(self.pose.far, 2, skin, boot, tone=2, **options)
        self.leg(self.pose.near, -2, skin, boot, tone=3, **options)

    def arm(self, shoulder, hand, upper, lower, width=2.6, tone=3, sag=1.5, palm=True):
        a = (shoulder[0] + self.dx, shoulder[1] + self.dy)
        b = (hand[0] + self.dx, hand[1] + self.dy)
        elbow = ((a[0] + b[0]) / 2 - 0.8, (a[1] + b[1]) / 2 + sag)
        self.f.limb([elbow, b], width, lower, tone)
        self.f.limb([a, elbow], width + 0.4, upper, tone)
        if palm:
            self.f.limb([b, b], 2.6, "skin", tone + 1)
        return b

    def body(self, art, ink, x=-6, y=-21):
        self.f.limb([(0.5 + self.dx, y - 1 + self.dy), (0.5 + self.dx, y + 1 + self.dy)], 3.0, "skin", 3)
        self.f.stamp(grid(art), x + self.dx, y + self.dy, ink)

    def head(self, art, ink, x, y):
        # Głowa wychyla się o piksel dalej niż tułów, żeby zamach miał ciężar.
        extra = 1 if self.pose.name == "strike" else -1 if self.pose.name == "windup" else 0
        self.f.stamp(grid(art), x + self.dx + extra, y + self.dy, ink)

    def wing(self, spread=1.0, tone=2, far=False, ramp="wing", bone="bone", drop=0):
        s, flap = spread, self.pose.flap
        root = (-2 + self.dx, -17 + self.dy)
        points = [(-13 * s, -25 * s - 3 * flap), (-20 * s, -17 * s - 4 * flap), (-17 * s, -9 * s - 2 * flap), (-9 * s, -6 * s)]
        if far:
            root = (3 + self.dx, -17 + self.dy)
            points = [(-x * 0.86, y) for x, y in points]
        wrist, *tips = [(x + self.dx, y + self.dy + drop) for x, y in points]
        self.f.wing(root, wrist, tips, ramp, bone, tone)

    def tail(self, ramp, tone=3):
        sway = self.pose.flap * 1.5
        x, y = self.dx * 0.5, self.dy
        self.f.limb([(-3 + x, -11 + y), (-8 + x, -7 + y), (-12 + x, -8 + y - sway), (-14 + x, -12 + y - sway)], 1.6, ramp, tone, end_width=1.0)
        tip = (int(-14 + x), int(-13 + y - sway))
        self.f.dots([(tip[0] + i, tip[1] + j) for i, j in ((-1, 0), (0, 0), (1, 0), (0, -1), (0, -2))], ramp, 1)

    def draw(self):
        raise NotImplementedError


class Brawler(Succubus):
    """Atletka: czerwona skóra, dzikie czarne włosy, owinięte przedramiona i skórzane rękawice."""

    palette = ramps(portrait_brawler, lip="36101a 6a2028", tooth="f4ece0 f4ece0 f4ece0 f4ece0")
    HEAD = """
        .K............K...
        KJK..........KJK..
        KJIK........KIJK..
        KIIK........KIIK..
        .KIgIK....KIgIK...
        .KGgIgkkkkgIgGK...
        ..KGGgaaaarrGK....
        ..kkaaaaaaarrhkk..
        ..kaaoaaarraarhk..
        .kraoaaaaarfaarrk.
        .kraaaarfaaffrarkk
        kkraaarffrffffrfk.
        kraarxtfeeffeefx..
        krrakstfYyffYyfx..
        .krrkxttfffffffx..
        khrrrkxtfwwwwfx...
        .kkhrrkxttfffx....
        ..khhkk.xxxxx.....
    """
    BODY = """
        ...xttffx....
        .xfuVvvVuffx.
        xffuVbvvvufsx
        xtfuVvbvvuttx
        .xtuVvvbvusx.
        ..uuVvvvbuu..
        ...uVvvvvb...
        ...uvvvvvu...
        ...bBCCBBb...
        ...uVvvvwu...
        ...uvvwvvu...
    """
    INK = FACE | HAIR | HORN | {
        "Y": ("eye", 2), "y": ("eye", 3),
        "u": ("shirt", 0), "w": ("shirt", 2), "v": ("shirt", 3), "V": ("shirt", 4),
        "b": ("leather", 2), "B": ("leather", 3), "C": ("steel", 3),
    }
    INK_HEAD = INK | {"w": ("tooth", 3)}

    def fist(self, at, tone=3):
        x, y = at
        self.f.limb([(x - 0.5, y), (x + 1, y)], 4.2, "leather", tone)
        # Ćwieki na kostkach.
        self.f.dots([(round(x + 3), round(y - 1)), (round(x + 3), round(y + 1))], "steel", 4)

    def draw(self):
        p, swing = self.pose, self.pose.swing
        far_hand, near_hand = {
            "windup": ((8, -19), (-9, -16)),
            "strike": ((3, -17), (15, -18)),
            "recover": ((7, -17), (6, -16)),
        }.get(p.name, ((9 + swing * 0.5, -17), (3 - swing * 0.7, -14)))
        self.wing(0.72, drop=-2)
        self.arm((5, self.shoulder + 1), far_hand, "skin", "wrap", 2.8, tone=2, palm=False)
        self.fist((far_hand[0] + self.dx, far_hand[1] + self.dy), 2)
        self.legs("shirt", "leather", width=3.6, boot_height=3)
        self.body(self.BODY, self.INK)
        self.head(self.HEAD, self.INK_HEAD, -9, -38)
        self.arm((-5, self.shoulder + 1), near_hand, "skin", "wrap", 3.2, palm=False)
        self.fist((near_hand[0] + self.dx, near_hand[1] + self.dy))
        if p.name == "strike":
            x, y = near_hand[0] + self.dx + 6, near_hand[1] + self.dy
            self.f.line([(x, y), (x + 4, y)], "eye", 4)
            self.f.line([(x - 1, y - 4), (x + 2, y - 6)], "eye", 3)
            self.f.line([(x - 1, y + 4), (x + 2, y + 6)], "eye", 3)


class Mother(Succubus):
    """Królowa: różowa skóra, zakręcone rogi ze złotem, wielkie skrzydła i suknia ze zbroją."""

    palette = ramps(portrait_mother, tooth="fff4b4 fff4b4 fff4b4 fff4b4")
    hip = -14
    shoulder = -23
    HEAD = """
        ......KKK......KKK......
        ....KKJIgK....KgIJKK....
        ...KJIgGKK....KKGgIJK...
        ..KJIGKKkkkkkkkkKKgIJK..
        ..KIgK.kaaaaaarrkKGgIK..
        .KIgKKkaaoaaaaarrkKGgK..
        .KIgKkaaoaaDaaarrkKGgK..
        .KgGKkaaaaDUDaarrkGgKK..
        ..KgGGKDDDDUDDDrkGgGK...
        ...KyYKraffFffarkKyYK...
        ....KKxxtffFfffrkkYK....
        ...xftkxtEefFeEfxxftx...
        ....xsraxtvVfvVfxxsx....
        ...krrakxttffffx.krk....
        ...krrahkxtllffx.krk....
        ...khrrhkkxxffx..khk....
        ...khrrhk..xxx...khk....
        ....khrhk........khk....
        ....khhk..........k.....
    """
    BODY = """
        ....xftffx.....
        ..muxtUVftxum..
        .mMMuDUVDuMMm..
        mMNMuvDDvuMMMm.
        mYYYuvwUwvuYYm.
        .mmmuvwVwvumm..
        ...uvYwUwYvu...
        ....uvYwYvu....
        ....uvYwYvu....
        ....YYYUYYY....
    """
    INK = FACE | HAIR | HORN | {
        "D": ("gold", 3), "y": ("gold", 2), "Y": ("gold", 4), "U": ("gem", 2), "V": ("gem", 4), "v": ("armor", 2),
        "E": ("hair", 1), "m": ("armor", 0), "M": ("armor", 3), "N": ("armor", 5), "u": ("armor", 1), "w": ("velvet", 4),
    }
    INK_HEAD = INK | {"v": ("eye", 2), "V": ("eye", 4), "e": ("hair", 1)}

    def gown(self):
        p, x, y = self.pose, self.dx, self.dy
        sway = {"step": 2, "pass": 0, "windup": -1, "strike": -2}.get(p.name, 0)
        front = max(p.near[0], p.far[0]) * 0.5
        back = min(p.near[0], p.far[0]) * 0.5
        # Czubki butów spod sukni.
        for foot, tone in ((p.far, 2), (p.near, 3)):
            self.f.limb([(foot[0], foot[1] - 1.6), (foot[0] + 2.4, foot[1] - 1.6)], 2.0, "armor", tone)
        hem = -2
        self.f.polygon([(-5 + x, -15 + y), (4 + x, -15 + y), (7 + front, hem), (4, hem + 1), (-6, hem + 1), (-10 + back - sway, hem)], "armor", 3,
                       shade=lambda px, py: 1 if px < -6 else -1 if px > 4 or (px + (py + 14) // 4) % 4 == 0 else 0)
        self.f.polygon([(-1 + x, -15 + y), (2 + x, -15 + y), (5 + front * 0.6, hem + 1), (-1 + front * 0.6, hem + 1)], "velvet", 3, outline=None,
                       shade=lambda px, py: 1 if px < 1 else -1 if px > 3 else 0)
        for top, bottom in ((-2, -2), (2, 5)):
            self.f.line([(top + x, -15 + y), (bottom + front * 0.6, hem)], "gold", 3)
        self.f.line([(-9 + back - sway, hem), (-6, hem + 1)], "gold", 2)

    def orb(self, at, radius):
        x, y = at
        self.f.limb([(x, y), (x, y)], radius * 2, "eye", 2)
        self.f.limb([(x, y), (x, y)], radius * 1.1, "eye", 3, outline=None)
        self.f.put(x, y, "eye", 4)

    def draw(self):
        p, swing = self.pose, self.pose.swing
        near_hand, far_hand = {
            "windup": ((-6, -34), (9, -31)),
            "strike": ((14, -24), (12, -20)),
            "recover": ((9, -22), (9, -18)),
        }.get(p.name, ((-8 - swing * 0.4, -14), (9 + swing * 0.4, -20)))
        self.wing(1.18, tone=2, far=True, drop=-5)
        self.wing(1.22, tone=3, drop=-5)
        self.arm((5, self.shoulder), far_hand, "armor", "skin", 2.6, tone=2)
        self.gown()
        self.body(self.BODY, self.INK, -7, -25)
        self.head(self.HEAD, self.INK_HEAD, -12, -43)
        hand = self.arm((-5, self.shoulder), near_hand, "armor", "skin", 2.8)
        self.f.dots([(round(hand[0]) - 1, round(hand[1]) + 2), (round(hand[0]), round(hand[1]) + 2)], "gold", 4)
        if p.name == "windup":
            self.orb((2 + self.dx, -47), 3.4)
            self.f.dots([(-3 + self.dx, -50), (7 + self.dx, -49), (6 + self.dx, -44), (-2 + self.dx, -44)], "eye", 3)
        elif p.name == "strike":
            self.orb((20 + self.dx - 1, -23), 4.4)
            self.f.dots([(26, -29), (28, -20), (18, -30), (20, -16)], "eye", 3)
        elif p.name in ("rest", "breathe"):
            self.orb((11 + self.dx, -24 + self.dy), 1.8)


class Hunter(Succubus):
    """Łowczyni: oliwkowy kaptur z rożkami, zielony płaszcz, jasnoróżowa skóra i sztylet."""

    palette = ramps(portrait_hunter, tooth="fee4e0 fee4e0 fee4e0 fee4e0")
    HEAD = """
        .......qqqqq......
        .....qqcCCcbqq....
        ....qcCDDCccbbq...
        ...qcCDDCcccKKbq..
        ..qcCDDCccbKgIKq..
        ..qcCDCccbKGgIK...
        .qcCCCccbkaaKKk...
        .qcCCccbkaaoaark..
        .qbcCccbkaaarfrk..
        .qbcccbkaarffffk..
        .qbcccbkastfeffex.
        .qqbccbkasFfeffex.
        qqbbccbkaxtffffFx.
        qcbbbcbkarxtfllx..
        .qqbbbbkhrkxffx...
        ...qqbqqkhkkxx....
        .....q...kk.......
    """
    BODY = """
        ..PPQQQQQPP..
        .PQRRQQRRQQP.
        PQRRQQQQRQQPP
        PQQPPQQPPQPP.
        .PPuVvbvuPP..
        ...uVbvbu....
        ...uVvbvu....
        ...uvbvbu....
        ...zZZYZz....
        ...uVvvvu....
        ...uvvwvu....
    """
    INK = FACE | HAIR | HORN | {
        "q": ("hood", 0), "b": ("hood", 2), "c": ("hood", 3), "C": ("hood", 4), "D": ("hood", 5),
        "P": ("patch", 0), "Q": ("patch", 3), "R": ("patch", 4),
        "u": ("vest", 0), "v": ("vest", 3), "V": ("vest", 4), "w": ("vest", 2),
        "z": ("strap", 0), "Z": ("strap", 3), "Y": ("light", 3),
    }

    def cape(self):
        p, x, y = self.pose, self.dx, self.dy
        blow = {"step": 3, "strike": 5, "windup": 0}.get(p.name, 1) + p.flap
        self.f.polygon([(-3 + x, -19 + y), (3 + x, -18 + y), (3 + x * 0.5, -6), (0, -3), (-3 - blow * 0.6, -4), (-6 - blow, -2), (-9 - blow, -4), (-7 + x, -14 + y)],
                       "cape", 3, shade=lambda px, py: -1 if (px * 2 + py // 3) % 5 == 0 else 1 if px < -6 - blow * 0.5 else 0)

    def dagger(self, at, angle):
        x, y = at
        c, s = math.cos(angle), math.sin(angle)
        self.f.limb([(x + c * 2, y + s * 2), (x + c * 10, y + s * 10)], 2.4, "steel", 3, end_width=0.8)
        self.f.limb([(x + c * 1.6 - s * 1.6, y + s * 1.6 + c * 1.6), (x + c * 1.6 + s * 1.6, y + s * 1.6 - c * 1.6)], 1.0, "strap", 3)

    def draw(self):
        p, swing = self.pose, self.pose.swing
        near_hand, far_hand = {
            "windup": ((-8, -25), (9, -17)),
            "strike": ((13, -19), (-1, -12)),
            "recover": ((8, -14), (5, -12)),
        }.get(p.name, ((2 - swing, -12), (8 + swing * 0.5, -13)))
        self.wing(0.55, tone=2, drop=-3)
        self.cape()
        self.arm((4, self.shoulder + 1), far_hand, "linen", "linen", 2.4, tone=2)
        self.legs("linen", "strap", boot_height=6)
        self.body(self.BODY, self.INK)
        if p.name == "windup":
            self.dagger((near_hand[0] + self.dx, near_hand[1] + self.dy), -2.5)
        elif p.name != "strike":
            self.dagger((near_hand[0] + self.dx, near_hand[1] + self.dy), -0.5)
        self.head(self.HEAD, self.INK, -10, -37)
        self.arm((-4, self.shoulder + 1), near_hand, "linen", "linen", 2.6)
        if p.name == "strike":
            x, y = near_hand[0] + self.dx + 3, near_hand[1] + self.dy
            for offset, length in ((-3, 5), (0, 8), (3, 5)):
                self.f.line([(x, y + offset), (x + length, y + offset)], "steel", 4 if offset == 0 else 3)


class Frost(Succubus):
    """Wędkarka: błękitna skóra, białe włosy, lodowe rogi i skrzydła, futro i długa wędka."""

    palette = ramps(portrait_frost, lip="5672a4 5672a4", tooth="ffffff ffffff ffffff ffffff", horn="1c4a7a 2f76a6 4ea6cc 7cd0e6 ecffff")
    HEAD = """
        ..K...............
        ..KK...K.......K..
        ..KJK..KK..K..KJK.
        K.KIJK.KJK.KK.KJK.
        KKKIIJKKIK.KJKIIK.
        KJJKIIJJIK.KIJJIK.
        .KKIKgIIgKkKIIgK..
        ...KKgIIgoogIIK...
        ....kkoOOooaark...
        ...kaoOOoooaaark..
        ..kaaOOoooooaaark.
        ..kaoOoooaaoaaark.
        ..kaoooaaofoaofrk.
        .xkaoaaaofffffffx.
        xfxaoaasfEeffEefx.
        .xfkoaaxtYyffYyfx.
        ..kaoaaxtfffffffx.
        ..kaooakxtfllffx..
        ..kaooarkxxfffx...
        ..kaaoark..xxx....
        ..kaaoark.........
        ..kraaark.........
        ...kraak..........
        ...kraak..........
        ....krk...........
        .....k............
    """
    BODY = """
        ....xttffx...
        ..xttfUffftx.
        .xMNNNMNNNMx.
        .mNNMNNNMNNm.
        ..muVbvbvum..
        ...uVvbvvu...
        ...uVbvbvu...
        ...uvvbvvu...
        ..uVvvvvvwu..
        ..uVvvwvvwu..
        .mNNMNNNMNNm.
        .mMNNMNMNNMm.
        ..mmmmmmmmm..
    """
    INK = FACE | HAIR | HORN | {
        "O": ("hair", 6), "o": ("hair", 5), "a": ("hair", 4), "r": ("hair", 3), "E": ("eye", 0), "e": ("eye", 0), "Y": ("eye", 1), "y": ("eye", 2),
        "m": ("fur", 0), "M": ("fur", 2), "N": ("fur", 4), "U": ("ice", 4),
        "u": ("leather", 0), "v": ("leather", 3), "V": ("leather", 4), "w": ("leather", 2), "b": ("strap", 3),
    }

    def rod(self, grip, tip, hook):
        self.f.limb([(grip[0] - (tip[0] - grip[0]) * 0.18, grip[1] - (tip[1] - grip[1]) * 0.18), tip], 1.8, "wood", 3, end_width=0.8)
        self.f.line([tip, hook], "ice", 4)
        self.f.dots([(round(hook[0]), round(hook[1])), (round(hook[0]) + 1, round(hook[1]))], "lure", 2)
        self.f.dots([(round(hook[0]), round(hook[1]) + 1)], "lure", 3)

    def draw(self):
        p, swing, x, y = self.pose, self.pose.swing, self.dx, self.dy
        near_hand, far_hand = {
            "windup": ((-5, -25), (0, -25)),
            "strike": ((12, -17), (9, -14)),
            "recover": ((9, -15), (7, -13)),
        }.get(p.name, ((7 - swing * 0.4, -14), (8 + swing * 0.3, -12)))
        tip, hook = {
            "windup": ((-20, -40), (-26, -32)),
            "strike": ((27, -13), (30, -6)),
            "recover": ((21, -30), (24, -17)),
        }.get(p.name, ((18, -37 + y), (19 - p.flap * 2, -22 + y)))
        self.wing(0.86, tone=3, drop=-3)
        self.arm((4, self.shoulder + 1), far_hand, "skin", "skin", 2.4, tone=2)
        self.legs("skin", "leather", boot_height=6)
        for foot in (p.far, p.near):  # futrzane mankiety butów
            self.f.limb([(foot[0] - 0.6, foot[1] - 7), (foot[0] + 1.2, foot[1] - 7)], 2.0, "fur", 3)
        self.body(self.BODY, self.INK)
        self.head(self.HEAD, self.INK, -10, -41)
        self.rod((near_hand[0] + x, near_hand[1] + y), tip, hook)
        hand = self.arm((-5, self.shoulder + 1), near_hand, "skin", "skin", 2.6)
        self.f.limb([(hand[0] - 2, hand[1]), (hand[0] - 2, hand[1])], 3.0, "fur", 3)
        self.f.limb([hand, hand], 2.6, "leather", 3)
        if p.name == "strike":
            self.f.dots([(24, -18), (29, -17), (31, -12), (25, -8), (33, -8)], "ice", 5)


class Tavern(Succubus):
    """Barmanka: kok z rożkami, biała bluzka z bufiastymi rękawami, zielony gorset i kufel piwa."""

    palette = ramps(portrait_tavern, tooth="fff8ec fff8ec fff8ec fff8ec", skirt="1c0e08 3f2817 573a20 74502b 95703a")
    HEAD = """
        .....kkkk.........
        ...kkaoaakk.......
        ...kaoaarrk.KK....
        ...kaaarrhkKgIK...
        .KKkkrrhkkkKgIK...
        KIgKkaaaaaaKGgK...
        KIgGaaoaaaarGKk...
        .KGgaooaaaarrrk...
        ..kaaoaaaaraaark..
        ..kaaaaarraffarkk.
        .kraaaafaaffffrfk.
        .kraarxtfeeffeefx.
        .krraxftfyeffyefx.
        ..krrkxtBFfffFBx..
        ..krrrkxtfflffx...
        ...krkrkxtffffx...
        ....k.k..xxxxx....
    """
    BODY = """
        ....xffffx...
        .mNNdDfDfNNm.
        mNOONNfNNNOMm
        mNONvNNNvNNMm
        mMNMuVvbvuMMm
        .mmuVvbvvumm.
        ...uVvbvvu...
        ...uvvbvvu...
        ...uvvvvvu...
        ..zZZZZZZYz..
    """
    INK = FACE | HAIR | HORN | {
        "l": ("lip", 1), "y": ("eye", 2), "B": ("blush", 1),
        "m": ("cloth", 0), "M": ("cloth", 2), "N": ("cloth", 4), "O": ("cloth", 5),
        "u": ("vest", 0), "v": ("vest", 3), "V": ("vest", 4), "b": ("cloth", 3),
        "z": ("skirt", 0), "Z": ("skirt", 2), "Y": ("skirt", 3), "d": ("bead", 3), "D": ("bead", 4),
    }
    MUG = """
        .ppppp..
        pBBBBBp.
        pbBBBbpp
        zWZWZwzi
        zWZWZwzi
        IiiiiiIi
        zWZWZwz.
        zzzzzzz.
    """
    MUG_INK = {
        "p": ("beer", 0), "B": ("beer", 3), "b": ("beer", 2), "z": ("wood", 0), "W": ("wood", 5), "Z": ("wood", 4), "w": ("wood", 3),
        "I": ("metal", 1), "i": ("metal", 4),
    }

    def skirt(self):
        p, x, y = self.pose, self.dx, self.dy
        front, back = max(p.near[0], p.far[0]) * 0.55, min(p.near[0], p.far[0]) * 0.55
        self.f.polygon([(-4 + x, -12 + y), (4 + x, -12 + y), (6 + front, -5), (3, -4), (-4, -4), (-7 + back, -5)], "skirt", 3,
                       shade=lambda px, py: 1 if px < -4 else -1 if (px + py // 4) % 3 == 0 else 0)
        # Fartuch.
        self.f.polygon([(-1 + x, -11 + y), (3 + x, -11 + y), (4 + front * 0.5, -6), (0 + front * 0.3, -6)], "cloth", 3, outline=None)

    def draw(self):
        p, swing = self.pose, self.pose.swing
        # Kufel trzyma dalsza ręka, żeby bliższa nie zasłaniała gorsetu.
        near_hand, far_hand = {
            "windup": ((-3, -12), (-10, -27)),
            "strike": ((-9, -14), (15, -18)),
            "recover": ((-7, -12), (11, -14)),
        }.get(p.name, ((-6 - swing * 0.6, -11), (9 + swing * 0.3, -16)))
        x, y = round(far_hand[0]) + self.dx, round(far_hand[1]) + self.dy
        is_back = p.name == "windup"
        self.tail("horn", 3)
        if is_back:
            self.arm((5, self.shoulder + 1), far_hand, "cloth", "skin", 2.4, tone=2)
            self.f.stamp(grid(self.MUG), x - 6, y - 8, self.MUG_INK, flip=True)
        self.legs("skin", "wood", boot_height=4, width=2.8)
        self.skirt()
        if not is_back:
            self.arm((5, self.shoulder + 1), far_hand, "cloth", "skin", 2.4, tone=3)
        self.body(self.BODY, self.INK)
        self.head(self.HEAD, self.INK, -9, -37)
        if not is_back:
            self.f.stamp(grid(self.MUG), x, y - 5, self.MUG_INK)
            self.f.limb([(x + 1, y), (x + 1, y)], 2.6, "skin", 4)
        self.arm((-6, self.shoulder + 2), near_hand, "cloth", "skin", 2.4)
        self.f.limb([(-6 + self.dx, self.shoulder + 2 + self.dy), (-6 + self.dx, self.shoulder + 3 + self.dy)], 4.2, "cloth", 4)
        if p.name == "strike":  # rozlane piwo
            self.f.line([(12, -30), (18, -29), (23, -26)], "beer", 3)
            self.f.line([(13, -29), (19, -28), (24, -24)], "beer", 2)
            self.f.dots([(26, -28), (28, -24), (25, -21), (29, -19), (21, -32)], "beer", 3)
            self.f.dots([(27, -22), (30, -26)], "bead", 3)


class Fire(Succubus):
    """Magini: ciemna szata z karminem i złotem, dredy z żarzącymi się końcami i płomień w dłoni."""

    palette = ramps(portrait_fire, lip="3e0f1c 74202c", tooth="fff6d8 fff6d8 fff6d8 fff6d8")
    HEAD = """
        ...KKKK......K....
        .KKJJIIK.....KK...
        KJJIIgKK.....KJK..
        KIIgKK......KIJgK.
        KIyGK..kkkkkKIyGK.
        KgIyGKkaaaaKIgyK..
        .KgGgygaoaaagyGk..
        ...KKaaoaaaaaarrk.
        ..kaaoaaraarraark.
        ..kaaaraarrffrark.
        .kaaraarkrfffffrk.
        .kraakrkxtEeffEex.
        kaarkrksxtYyffYyx.
        kraakakkxttfffffx.
        kraakrak.xtffllx..
        bBakbBak..xtffx...
        BLBbBLBk...xxx....
        BLQBBLQB..........
        .BLQ.BLQ..........
        ..B...B...........
    """
    BODY = """
        ....vwttfv....
        ..vVwYtfYwVv..
        .vVVvwYYwvVVv.
        .vVvvwWWWwvvv.
        ..vvYwWYWwYv..
        ...vYwYWYwY...
        ...vYwWYWwY...
        ...vvwWWWwv...
        ...YYYZYYYY...
    """
    INK = FACE | HAIR | HORN | {
        "y": ("burn", 5), "b": ("burn", 2), "B": ("burn", 3), "L": ("burn", 5),
        "v": ("dark", 0), "V": ("dark", 3), "w": ("cloth", 2), "W": ("cloth", 4), "Y": ("gold", 3), "Z": ("gold", 5),
    }
    INK_HEAD = INK | {"Q": ("burn", 6), "Y": ("eye", 2), "E": ("eye", 0), "e": ("eye", 0), "y": ("eye", 3), "g": ("horn", 2)}

    def robe(self):
        p, x, y = self.pose, self.dx, self.dy
        front, back = max(p.near[0], p.far[0]) * 0.55, min(p.near[0], p.far[0]) * 0.6
        for foot, tone in ((p.far, 2), (p.near, 3)):
            self.f.limb([(foot[0], foot[1] - 1.6), (foot[0] + 2.2, foot[1] - 1.6)], 2.0, "dark", tone)
        self.f.polygon([(-4 + x, -13 + y), (4 + x, -13 + y), (6 + front, -2), (2, -1), (-4, -1), (-8 + back, -2)], "dark", 3,
                       shade=lambda px, py: 1 if px < -4 else -1 if (px + (py + 12) // 4) % 4 == 0 else 0)
        self.f.polygon([(-1 + x, -13 + y), (3 + x, -13 + y), (5 + front * 0.6, -2), (0 + front * 0.5, -1)], "cloth", 4, outline=None,
                       shade=lambda px, py: -1 if px > 3 else 0)
        self.f.line([(-2 + x, -13 + y), (-1 + front * 0.5, -2)], "gold", 3)
        self.f.line([(-8 + back, -2), (-4, -1)], "burn", 4)
        self.f.line([(2, -1), (6 + front, -2)], "burn", 4)

    def flame(self, at, size, phase=0):
        """Płomień w trzech warstwach; [size] to wysokość."""
        x, y = at
        side = 1 if phase % 2 else -1
        # Obrys: wysoki język i dwa niższe po bokach; w drugiej fazie w lustrze.
        shape = [(-0.7, 0.15), (-1.0, -0.2), (-0.75, -0.62), (-0.4, -0.4), (-0.1, -1.0), (0.3, -0.62), (0.45, -0.45), (0.85, -0.72), (1.0, -0.2), (0.6, 0.18)]
        for scale, tone in ((1.0, 3), (0.7, 4), (0.4, 6)):
            h, w = size * scale, size * 0.4 * scale
            self.f.polygon([(x + side * px * w, y + py * h) for px, py in shape], "burn", tone, outline=1 if scale == 1.0 else None)

    def draw(self):
        p, swing, i = self.pose, self.pose.swing, 0 if self.pose.name in ("rest", "step", "windup") else 1
        near_hand, far_hand = {
            "windup": ((-10, -26), (11, -26)),
            "strike": ((14, -20), (12, -15)),
            "recover": ((9, -17), (8, -14)),
        }.get(p.name, ((-7 - swing * 0.5, -13), (10 + swing * 0.4, -17)))
        self.tail("skin", 3)
        far = self.arm((5, self.shoulder + 1), far_hand, "dark", "skin", 2.4, tone=2)
        self.robe()
        self.body(self.BODY, self.INK, -7, -21)
        self.head(self.HEAD, self.INK_HEAD, -10, -39)
        near = self.arm((-5, self.shoulder + 1), near_hand, "dark", "skin", 2.8)
        if p.name == "windup":
            self.flame((near[0], near[1] - 3), 13, i)
            self.flame((far[0], far[1] - 3), 10, i + 1)
        elif p.name == "strike":
            self.flame((near[0] + 5, near[1] + 1), 13, i)
            self.f.dots([(26, -30), (30, -24), (31, -18), (27, -14), (22, -33)], "burn", 5)
            self.f.dots([(29, -28), (32, -21)], "burn", 6)
        else:
            self.flame((far[0] + 1, far[1] - 2), 10 if i else 9, i)


CHARACTERS = {
    "succubus_mother": Mother,
    "succubus_hunter": Hunter,
    "succubus_frost": Frost,
    "succubus_tavern": Tavern,
    "succubus_fire": Fire,
    "succubus_brawler": Brawler,
}
