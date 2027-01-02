"""Modele pięciu Lodowych. Barwy pochodzą z palet portretów w tools/cards, więc model i karta to ta sama postać."""

import math

from fighter import Fighter, palette
from sprite import joint

import portrait_elemental
import portrait_goblin_eskimo
import portrait_king
import portrait_witch
import portrait_wolf


class GoblinEskimo(Fighter):
    """Mały goblin w puchatym kapturze, z goglami na czole i mosiężnym piecykiem na plecach."""

    palette = palette(portrait_goblin_eskimo, "nose", "fur", "leather", "brass", "steel", "flame",
                      goblin="12280e 24501c 3c7424 5a9a30 82bc42 aed862 d8f090", coat="32200f 5c3e24 84603a aa8250 c8a26c e0c08c",
                      patch="282216 4c4430 6e6448 8f8662 b0a684", glass="2c3440 54707c 9cc4cc e8fcfc", ink="140c08 ffb020 fff4d0", fire="a82410 ec5414 ff8c20 ffc038 fff0a0")
    glow = ("fire",)
    size = (88, 58)
    pivot = (44, 51)
    shadow = (20, 7)
    hip = -8.5
    thigh = 3.8
    shin = 3.5
    stride = 0.8
    FACE = """
        kkkffkkk
        tiyffiyf
        ttffffff
        tffffffs
        ttffffff
        kwkwkwks
        .wwwwwf.
    """
    INK = {"s": ("goblin", 3), "t": ("goblin", 4), "f": ("goblin", 5), "k": ("goblin", 0), "i": ("ink", 0), "y": ("ink", 1), "w": ("ink", 2)}

    def draw(self):
        s, p, i = self.s, self.pose, self.pose.i
        recoil = self.by_pose(0, windup=-2, strike=-1, follow=-2, recover=0)
        gx, gy = self.by_pose((6 + p.swing * 0.5, -11), windup=(3, -12), strike=(8, -13), follow=(6, -13.6), recover=(6, -11.6))
        aim = self.by_pose(8 + p.swing * 2, windup=-14, strike=-3, follow=-12, recover=4)
        with self.body():
            self.stove(p)
            s.tube([(-8, -9, 2.0), (-4, -6, 1.8), (gx - 3, gy + 1, 1.8)], "leather", (2, 3, 4))
            self.arm((4, -14), (gx + 4, gy + 0.6), 2.8, ("coat", (2, 3)), ("coat", (2, 3)), bones=(4, 4), fist=("patch", (2, 3), 1.9))
        self.leg(p.far, 2, 3.2, "coat", (1, 2), "leather", (1, 2), boot_height=3, toe=2.2, boot_width=3)
        self.leg(p.near, -2, 3.4, "coat", (2, 3), "leather", (2, 3, 4), boot_height=3, toe=2.2, boot_width=3.2)
        with self.body():
            s.blob("-4.6 -15, 0 -17, 5 -15, 6.4 -9, 6 -5.4, 0 -4.6, -6 -5.4, -6.4 -9", "coat", (2, 3, 4))
            s.tube("-5.6 -5.6 2.4, 0 -4.8 2.4, 5.8 -5.6 2.4", "fur", (3, 4), edge=1)
            s.line("-3.4 -15, 3.4 -8", "leather", 3)
            s.line("-3.4 -14, 2.4 -8", "leather", 2)
            s.poly("0 -9.8!, 3.4 -9.8!, 3.4 -7!, 0 -7!", "patch", (3,))
        with self.head(1 if recoil < -1 else 0):
            self.hood(p)
        with self.body():
            with s.move(gx, gy, turn=aim):
                s.tube("-4 0.4 2.8, 3 0 2.8", "brass", (2, 3, 4))
                s.tube("3 0 2.0, 8 0 2.0", "steel", (2, 3, 4))
                s.poly("7.4 -1.6!, 10 -2.6!, 10 2.6!, 7.4 1.6!", "brass", (3, 4))
                s.line("-0.4 -1.6, -0.4 1.4", "brass", 5)
                muzzle = s.at(10.5, 0)
            self.arm((-4, -13.6), (gx - 1.4, gy + 1), 3.2, ("coat", (2, 3, 4)), ("coat", (2, 3, 4)), bones=(4, 4))
            s.ball(gx - 2.4, gy + 0.6, 1.6, 2.0, "fur", (3, 4), edge=1)
            s.ball(gx - 0.2, gy + 1, 2.0, 1.9, "patch", (2, 3, 4))
        x, y = muzzle
        if p.name == "strike":
            s.flame(x - 1, y, 11, 16, "fire", (0, 1, 2), 0.2, turn=88)
            self.flash(x + 3, y, 7.5, "fire", (1, 2, 3), rays=5)
            s.ball(x + 3, y, 2.4, 2.4, "fire", 4, edge=None)
            s.dots([(x + 12, y - 6), (x + 14, y + 4), (x + 8, y - 9), (x + 8, y + 7)], "fire", 3)
        elif p.name == "follow":
            s.flame(x + 1, y + 2, 6, 7, "fire", (0, 1, 2, 3), 0.7)
            s.dots([(x + 8, y - 5), (x + 10, y), (x + 5, y - 9)], "fire", 2)
        else:
            s.dots([(x + 0.6, y - 0.5), (x + 0.6, y + 0.5)], "fire", 3 if i % 2 else 2)

    def stove(self, p):
        """Mosiężny piecyk: zbiornik z okienkiem, zwój rozżarzonej rurki i płomyk w kominie."""
        s = self.s
        s.tube("-12.6 -28 2.4, -11.6 -20 2.4", "steel", (2, 3, 4))
        s.poly("-15.4 -29!, -10 -29!, -10.6 -26.6!, -14.8 -26.6!", "brass", (3, 4))
        s.blob("-14 -19, -9.6 -21, -5 -19, -4.6 -12, -5 -6, -9.6 -4.6, -14 -6, -14.6 -12", "brass", (2, 3, 4), puff=5)
        for y in (-17, -8):
            s.line([(-14.4, y), (-9.6, y + 0.8), (-5, y)], "brass", 5)
            s.line([(-14.4, y + 1), (-9.6, y + 1.8), (-5, y + 1)], "brass", 1)
        s.ball(-11.4, -12, 1.9, 1.9, "fire", (1, 2), edge=None)
        s.dots("-12 -13", "fire", 3)
        flick = p.i % 2
        s.flame(-12.7, -29, 6.6, 9 + flick * 1.5 + (3 if p.name == "windup" else 0), "fire", (0, 1, 2, 3), (0.5, -0.4, -0.6, 0.4)[p.i])
        s.dots([(-12 + (2, -2, 1, -1)[p.i], -41 + flick)], "fire", 3)

    def hood(self, p):
        s, w = self.s, p.sway * 0.6
        s.blob("-7 -13, -10 -19, -9.6 -27, -5 -32.6, 1 -33, 4 -28, 2 -15", "coat", (2, 3, 4), puff=5)
        # Uszy wystają na boki zza futra.
        s.blob(f"8 -22!, 13 -25.4, {18 + w} -29!, 16.6 -22.6, 10 -17!", "goblin", (2, 3, 4))
        s.line(f"10.4 -20.6, {15.6 + w * 0.5} -25.6", "goblin", 2)
        s.blob(f"-5 -22!, -11 -25.6, {-16.4 - w} -27.6!, -14.4 -21.6, -7 -17!", "goblin", (3, 4, 5))
        s.line(f"-8.6 -20.4, {-14 - w * 0.5} -24.6", "goblin", 2)
        # Puchata obręcz: falisty brzeg zamiast gładkiej elipsy.
        ring = []
        for k in range(22):
            a, r = math.tau * k / 22, 1.0 if k % 2 else 0.9
            ring.append((1.4 + math.cos(a) * 10 * r, -20.6 + math.sin(a) * 10.6 * r))
        s.blob(ring, "fur", (3, 4, 5), puff=4)
        s.blob("-5 -20, -4.4 -25, -1 -28, 4 -28, 7.4 -25, 8 -19.6, 6 -14.6, 2 -13, -2.6 -15", "leather", (2,), edge=2)
        s.blob("-4 -20, -3.4 -24, 0 -26, 4 -26, 6.6 -24, 7.2 -19.4, 5.4 -15, 2 -13.6, -1.8 -15.4", "goblin", (4, 5), edge=None)
        s.stamp(self.FACE, -2, -22, self.INK)
        s.blob("3.4 -18.4, 5.6 -19, 8.6 -16.6, 7 -15.6, 3.6 -16", "nose", (3, 4), puff=2)
        # Gogle na czole.
        s.tube("-4.6 -24.6 2.0, 1.6 -26 2.0, 7.4 -24.6 2.0", "leather", (3,), edge=1)
        for x in (-1.4, 4.6):
            s.ball(x, -25.4, 2.5, 2.4, "brass", (3, 4))
            s.ball(x, -25.4, 1.5, 1.4, "glass", (1, 2), edge=None)
            s.dots([(x - 1, -26.4)], "glass", 3)


class Witch(Fighter):
    """Stara, zgarbiona wiedźma: wielki nos, siwe strąki, kapelusz z soplami i krzywy kostur z kryształem."""

    palette = palette(portrait_witch, "wood", "hair", "band", "ice",
                      skin="3c2028 6c404c 9c6c6c c89888 e4bca4 f6dcc8 fff0e4", hat="14142a 262a46 3c4266 565e86 7680a8 9ca6ca",
                      robe="141430 26264c 3a3a68 545488 7676a8", fur="2a1810 52382a 7a5c42 a08058 c4a47a e2c8a0",
                      scarf="22142e 402a54 62447c 8662a0", ink="140a18 48b4ec ffffff", magic="2890b8 6cdcf0 c4fafc ffffff")
    glow = ("magic",)
    size = (88, 64)
    pivot = (44, 57)
    shadow = (22, 7)
    hip = -11
    stride = 0.6
    FACE = """
        .hhtffhh.
        ttkktfkk.
        tskiffik.
        tttfffff.
        ststfff..
        .tskkks..
        ..tfff...
    """
    INK = {"s": ("skin", 2), "t": ("skin", 3), "f": ("skin", 4), "k": ("ink", 0), "i": ("ink", 1), "h": ("hair", 5)}

    def draw(self):
        s, p = self.s, self.pose
        hand, lean = self.by_pose(
            ((14 + p.swing * 0.6, -17), 3 + p.swing * 1.5),
            inhale=((14, -17.6), 3), windup=((12, -24), -4), strike=((17, -19), 24), follow=((16, -18), 14), recover=((14, -17), 6),
        )
        near = self.by_pose((5 - p.swing * 2, -12), windup=(-3, -25), strike=(12, -13), follow=(10, -13), recover=(6, -12))
        for foot in (p.far, p.near):
            s.tube([(foot.x * 0.6, -foot.lift - 1.1, 2.3), (foot.x * 0.6 + 3, -foot.lift - 1, 1.8)], "wood", (2, 3))
        mask, point = self.gown(-13, 5.4, 8.2, "robe", (2, 3, 4), folds=(0.2, 0.45, 0.75))
        for u in (0.05, 0.22, 0.38, 0.55, 0.72, 0.9):  # oszroniony rąbek
            x, y = point(u, 1)
            s.dots([(x, y - 0.6), (x + 1, y - 0.6)], "ice", 4)
        with self.body():
            # Garb: plecy wyżej od głowy, kark wysunięty do przodu.
            s.blob("-5.6 -11.6, -8.6 -16, -8.8 -22, -5 -26.4, 1 -26.6, 5 -22, 5.4 -16, 5 -11.6", "robe", (2, 3, 4), puff=5)
            s.blob("-9 -17!, -10 -22, -6.4 -27.4, 0 -28.4, 5 -24.4, 5.4 -19.4!, 3.6 -20.4, 2.6 -17!, 0.6 -19, -1.4 -15.6!, -3.4 -18, -5.6 -14.8!, -7 -17.4", "fur", (2, 3, 4), puff=4)
            self.arm((5, -20), hand, 2.8, ("robe", (1, 2)), ("robe", (1, 2, 3)), fist=("skin", (3, 4), 1.8), bones=(5.6, 5.6))
            top = s.at(*hand)
        self.staff(top, lean)
        with self.head():
            self.face(p)
        with self.body():
            self.arm((-3, -20), near, 3.2, ("robe", (2, 3, 4)), ("robe", (2, 3, 4)), fist=("skin", (4, 5), 1.9), bones=(5.4, 5.4))
            s.ball(*hand, 1.9, 1.7, "skin", (4, 5))
            s.dots("3 -17, 3 -16", "ice", 4)

    def staff(self, hand, lean):
        s, name = self.s, self.pose.name
        with s.move(*hand, turn=lean):
            foot = max(-hand[1] / math.cos(math.radians(lean)) - 0.5, 4) if name not in ("strike", "windup") else 13
            s.tube([(-1, foot, 1.7), (0.8, foot * 0.55, 1.9), (-0.4, 0, 2.0), (0.9, -8, 2.0), (-0.2, -14, 2.2)], "wood", (3, 4, 5))
            s.tube("-0.2 -13 1.8, -3.4 -16.4 1.6, -3 -20.6 1.0", "wood", (3, 4))
            s.tube("-0.2 -13 1.8, 3 -16 1.6, 3.2 -20.6 1.0", "wood", (2, 3))
            self.facets([(0, -25.4), (2.4, -20.4), (1.6, -15.6), (-1.4, -15.6), (-2.4, -20.4)], "ice", (1, 2, 3, 4, 5))
            s.line("-0.6 -23, -1 -18", "ice", 5)
            x, y = s.at(0, -20)
        i = self.pose.i
        if name == "windup":
            self.flash(x, y, 7, "magic", (0, 1, 3), turn=20)
        elif name == "strike":
            self.flash(x + 3, y + 1, 12, "magic", (0, 1, 2), rays=4, turn=8)
            s.ball(x + 3, y + 1, 3.0, 3.0, "magic", 3, edge=None)
            s.dots([(x + 13, y - 7), (x + 11, y + 9), (x - 3, y - 11), (x + 15, y + 3)], "magic", 2)
        elif name == "follow":
            self.flash(x + 2, y, 6, "magic", (0, 2), turn=45)
            s.dots([(x + 10, y - 5), (x + 11, y + 5), (x + 4, y - 9)], "magic", 1)
        else:
            s.dots([(x + (5, -5, 4, -4)[i], y - 4 + i), (x + (-3, 4, -5, 5)[i], y - 8 + i)], "magic", 2)

    def face(self, p):
        s, w = self.s, p.sway
        s.blob(f"-1 -30, 4 -30, 5 -22, 2.6 -18, {1 - w * 0.5} -12!, {-1.4 - w} -15, {-3.6 - w} -11.6!, -4 -18, -3.4 -25", "hair", (2, 3, 4), puff=3)
        s.blob("0.4 -25, 2 -29, 7 -29.4, 9.6 -26, 9 -21.6, 7.4 -18.6, 4.4 -18.4, 1.4 -21", "skin", (3, 4, 5))
        s.stamp(self.FACE, 2, -27, self.INK)
        s.blob("8 -26, 10.6 -24.6, 12.8 -21.4!, 10.6 -20.8, 8 -22", "skin", (3, 4, 5), puff=2)
        s.dots("11 -22", "skin", 2)
        s.tube(f"1.4 -26 2.4, 0.8 -20 2.4, {1.4 - w * 0.6} -13.4 1.0", "hair", (3, 4, 5))
        s.tube(f"9.6 -27 1.4, 10 -29 1.4", "hair", (4,), edge=None)
        # Kapelusz: szerokie rondo i czub złamany do tyłu.
        s.blob(f"-1.4 -31, 0.4 -36, 0 -40, {-4 - w} -43.6, {-9 - w} -43!, {-6 - w * 0.5} -40.4, -4.6 -36, -4.2 -31.6", "hat", (1, 2), puff=3)
        s.blob(f"-3 -30, -2 -36, {-3.4 - w * 0.3} -40.4, {-8 - w} -42.6!, {-3.6 - w * 0.6} -44.4, 2.4 -42.4, 6.4 -37, 9 -31", "hat", (2, 3, 4), puff=4)
        s.tube("-3 -31.6 2.4, 3 -32.8 2.4, 9 -32 2.4", "band", (3, 4), edge=1)
        s.blob("-8 -28.6!, -3 -31.4, 4 -32, 11 -31, 16.4 -28.2!, 10 -28.2, 4 -28.6, -2 -28", "hat", (2, 3, 4), puff=2)
        s.poly("-1 -41!, 2 -41.4!, 5 -37!, 2 -37.6!", "ice", (5,), edge=None)
        self.icicles([(-6, -28, 3), (-3, -27.6, 4), (11, -28, 3), (14, -28, 4)])


class Wolf(Fighter):
    """Biała bestia na czterech łapach: grzebień z lodu na karku, jarzące się oczy i sople u rozwartej paszczy."""

    palette = palette(portrait_wolf, "ice", "mouth", "tooth", "eye",
                      fur="2a3a5c 5c76a0 8ca6c8 b4c8de d6e4f0 eef5fb ffffff", shade="223050 40588a 6480ac 88a4c8 a8c0dc c4d6ea",
                      dark="0c1020 1e2438 3a4660", ink="0a1228 28b4ff e0ffff", smear="5cc0e8 b8f0fc ffffff")
    glow = ("smear",)
    size = (112, 64)
    pivot = (56, 57)
    shadow = (44, 9)
    # Łapy w biegu: (przednia bliższa, przednia dalsza, tylna bliższa, tylna dalsza) jako (x, wysokość), potem wysokość grzbietu i pochylenie.
    RUN = [
        ((7, 0), (11, 1), (-7, 1), (-3, 0), 0, 3),
        ((18, 5), (21, 3), (-20, 0), (-17, 0), -2, -5),
        ((20, 0), (16, 0), (-23, 5), (-20, 6), -1, 3),
        ((10, 0), (5, 2), (-12, 5), (-8, 4), 1, 6),
    ]

    def draw(self):
        s, p = self.s, self.pose
        rest = ((9, 0), (13, 0), (-12, 0), (-8, 0))
        *paws, lift, tilt = {
            "rest": (*rest, 0, 0), "inhale": (*rest, 0, 0), "hold": (*rest, 1, 0), "exhale": (*rest, 1, 0),
            "windup": ((6, 0), (10, 0), (-14, 0), (-10, 0), 3, -5), "strike": ((20, 6), (23, 9), (-17, 0), (-13, 0), -2, -12),
            "follow": ((18, 0), (21, 0), (-16, 0), (-12, 0), 1, 5), "recover": ((11, 0), (15, 0), (-13, 0), (-9, 0), 1, 0),
        }.get(p.name) or self.RUN[p.i]
        shift = self.by_pose(0, windup=-4, strike=4, follow=3, recover=1)
        front, front_far, hind, hind_far = paws
        frame = s.move(shift, lift, tilt, (-6, -16))
        with frame:
            self.tail_fur(p)
            hips = [s.at(-9, -17), s.at(-7, -17), s.at(8, -15), s.at(10, -15)]
        self.hind_leg(hips[1], hind_far, "shade", (2, 3))
        self.fore_leg(hips[3], front_far, "shade", (2, 3))
        with s.move(shift, lift, tilt, (-6, -16)):
            # Tułów: wysoka kłąb, głęboka klatka i podkasany brzuch.
            body = s.blob("-15 -19, -12 -25, -5 -26, 3 -28.6, 10 -28, 13 -22, 12 -14, 7 -10.4, 1 -11, -5 -13.4, -11 -12, -15 -14.6", "fur", (2, 3, 4, 5), puff=7, slope=0.25)
            for line in ("-8 -22, -11 -18", "-3 -20, -6 -15", "2 -17, 0 -12.4"):
                s.crease(line, -1, body)
        self.hind_leg(hips[0], hind, "fur", (3, 4, 5))
        self.fore_leg(hips[2], front, "fur", (3, 4, 5))
        with s.move(shift, lift, tilt, (-6, -16)):
            s.blob("5 -28, 11 -31, 17 -28, 17.4 -21, 14.4 -16.4!, 13 -18, 11.6 -12.4!, 9 -15, 6.4 -11.4!, 5.4 -16, 2 -15!, 3.4 -20, 0.6 -22!", "fur", (3, 4, 5), puff=5)
            for line in ("6 -24, 5 -18", "9.4 -22, 9 -15.6", "13 -22, 12.4 -17"):
                s.crease(line, -1)
            # Grzebień z lodowych odłamków wzdłuż karku.
            for x, y, h, d in ((-9, -24.6, 5, -2.4), (-4, -26, 7, -3), (1, -28, 8.6, -3.4), (6, -29.6, 9, -3.4)):
                self.facets([(x - 1.8, y + 0.6), (x + d, y - h), (x + 2, y)], "ice", (2, 3, 4, 5))
            neck = s.at(15, -26)
        self.skull(neck, p)

    def tail_fur(self, p):
        wag = self.by_pose(p.sway * 3.4, windup=-4, strike=3)
        self.s.blob(f"-12 -22, -17 -25 , {-22 - abs(wag) * 0.3} {-27 - wag}, {-28} {-26 - wag * 1.4}!, -26 {-20 - wag}, -19 -16.6, -13 -16", "fur", (3, 4, 5), puff=4)
        self.s.dots(f"{-27} {-26 - wag * 1.4}", "ice", 4)

    def fore_leg(self, top, paw, ramp, tones):
        s, (x, lift) = self.s, paw
        ankle = (x - 0.6, -lift - 2.6)
        elbow = joint(top, ankle, 7, 7.6, 1)
        s.tube([(*top, 6.4), (*elbow, 4.4), (*ankle, 3.4)], ramp, tones)
        s.tube([(x - 0.8, -lift - 1.7, 3.6), (x + 2.4, -lift - 1.4, 3.0)], ramp, tones, edge=None)
        s.dots([(x + 3, -lift - 1), (x + 1, -lift - 1)], "dark", 2)

    def hind_leg(self, top, paw, ramp, tones):
        s, (x, lift) = self.s, paw
        hock = (x - 2.4, -lift - 6.6)
        knee = joint(top, hock, 7.4, 7.0, -1)
        s.tube([(x - 1.6, -lift - 1.8, 3.2), (*hock, 3.2), (*knee, 5)], ramp, tones)
        s.tube([(*top, 9), (*knee, 5.4)], ramp, tones, edge=None)
        s.tube([(x - 1.2, -lift - 1.7, 3.4), (x + 2, -lift - 1.4, 2.8)], ramp, tones, edge=None)
        s.dots([(x + 2.6, -lift - 1), (x + 0.6, -lift - 1)], "dark", 2)

    def skull(self, neck, p):
        s = self.s
        drop = self.by_pose(0, rest=0, inhale=-0.6, windup=2, strike=1, follow=2)
        gape = self.by_pose(2.6, windup=1.4, strike=5, follow=0.6, recover=2, contact=2, **{"pass": 3})
        x, y = round(neck[0] + self.by_pose(0, windup=-2, strike=3, follow=2)), round(neck[1] + drop)
        with s.move(x, y):
            s.blob("1 -6!, 2.4 -12.6!, 6 -7!", "shade", (2, 3))
            # Rozwarta paszcza: dolna szczęka, ciemne gardło i kły.
            s.blob(f"2 2, 7 3, 12 {4 + gape * 0.8}, 12.6 {5.8 + gape}, 8 {6.4 + gape}, 2 6", "dark", (1, 2), puff=2)
            s.poly(f"4 1!, 13 1!, 12 {4.4 + gape}!, 6 {3.6 + gape * 0.6}!", "mouth", (2,), edge=None)
            s.line(f"7 {3.4 + gape * 0.7}, 10.6 {4 + gape * 0.9}", "mouth", 3)
            s.dots(f"11 {3.2 + gape}, 11 {4 + gape}, 8 {3.4 + gape * 0.8}", "tooth", 3)
            s.blob("-5 1, -5.6 -4, -2.4 -8, 2 -9, 6 -7.4, 9 -4, 14 -2.4, 15.4 0, 13.6 2, 8 2.4, 5 5!, 2.4 4.4, 1 8!, -1.6 5, -4 7.4!, -4.4 4", "fur", (3, 4, 5), puff=4)
            s.blob("-4 -5!, -3.4 -13!, 1.4 -7.6!", "fur", (3, 4, 5), puff=2)
            s.line("-2.4 -10, -1.4 -7.4", "shade", 2)
            s.ball(14.4, -1.2, 1.7, 1.5, "dark", (1, 2))
            s.dots("13.4 -2.4", "fur", 6)
            s.line("7 2.4, 12 2.2", "dark", 1)
            for tx, length in ((12, 2), (9.6, 1), (7, 1.6)):
                s.line([(tx, 2.4), (tx, 2.4 + length)], "tooth", 3)
            # Gniewna brew i jarzące się oko.
            s.line("2.4 -4.6, 6.6 -2.8", "ink", 0)
            s.dots("4 -3, 6 -2", "ink", 1)
            s.dots("5 -3", "ink", 2)
            s.dots("5 -2, 4 -2", "ink", 1)
            s.crease("7 -5.4, 10.6 -2.8", -1)
            self.icicles([(3, 5.4, 3), (5, 5.4, 4.4), (7.4, 6.6 + gape, 2.6), (10, 6.6 + gape, 3.6)])
            mx, my = s.at(15, 3)
        if p.name == "strike":
            s.arc(mx - 15, my - 2, 21, -72, 34, 5, "smear", (0, 1, 2))
            s.dots([(mx + 9, my - 12), (mx + 11, my + 2), (mx + 7, my + 12)], "smear", 2)
        elif p.name == "follow":
            s.arc(mx - 15, my - 2, 20, -24, 44, 2.2, "smear", (0, 1))
            s.dots([(mx + 7, my - 8), (mx + 9, my + 3)], "smear", 1)


class Elemental(Fighter):
    """Chodzący lodowiec: barki jak głazy pod śniegiem, pięści do ziemi i paszcza z sopli."""

    palette = palette(portrait_elemental, "void", "tooth", "eye",
                      ice="123060 24588c 3c84b4 5cacd4 88d0ea bcecf8 f4ffff", deep="10244c 1c4070 2e6494 4688b4 68a8cc 94cce2",
                      snow="5878a4 94b2d0 bcd2e6 dcebf5 f4faff ffffff", smear="5cc0e8 b8f0fc ffffff")
    glow = ("smear",)
    size = (112, 72)
    pivot = (56, 65)
    shadow = (40, 10)

    def draw(self):
        s, p = self.s, self.pose
        sway = {"contact": (2, -2)[p.i // 2], "pass": 0}.get(p.name, 0)
        near, far = self.by_pose(
            ((-17 + p.swing * 4, -6 - max(p.swing, 0) * 2.5), (17 - p.swing * 4, -7 - max(-p.swing, 0) * 2.5)),
            inhale=((-17, -6.4), (17, -7.4)), hold=((-17, -5.4), (17, -6.4)), exhale=((-17, -5.4), (17, -6.4)),
            windup=((-14, -42), (10, -45)), strike=((17, -11), (25, -12)), follow=((17, -10), (25, -11)), recover=((-6, -9), (19, -10)),
        )
        dx, dy = self.by_pose(sway * 0.5, windup=-3, strike=6, follow=5, recover=1), p.bob + self.by_pose(0, windup=-2, strike=4, follow=4, recover=1)
        # Nogi: krótkie słupy lodu.
        for foot, x, tones, ramp in ((p.far, 6, (1, 2, 3, 4), "deep"), (p.near, -6, (1, 2, 3, 4, 5), "ice")):
            fx, fy = x + foot.x * 0.5, -foot.lift * 1.2
            self.facets([(fx - 5, fy), (fx - 5.4, fy - 7), (fx - 3, fy - 13), (fx + 3.4, fy - 13), (fx + 5.4, fy - 6), (fx + 5.6, fy)], ramp, tones, (fx - 1, fy - 7))
        raised = p.name == "windup"
        with s.move(dx, dy):
            if raised:
                self.limb((12, -31), far, "deep", (1, 2, 3, 4), 1)
            self.shoulder(13, -32, 9, "deep", (1, 2, 3, 4, 5), 1)
            # Tors: dwie bryły piersi i brzuch z mniejszych odłamków.
            self.facets("-9 -12, -11 -18, -7 -23, 7 -23, 11 -18, 9 -11", "deep", (1, 2, 3, 4), (0, -16))
            self.facets("-13 -24, -14 -32, -6 -37, 1 -35, 1 -22, -6 -20", "ice", (2, 3, 4, 5), (-7, -29))
            self.facets("1 -22, 1 -35, 8 -37, 14 -32, 13 -24, 7 -20", "ice", (1, 2, 3, 4), (6, -28))
            s.line("-3 -20, -4 -13", "deep", 1)
            s.line("4 -20, 5 -13", "deep", 1)
            self.icicles([(-5, -20, 4), (-1, -21.4, 5), (4, -20.6, 4), (8, -20.6, 3)])
            self.shoulder(-14, -32, 10, "ice", (1, 2, 3, 4, 5, 6), -1)
            if not raised:
                self.limb((15, -28), far, "deep", (1, 2, 3, 4, 5), 1)
            self.face()
            self.limb((-15, -28), near, "ice", (1, 2, 3, 4, 5), -1)
        if p.name == "strike":
            s.arc(4, -22, 29, -84, 24, 7, "smear", (0, 1, 2), squash=0.95)
            for x, h, d in ((33, 13, 3), (37, 9, 5), (26, 8, -1), (41, 5, 5)):
                self.facets([(x - 2.6, 0.5), (x + d, -h), (x + 2.6, 0.5)], "ice", (2, 3, 4, 5, 6))
        elif p.name == "follow":
            s.arc(4, -22, 28, -20, 26, 2.4, "smear", (0, 1), squash=0.95)
            for x, h, d in ((33, 7, 3), (37, 5, 4), (27, 4, -1)):
                self.facets([(x - 2.4, 0.5), (x + d, -h), (x + 2.4, 0.5)], "ice", (2, 3, 4, 5, 6))
            s.dots("38 -14, 42 -9, 30 -15", "smear", 2)

    def shoulder(self, x, y, size, ramp, tones, side):
        r = size
        self.facets([(x - r, y + 2), (x - r * 0.8, y - r * 0.6), (x - r * 0.1, y - r * 0.95), (x + r * 0.8, y - r * 0.55), (x + r, y + 2), (x + r * 0.5, y + r * 0.7), (x - r * 0.5, y + r * 0.7)], ramp, tones, (x - 1, y - 0.5))
        for px, h in ((x + side * r * 0.75, 6), (x + side * r * 0.1, 5)):
            self.facets([(px - 2.4, y - r * 0.5), (px + side * 2, y - r * 0.6 - h), (px + 2.4, y - r * 0.5)], ramp, tones)
        self.s.blob(f"{x - r * 0.95} {y - 1}!, {x - r * 0.8} {y - r * 0.7}, {x} {y - r * 1.05}, {x + r * 0.8} {y - r * 0.65}, {x + r * 0.95} {y - 1.6}!, {x + r * 0.45} {y - r * 0.3}, {x - 1} {y - r * 0.15}, {x - r * 0.5} {y - r * 0.35}", "snow", (3, 4, 5), puff=3)
        self.icicles([(x - r * 0.6, y + 1, 5), (x + r * 0.5, y + 1.4, 4)])

    def limb(self, top, hand, ramp, tones, side):
        mx, my = joint(top, hand, 10, 11, -side if hand[1] > -30 else side)
        self.facets([(mx - 4.4, my - 4), (mx + 3.6, my - 4.6), (mx + 5, my + 2), (mx + 2, my + 5), (mx - 4, my + 4)], ramp, tones)
        x, y = hand
        self.facets([(x - 7, y + 2), (x - 6.4, y - 4), (x - 1, y - 7.4), (x + 5, y - 5.6), (x + 7.4, y), (x + 5, y + 5), (x - 3, y + 5.8)], ramp, tones, (x - 1, y - 1))
        for k in (-3, 0.6, 4):
            self.s.line([(x + k, y + 1.4), (x + k + 0.4, y + 4.6)], ramp, 1)

    def face(self):
        s = self.s
        gape = self.by_pose(1, inhale=2, hold=2, windup=3, strike=4, follow=3)
        # Korona z odłamków, czoło i rozwarta paszcza.
        for x, h, d in ((-5, 6, -2), (0, 9, -0.6), (5, 7, 1.4), (8.6, 4, 2)):
            self.facets([(x - 2.8, -42), (x + d, -44 - h), (x + 2.8, -42)], "ice", (2, 3, 4, 5, 6))
        self.facets([(-7, -36), (-7.4, -42), (-3, -46), (5, -46), (10, -42), (10, -35), (7.6, -26 + gape), (-4, -26 + gape)], "ice", (2, 3, 4, 5), (1, -41))
        s.poly([(-5.6, -35.6), (9.4, -35.6), (7.6, -28 + gape), (-3.6, -28 + gape)], "void", (1,), edge=None)
        # Sople w szczękach: szersze u nasady, na przemian dłuższe i krótsze.
        for k, x in enumerate((-4, -1, 2, 5, 8)):
            s.dots([(x - 1, -35.5), (x, -35.5), (x, -34.5)] + ([(x, -33.5)] if k % 2 == 0 else []), "tooth", 4)
        for k, x in enumerate((-2, 1, 4, 7)):
            y = -28.5 + gape
            s.dots([(x - 1, y), (x, y), (x, y - 1)] + ([(x, y - 2)] if k % 2 and gape else []), "tooth", 3)
        for x, tilt in ((-3.6, 1), (4, -1)):
            s.line([(x - 1.6, -40 - tilt), (x + 3, -40 + tilt)], "ice", 0)
            s.line([(x - 1, -38.6 - tilt * 0.4), (x + 2.6, -38.6 + tilt * 0.4)], "eye", 3)
            s.line([(x - 0.4, -37.6), (x + 1.8, -37.6)], "eye", 2)
            s.dots([(x + 0.8, -38.6), (x + 1.8, -38.6)], "eye", 4)


class King(Fighter):
    """Nieumarły władca: lodowa korona, czaszka z błękitnym spojrzeniem, futro, podarty płaszcz i runiczny miecz."""

    palette = palette(portrait_king, "ice", "leather", "rune",
                      crown="0c3c78 1c74bc 40b0e8 84e0f8 c4f8ff ffffff", steel="181e2c 30394c 505c72 78869c a4b2c4 ced8e4 f4f8fc",
                      bone="242a34 5c666e 929ea4 c0cace e4eae6 ffffff", fur="34343e 6a6a72 9a9a9c c4c0b8 e4e0d4 ffffff",
                      cape="1a1434 30285c 4c4088 6e5eae 9484cc", ink="040c1c 28a8ff d8ffff", smear="3ca4e4 9ce8fc ffffff")
    glow = ("smear",)
    size = (124, 92)
    zoom = 0.9
    pivot = (62, 82)
    shadow = (30, 9)
    hip = -20
    thigh = 9.2
    shin = 9
    FACE = """
        .tffffft.
        fkkkffkkk
        fkykffkyk
        fkkffffkk
        ffffkkfft
        .ffffffft
        .kfkfkfk.
        .fkfkfkf.
    """
    INK = {"t": ("bone", 2), "f": ("bone", 4), "k": ("ink", 0), "y": ("ink", 1)}

    def draw(self):
        s, p = self.s, self.pose
        w = p.sway * 2
        walking = p.clip == "walk"
        # Miecz jest wbity w ziemię, więc przy oddechu rusza się ciało, a nie klinga.
        grip, angle = self.by_pose(((8.6, -27 - p.bob), 90), windup=((-5, -44), -158), strike=((14, -26), 2), follow=((13, -24), 12), recover=((9, -27), 50))
        if walking:
            grip, angle = (8, -24 + p.swing * 0.6), -139 + p.swing * 2
        back = walking or p.name == "windup"
        far_hand = self.by_pose((grip[0] + 1.6, grip[1] - 2), windup=(0, -43), strike=(12, -27), follow=(11, -24))
        if walking:
            far_hand = (9 + p.swing * 3, -22 - p.swing)
        with self.body():
            # Podarty płaszcz spływa za plecami do ziemi.
            s.blob(f"-7 -37, 6 -37, 9 -20, {9 - w * 0.5} -5!, {5 - w} -8, {2 - w} -2!, {-2 - w * 1.4} -6, {-6 - w * 1.8} -1.6!, {-9 - w * 1.8} -6, {-14 - w * 2.2} -3!, {-12 - w} -18, -10 -30", "cape", (1, 2, 3, 4), puff=7)
            for x0, x1 in ((-7, -10), (-3, -4), (5, 5)):
                s.crease([(x0, -30), (x1 - w, -8)], -1)
            hold = s.at(*grip)
            if p.name == "windup":
                self.sword(hold, angle)
            self.arm((7, -33), far_hand, 4.0, ("steel", (2, 3, 4)), ("steel", (1, 2, 3)), bones=(7, 7.4), fist=("steel", (2, 3, 4), 2.3))
        for foot, x, width, tones in ((p.far, 3.4, 5.2, (1, 2, 3)), (p.near, -3, 5.6, (2, 3, 4, 5))):
            self.leg(foot, x, width, "steel", tones, "steel", tones, boot_height=6, toe=3.6, sole=3.2, boot_width=5)
            hip = (x, self.hip + p.bob)
            knee = joint(hip, (foot.x, -foot.lift - 3), self.thigh, self.shin, -1)
            s.ball(knee[0] + 0.6, knee[1], 2.6, 2.6, "steel", tones[-3:])
        with self.body():
            s.blob("-8 -36, 0 -38, 8 -36, 7.4 -28, 5.4 -19, -5.4 -19, -7 -28", "steel", (2, 3, 4, 5), puff=6)
            s.line("0.6 -36, 0.6 -24", "steel", 2)
            s.line("-4 -32, -2 -30, -4 -28, -1.6 -26", "rune", 2)
            s.line("4 -32, 5.6 -30, 4 -27.6", "rune", 2)
            s.tube("-5.4 -20 2.6, 5.6 -20 2.6", "leather", (2, 3, 4))
            s.ball(0.6, -20, 1.6, 1.6, "ice", (4, 5))
            for x, tones in ((-5, (2, 3, 4)), (4, (1, 2, 3))):
                s.blob(f"{x - 1.6} -19!, {x + 3} -19!, {x + 3} -13.6, {x + 0.6} -11.6!, {x - 2.4} -14", "steel", tones, puff=3)
        if walking:  # miecz oparty na ramieniu
            self.sword(hold, angle)
        with self.head():
            self.skull(p)
        with self.body():
            self.mantle()
            if not back:
                self.sword(hold, angle)
                s.ball(far_hand[0] - 0.4, far_hand[1], 2.0, 1.8, "steel", (2, 3, 4))
            self.arm((-8, -32), grip, 4.4, ("steel", (2, 3, 4, 5)), ("steel", (2, 3, 4, 5)), bones=(9, 9.4), fist=("steel", (3, 4, 5), 2.5))
            s.ball(-8.6, -33, 4.4, 3.6, "steel", (2, 3, 4, 5))
            s.blob("-12 -35!, -11 -38, -7 -39.6, -3 -37.6, -3.4 -34.6!, -5.6 -35.4, -7.4 -33.4!, -9.4 -35", "fur", (3, 4, 5), puff=3)
        if p.name == "strike":
            s.arc(6, -27, 46, -88, 14, 11, "smear", (0, 1, 2), squash=0.95)
            s.dots("54 -44, 57 -26, 46 -62, 56 -14", "smear", 2)
        elif p.name == "follow":
            s.arc(6, -27, 46, -30, 16, 4, "smear", (0, 1), squash=0.95)
            s.dots("53 -36, 55 -18, 48 -50", "smear", 1)

    def sword(self, hold, angle):
        """Runiczny dwuręczny miecz; początek układu to dłoń na rękojeści, ostrze biegnie w prawo."""
        s = self.s
        # Wbity w ziemię kończy się tuż przy stopach.
        reach = 28.4 if self.pose.clip == "idle" else 37
        with s.move(*hold, turn=angle):
            s.tube("-4.6 0 1.9, 4 0 1.9", "leather", (2, 3, 4))
            s.ball(-5.4, 0, 1.8, 1.8, "ice", (3, 4, 5))
            s.poly([(6, -4), (reach - 7, -3.6), (reach, 0), (reach - 7, 3.6), (6, 4)], "steel", (4, 5), puff=3.4)
            s.line([(7, -3.4), (reach - 7, -3.2), (reach - 0.8, 0)], "steel", 6)
            s.line([(7, 3), (reach - 7, 2.6)], "steel", 3)
            for x in range(10, int(reach) - 7, 4):
                s.line([(x - 1, 0), (x + 1, 0)], "rune", 2)
                s.dots([(x, 1 if x % 4 else -1)], "rune", 3)
            s.tube("4.4 -7.6 1.8, 5.6 -3.6 2.6, 5 0 3, 5.6 3.6 2.6, 4.4 7.6 1.8", "steel", (3, 4, 5))
            s.ball(5.2, 0, 1.5, 1.5, "ice", (4, 5), edge=None)

    def mantle(self):
        self.s.blob("-9 -35!, -10 -38.4, -5 -41, 0 -39.6, 5 -41, 11 -39, 12.6 -35!, 10 -35.8, 9 -33!, 6.4 -35, 4 -32.4!, 1.4 -35, -1.6 -32.4!, -4 -35, -6.4 -33!", "fur", (2, 3, 4, 5), puff=4)

    def skull(self, p):
        s = self.s
        with s.move(0, -3):
            s.blob("-6 -42, -5.6 -48, 0 -51.4, 6.4 -50.4, 8.6 -45, 8 -38, 2 -36, -4 -37", "steel", (1, 2, 3))
            s.blob("-3.6 -44, -1.6 -48.6, 4 -49.4, 8 -45.6, 7.6 -41, 5.4 -36.6, 1 -36.6, -2.4 -40", "bone", (3, 4))
            s.stamp(self.FACE, -2, -46, self.INK)
            glint = 2 if p.name in ("windup", "strike", "inhale") else 1
            s.dots("0 -44, 5 -44", "ink", glint)
            s.blob("-6.4 -39, -7 -46, -4 -50, -1.6 -47, -2.4 -42, -3 -37.4", "steel", (3, 4, 5), puff=3)
            # Korona z lodowych kolców.
            for x, h, d in ((-5, 6, -2.4), (-1.4, 8.6, -1), (2.6, 11, 0.4), (6, 7.6, 1.6), (8.6, 4.4, 2)):
                s.poly([(x - 2, -48), (x + d, -49 - h), (x + 2, -48)], "crown", (2, 3, 4), puff=1.6)
                s.line([(x - 0.4, -50), (x + d * 0.8, -48 - h * 0.8)], "crown", 4)
            s.tube("-6.4 -47.4 2.6, 1.6 -48.8 2.6, 9 -47.6 2.6", "crown", (1, 2, 3))
            s.dots("2 -49, 2 -50", "crown", 5)
            self.icicles([(-5, -37, 3)])


CHARACTERS = {
    "frost_elemental": Elemental,
    "frost_goblin_eskimo": GoblinEskimo,
    "frost_king": King,
    "frost_witch": Witch,
    "frost_wolf": Wolf,
}
