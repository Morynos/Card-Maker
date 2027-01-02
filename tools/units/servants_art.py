"""Modele sześciu Sługusów. Barwy pochodzą z palet portretów w tools/cards, więc model i karta to ta sama postać."""

import math

from fighter import Fighter, palette
from sprite import joint

import portrait_bodyguard
import portrait_diver
import portrait_gardener
import portrait_porter
import portrait_pushover
import portrait_steward


class Steward(Fighter):
    """Mały goblin we fraku: złoty monokl, przylizane włosy, pęk kluczy i lewitująca księga z fioletowym ogniem."""

    palette = palette(portrait_steward, "nose", "hair", "vest", "shirt", "gold", "paper", "leather", "glass",
                      goblin="0e2410 1e4418 3a7226 58982e 7ebc3e a8d65c d4ee8c", coat="160c2a 281a46 3e2c60 563f80 7458a4 9a7ecb",
                      magic="3c1684 6a30c8 9a58f4 c49cff ecdcff ffffff", spark="d8a62c f8d860 fff8c0", ink="120a10 f0a820 fff8d0")
    glow = ("magic", "spark")
    size = (96, 58)
    pivot = (48, 51)
    shadow = (18, 7)
    hip = -8.5
    thigh = 3.8
    shin = 3.5
    stride = 0.8

    def draw(self):
        s, p = self.s, self.pose
        far = self.by_pose((12.6 + p.swing * 0.5, -9.6), windup=(9, -14), strike=(13, -12.6), follow=(13, -12), recover=(12.6, -10))
        near = self.by_pose((-10.6 - p.swing * 1.4, -14), windup=(-12, -17), strike=(-11, -15), follow=(-11, -14), recover=(-10.6, -14))
        self.coat_tails(p)
        with self.body():
            self.arm((4, -14), far, 2.6, ("coat", (1, 2)), ("coat", (2, 3)), bones=(4.8, 4.8), side=-1, fist=("goblin", (3, 4), 1.7))
            palm = s.at(*far)
        self.leg(p.far, 1.6, 2.6, "coat", (1, 2), "leather", (1, 2), boot_height=2.6, toe=2.8, sole=2.2)
        self.leg(p.near, -1.6, 2.8, "coat", (1, 2, 3), "leather", (2, 3, 4), boot_height=2.6, toe=2.8, sole=2.2)
        with self.body():
            s.blob("-4.6 -16, -5.6 -12, -4.4 -7.6!, 4.4 -7.6!, 5.4 -12, 4.6 -16, 0 -17.4", "coat", (2, 3, 4), puff=4)
            s.poly("0.4 -16!, 4.6 -16!, 5 -11!, 3.8 -7.8!, 2 -8!", "vest", (2, 3), edge=None)
            s.poly("1.6 -16!, 4.6 -16!, 3.8 -11!", "shirt", (3,), edge=None)
            s.line("0.2 -15.4, 1.6 -8.4", "gold", 3)
            s.dots("3.6 -9.6", "gold", 4)
        self.face(p)
        with self.body():
            self.arm((-3.6, -14), near, 3.0, ("coat", (2, 3, 4)), ("coat", (2, 3, 4)), bones=(4.4, 4.4), side=-1)
            s.ball(near[0] + 1.2, near[1] + 0.6, 1.4, 1.6, "shirt", (2, 3))
            s.ball(near[0] - 0.8, near[1] - 0.2, 1.9, 1.8, "goblin", (3, 4, 5))
            ring = s.at(near[0] - 0.6, near[1] + 2.4)
        self.keys(*ring, p.sway)
        self.book(palm, p)

    def coat_tails(self, p):
        """Poły fraka rozcięte w jaskółczy ogon."""
        s, w = self.s, p.sway * 2
        with self.body():
            back, front = s.at(-4.8, -10), s.at(2, -9)
        for dx, tones in ((3, (1, 2)), (0, (2, 3, 4))):
            x, y = back
            s.poly([(x + dx, y), (front[0] + dx * 0.4, front[1]), (x + dx * 1.3 + 1.4 - w * 0.6, -4), (x + dx * 1.3 - 4.6 - w, -1.6), (x + dx - 3.4 - w * 0.5, -6)], "coat", tones, puff=3)

    def face(self, p):
        s, w = self.s, p.sway * 0.6
        with self.head():
            # Wielkie uszy.
            s.blob(f"6 -21!, 12 -25, {18 + w} -29!, 16 -22.4, 9 -16.6!", "goblin", (2, 3, 4))
            s.line(f"9.6 -20, {15 + w * 0.5} -25.6", "nose", 2)
            s.blob(f"-4 -21!, -10 -25, {-16 - w} -28.4!, -14 -21.6, -6 -16.4!", "goblin", (3, 4, 5))
            s.line(f"-7.6 -19.6, {-13.4 - w * 0.5} -25", "nose", 2)
            s.blob("-4.6 -18, -5 -24, -1 -27.4, 4.4 -27.4, 8.4 -24, 8.2 -18.6, 5.6 -14.6, 2.4 -13.2, -2 -14.4", "goblin", (3, 4, 5), puff=5)
            # Przylizane włosy: zakola, przedziałek i połysk pomady.
            s.blob("-5.4 -18.4!, -6.2 -24, -3.4 -28.6, 2 -30, 6.6 -28.6, 9 -24.6!, 7.4 -26, 4 -26.6!, 1.6 -26, -1 -25.6!, -2.6 -24, -3.4 -19.6!", "hair", (2, 3), puff=3)
            s.line("-4.4 -24, -1 -28, 2 -28.6", "hair", 4)
            s.line("-3 -22.6, -0.6 -26", "hair", 1)
            s.line("4.4 -29, 7 -27", "hair", 4)
            s.line("3 -29.6, 3 -27", "hair", 0)
            # Uniesiona brew, bursztynowe oko, uśmieszek z kłem i haczykowaty nos.
            s.stamp("""
                kkk.
                .kkk
                .wik
                .tyt
            """, -2, -24, {"k": ("ink", 0), "w": ("ink", 2), "y": ("ink", 1), "i": ("ink", 1), "t": ("goblin", 2)})
            s.line("-1 -15.6, 1 -14.6, 4 -14.6, 6.4 -16", "goblin", 0)
            s.dots("0 -16, 5 -16", "ink", 2)
            s.blob("2 -21.4!, 3.6 -21.4, 5.6 -18, 4.4 -16.6, 2.4 -17.2", "nose", (3, 4), puff=2, edge=2)
            # Monokl na łańcuszku.
            s.ball(7, -21.6, 2.6, 2.5, "gold", (3, 4))
            s.ball(7, -21.6, 1.5, 1.4, "glass", (2,), edge=None)
            s.dots("7 -21.4", "ink", 1)
            s.dots("6 -22.6", "glass", 4)
            s.dots("9 -18.6, 9 -17, 8 -15.6, 7 -14.6", "gold", 4)
            # Muszka.
            s.stamp("""
                r.k.r
                RrkrR
                r.k.r
            """, 0, -14, {"r": ("vest", 4), "R": ("vest", 3), "k": ("vest", 1)})

    def keys(self, x, y, sway):
        s = self.s
        ring = [(x + math.cos(a) * 1.7 - 0.2, y + 0.4 + math.sin(a) * 1.7) for a in [k * math.tau / 8 for k in range(8)]]
        s.line(ring + ring[:1], "gold", 4)
        for dx, length, tone in ((-2.4, 5, 4), (1.8, 4, 3)):
            end = (x + dx - sway * 0.9, y + 2 + length)
            s.line([(x + dx * 0.5, y + 2), end], "gold", tone)
            s.dots([(end[0] + 1, end[1]), (end[0] + 1, end[1] - 2)], "gold", tone)

    def book(self, palm, p):
        """Otwarta księga unosi się nad dłonią; z kart bije fioletowo-złoty płomień."""
        s, i = self.s, p.i
        lift = {"idle": (0, -1, -2, -1), "walk": (0, -1, 0, -1), "attack": (-2, 0, 0, 0)}[p.clip][i]
        x, y = palm[0] + self.by_pose(4.6, windup=4, strike=4, follow=4), palm[1] - 4.6 + lift
        tilt = self.by_pose((-4, 0, 5, 0)[i], windup=-16, strike=14, follow=8, recover=0)
        with s.move(x, y, turn=tilt):
            s.poly("-6.6 -3!, 0 0!, 6.6 -3!, 6.6 0!, 0 3!, -6.6 0!", "leather", (2, 3, 4))
            s.poly("-5.8 -5!, -0.2 -2.4!, -0.2 1.4!, -5.8 -1.2!", "paper", (4, 5), edge=None)
            s.poly("0.2 -2.4!, 5.8 -5!, 5.8 -1.2!, 0.2 1.4!", "paper", (3, 4), edge=None)
            s.line("0 -2, 0 2", "paper", 1)
            s.line("-4.6 -2.8, -1.8 -1.4", "paper", 2)
            s.line("1.8 -1.4, 4.6 -2.8", "magic", 1)
            fx, fy = s.at(0, -2)
            tip = s.at(9, -5)
        if p.name == "windup":
            s.flame(fx, fy, 10, 15, "magic", (0, 1, 2, 3, 5), -0.5)
            s.dots([(fx - 7, fy - 7), (fx + 6, fy - 10), (fx - 3, fy - 17), (fx + 8, fy - 4)], "spark", 1)
        elif p.name == "strike":
            self.flash(tip[0] + 3, tip[1] - 1, 12, "magic", (0, 1, 2, 4), rays=4, turn=6)
            self.flash(tip[0] + 3, tip[1] - 1, 7, "spark", (0, 1), rays=4, turn=51)
            s.ball(tip[0] + 3, tip[1] - 1, 2.6, 2.6, "magic", 5, edge=None)
            s.dots([(tip[0] + 13, tip[1] - 7), (tip[0] + 12, tip[1] + 8), (tip[0] - 2, tip[1] - 12)], "spark", 1)
        elif p.name == "follow":
            s.flame(fx, fy, 7, 8, "magic", (0, 1, 2, 4), 0.8)
            s.dots([(tip[0] + 8, tip[1] - 4), (tip[0] + 10, tip[1] + 3), (tip[0] + 3, tip[1] - 9)], "magic", 2)
            s.dots([(tip[0] + 5, tip[1] + 5), (tip[0] + 12, tip[1] - 1)], "spark", 1)
        else:
            s.flame(fx, fy, 6.6, 9 + i % 2 * 1.5, "magic", (0, 1, 2, 4), (0.5, -0.3, -0.6, 0.4)[i])
            s.dots([(fx + (5, -5, 4, -5)[i], fy - (5, 8, 9, 4)[i])], "spark", 1)
            s.dots([(fx + (-4, 5, -5, 4)[i], fy - (9, 4, 6, 10)[i])], "magic", 3)


class Pushover(Fighter):
    """Mały cyjanowy duch z sześcioma rękami; w każdej trzyma coś do sprzątania albo podawania."""

    palette = palette(portrait_pushover, "vest", "bow", "silver", "tea", "broom", "feather", "paper", "gold",
                      ghost="164478 2c7cbc 4cb0e0 7cdcf4 b0f4fc e4ffff ffffff", wisp="164478 2c7cbc 4cb0e0 7cdcf4 b0f4fc e4ffff",
                      glove="20406c 7ca4c8 c4dcec f4fcff ffffff", rag="3c4c74 8c9cc0 c8d4e8 f8fcff", ink="081c3c 24508c ffffff",
                      fire="f08c20 ffd050 ffffc8", smear="7cd4ec c8f8fc ffffff", petal="cc689c f4a8c4")
    glow = ("smear", "fire", "petal")
    alpha = {"ghost": 0.82, "wisp": 0.6}
    size = (112, 68)
    pivot = (56, 60)
    shadow = (16, 6)
    hover = 6
    # Dłonie od góry: (tylna strona, przednia strona); każda macha we własnej fazie.
    HANDS = {
        "": [(-14, -28), (15, -28), (-21, -17), (22, -20), (-13, -5), (13, -4.4)],
        "windup": [(-17, -27), (3, -36), (-22, -18), (16, -25), (-15, -8), (11, -7)],
        "strike": [(-12, -29), (20, -23), (-18, -21), (22, -13), (-13, -8), (17, -4)],
        "follow": [(-12, -28), (20, -15), (-18, -19), (21, -20), (-13, -7), (16, -4)],
        "recover": [(-13, -28), (17, -25), (-20, -17), (21, -16), (-13, -6), (14, -5)],
    }

    def draw(self):
        s, p = self.s, self.pose
        fly = p.clip == "walk"
        drift = (self.by_pose(0, windup=-4, strike=5, follow=4, recover=1) + (2 if fly else 0), (0, 0, 1, 1)[p.i] if p.clip == "idle" else 0)
        trail = -6 if fly else self.by_pose(0, windup=4, strike=-8, follow=-5, recover=-2)
        hands = []
        for k, (x, y) in enumerate(self.HANDS.get(p.name) or self.HANDS[""]):
            wave = math.sin(p.turn + k * 1.9)
            loose = 1.0 if p.clip != "attack" else 0.0
            hands.append((x + loose * math.cos(p.turn + k * 1.9) * 0.9 - (3 if fly and k % 2 == 0 else 1 if fly else 0), y + wave * 1.5 * loose))
        with s.move(*drift):
            self.wisp(p, trail)
            # Cztery górne ręce wychodzą zza pleców, dwie dolne są przed kamizelką.
            roots = [(-4, -16), (5, -16), (-5, -13), (6, -13), (-3.6, -9.6), (4.6, -9.6)]
            self.broom(hands[2], self.by_pose(p.sway * 4 - (12 if fly else 0), windup=30, strike=-160, follow=-130, recover=20))
            for k in (0, 1, 2, 3):
                self.ghost_arm(roots[k], hands[k], k)
            self.tray(*hands[0])
            self.duster(hands[1], self.by_pose(10 + p.sway * 8, windup=-30, strike=66, follow=108, recover=30))
            self.scroll(*hands[3], p.sway)
            self.trunk(p)
            for k in (4, 5):
                self.ghost_arm(roots[k], hands[k], k)
            self.rag(*hands[4], p.sway)
            self.candle(*hands[5], p.i)
        if p.name == "strike":
            s.arc(13, -17, 23, -84, 30, 6, "smear", (0, 1, 2))
            s.dots("38 -26, 40 -12, 34 -34", "petal", 1)
        elif p.name == "follow":
            s.arc(12, -16, 22, -6, 46, 2.4, "smear", (0, 1))
            s.dots("37 -20, 35 -27, 39 -12", "petal", 0)

    def ghost_arm(self, root, hand, k):
        """Miękka ręka bez kości: wygięta w łuk i zakończona białą rękawiczką."""
        side = -1 if k % 2 == 0 else 1
        out = abs(hand[0] - root[0])
        middle = (root[0] + side * out * 0.72, root[1] + (hand[1] - root[1]) * 0.22 + (2.0, 2.0, 1.4, 1.4, 0.4, 0.4)[k])
        self.s.tube([(*root, 3.4), (*middle, 3.0), (*hand, 2.6)], "ghost", (3, 4, 5))
        self.s.ball(*hand, 2.0, 1.9, "glove", (2, 3))

    def wisp(self, p, trail):
        """Zwiewny ogon zamiast nóg."""
        w = p.sway * 1.6
        self.s.tube([(0, -10, 10), (trail * 0.2 + w * 0.3, -6, 8), (trail * 0.7 - 2 - w * 0.5, -3, 5), (trail - 6 - w, -2.0, 2.6), (trail - 9 - w * 1.4, -3.6, 1.0)], "wisp", (2, 3, 4))
        self.s.line([(1, -6), (trail * 0.5 - 1, -3.4)], "wisp", 5)

    def trunk(self, p):
        s, w = self.s, p.sway
        s.blob("-5.6 -16, -5.2 -9, -3 -5.4, 0.6 -4, 4.4 -5.4, 6 -9, 6 -16", "ghost", (2, 3, 4), puff=4)
        s.blob("-5.4 -16!, -5.2 -10, -2.4 -7!, 1.2 -8.6!, 4 -7!, 6 -10, 6 -16!", "vest", (2, 3, 4), puff=3)
        s.line("1.2 -13, 1.2 -9", "vest", 1)
        s.dots("2.2 -11.4, 2.2 -9.4", "gold", 4)
        # Loczek nad czołem.
        s.tube(f"-2 -28 3.0, -1.6 -32 3.0, {2.6 + w} -34 2.4, {5.6 + w} -32 1.0", "ghost", (4, 5), puff=2, edge=1)
        s.blob("-6 -16.4, -7.2 -22, -5.4 -27.6, 0.6 -30, 6.4 -27.8, 8.4 -22, 7 -16.4, 3.6 -14.2, -2.4 -14.2", "ghost", (3, 4, 5), puff=6)
        s.line("-2.6 -29.6, 0 -30", "ghost", 4)
        # Zmartwione brwi, wielkie ciemne oczy z błyskiem, rumieńce i małe usta.
        s.stamp("""
            ..k....k..
            kk......kk
            ..........
            .kkk..kkk.
            kwwk..kwwk
            kwik..kwik
            kkkk..kkkk
            .kk....kk.
        """, -3, -27, {"k": ("ink", 0), "w": ("ink", 2), "i": ("ink", 1)})
        s.line("0.6 -17.6, 2 -18, 3.6 -17.6", "ink", 0)
        s.dots("2 -17", "ink", 0)
        s.dots("-4 -19, -3 -19, 7 -19", "petal", 1)
        s.stamp("""
            rr.rr
            RrkrR
            rr.rr
        """, -1, -16, {"r": ("bow", 3), "R": ("bow", 2), "k": ("bow", 0)})

    def tray(self, x, y):
        s = self.s
        s.tube([(x - 6.4, y - 2.6, 1.6), (x + 6.4, y - 2.6, 1.6)], "silver", (3, 4, 5))
        s.blob([(x - 4, y - 3.6), (x - 4.4, y - 6.4), (x - 1, y - 8.6), (x + 2.2, y - 6.4), (x + 1.8, y - 3.6)], "tea", (2, 3), puff=3)
        s.tube([(x + 2, y - 5, 1.6), (x + 4.4, y - 8, 1.2)], "tea", (3,))
        s.dots([(x - 1, y - 9.6), (x - 3, y - 6)], "gold", 4)

    def duster(self, hand, turn):
        """Różowa miotełka z piór."""
        s = self.s
        with s.move(*hand, turn=turn):
            s.tube("0 2.6 1.6, 0 -3 1.6", "broom", (2, 3))
            s.blob("-1.4 -3, -6 -7, -6.4 -11!, -3.6 -10.4, -3 -14!, 0 -11.4, 3 -14!, 3.6 -10.4, 6.4 -11!, 6 -7, 1.4 -3", "feather", (2, 3), puff=4)
            for line in ("-0.8 -4, -4 -9.6", "0 -4, 0 -11", "0.8 -4, 4 -9.6"):
                s.line(line, "feather", 1)
            s.ball(0, -3.4, 1.5, 1.3, "gold", (3, 4))

    def broom(self, hand, turn):
        s = self.s
        with s.move(*hand, turn=turn):
            s.tube("0 -11 1.7, 0 6 1.7", "broom", (2, 3))
            s.poly("-1.6 5!, 1.6 5!, 3.6 12!, -3.6 12!", "broom", (3, 4), puff=2)
            s.line("-1.8 6.4, 1.8 6.4", "bow", 2)
            s.line("-0.6 8, -1.2 11", "broom", 2)
            s.line("1 8, 1.6 11", "broom", 2)

    def scroll(self, x, y, sway):
        s = self.s
        s.poly([(x - 2.6, y + 1), (x + 3, y + 1), (x + 3.4 - sway, y + 9), (x - 2.4 - sway, y + 9)], "paper", (2, 3), puff=2)
        s.tube([(x - 3, y + 0.8, 2.0), (x + 3.4, y + 0.8, 2.0)], "paper", (3,))
        s.tube([(x - 2.8 - sway, y + 9, 2.0), (x + 3.6 - sway, y + 9, 2.0)], "paper", (2, 3))
        for row in (3.4, 5.4):
            s.line([(x - 1, y + row), (x + 1.8, y + row)], "paper", 1)
        s.ball(x, y - 0.6, 1.9, 1.7, "glove", (2, 3))

    def candle(self, x, y, i):
        s = self.s
        s.tube([(x - 2.8, y - 2.2, 1.4), (x + 2.8, y - 2.2, 1.4)], "gold", (3, 4))
        s.poly([(x - 1, y - 3), (x + 1, y - 3), (x + 1, y - 6.6), (x - 1, y - 6.6)], "glove", (3,))
        s.flame(x, y - 7, 3.2, 5 + i % 2, "fire", (0, 1, 2), (0.4, -0.3, -0.5, 0.3)[i])
        s.ball(x, y - 0.4, 1.9, 1.7, "glove", (2, 3))

    def rag(self, x, y, sway):
        """Biała szmatka w niebieską kratę."""
        s = self.s
        s.poly([(x + 1.6, y), (x - 1.4, y - 0.6), (x - 6 - sway, y + 1.6), (x - 6.4 - sway, y + 4.6), (x - 3 - sway, y + 4), (x - 1 - sway, y + 5.4), (x + 1.4 - sway * 0.5, y + 4)], "rag", (2, 3), puff=2)
        s.line([(x - 1, y + 1), (x - 3.4 - sway, y + 4)], "rag", 1)
        s.line([(x - 5.4 - sway, y + 3.4), (x + 0.4 - sway, y + 2.6)], "rag", 0)
        s.ball(x, y, 1.9, 1.7, "glove", (2, 3))


class Diver(Fighter):
    """Morsko-zielony rybolud w mosiężnym hełmie nurka: koralowe płetwy, kosz z rybami na plecach i harpun."""

    palette = palette(portrait_diver, "brass", "copper", "glass", "fin", "steel", "wood", "rope", "suit",
                      fish="0e2c44 1c5468 2c8890 48b4a8 7cd8c0 b4f0d4 e8fff0", ink="0c0808 f0b424 fff6c0 4c1830 f4fff0",
                      bubble="48a8b0 90e0d8 e0fff8 ffffff", koi="5c2408 b04c14 f08838 ffc470", roach="24344c 50708c 90b4c4 d8ecec")
    glow = ("bubble",)
    size = (112, 66)
    pivot = (56, 59)
    shadow = (24, 8)

    def draw(self):
        s, p = self.s, self.pose
        armed = p.name not in ("strike", "follow")
        far = self.by_pose((13 + p.swing * 0.6, -14), windup=(8, -18), strike=(5, -13), follow=(6, -13), recover=(13, -14))
        near = self.by_pose((-3 - p.swing * 4, -10.6), windup=(-9.6, -17), strike=(15, -20), follow=(13, -17), recover=(1, -12))
        with self.body():
            # Krótki rybi ogon pod koszem.
            w = p.sway * 1.4 + self.by_pose(0, windup=2.6)
            s.poly([(-10, -7), (-17.6 - w, -11 - w), (-15.4 - w, -6.4 - w), (-18.6 - w, -2.4 - w), (-10, -4.4)], "fin", (2, 3), puff=2)
            s.tube([(-2, -12, 6.4), (-7, -8, 5), (-11, -5.8, 3)], "fish", (2, 3, 4))
            self.basket(p)
            self.fin_arm((5, -19), far, (2, 3, 4))
            grip = s.at(*far)
        for foot, hip, tones in ((p.far, 2.4, (2, 3)), (p.near, -2.4, (2, 3, 4))):
            self.flipper_leg(foot, hip, tones)
        if armed and p.name != "windup":
            self.harpoon(grip, self.by_pose(10 + p.swing * 3, recover=16))
            with self.body():
                s.ball(*far, 2.0, 1.9, "fish", (4, 5))
        with self.body():
            # Gruby kombinezon z płótna, pas z liny i mosiężny kołnierz z manometrem.
            s.blob("-6.4 -19, -7.2 -14.6, -5.8 -10.4, 0 -9.4, 5.8 -10.4, 7 -14.6, 6.4 -20", "suit", (2, 3, 4, 5), puff=5)
            s.tube("-6.6 -12 2.0, 0 -10.8 2.0, 6.6 -12 2.0", "rope", (2, 3, 4), edge=1)
            s.crease("1 -18, 1.6 -12", -1)
            s.blob("-8 -19, -4 -22.6, 6 -22.6, 9 -19, 6.4 -16, 0.6 -14.8, -5.6 -16", "brass", (2, 3, 4), puff=3)
            s.ball(1.6, -17.6, 1.9, 1.8, "ink", 4, edge=0)
            s.dots("1.6 -17.6, 2.6 -18.6", "fin", 1)
            s.dots("-4.6 -18, 6.6 -18", "copper", 4)
        self.helmet(p)
        with self.body():
            if p.name == "windup":
                self.harpoon(s.at(*near), 93, 12)
            self.fin_arm((-4.4, -18), near, (3, 4, 5))
            palm = s.at(*near)
        x, y = palm
        if p.name == "strike":
            s.arc(x - 20, y + 4, 26, -56, 4, 5, "bubble", (0, 1, 2))
            self.flash(x + 6, y, 9, "bubble", (0, 1, 2), rays=5, turn=0)
            s.ball(x + 6, y, 2.2, 2.2, "bubble", 3, edge=None)
            s.dots([(x + 15, y - 6), (x + 16, y + 4), (x + 9, y - 11), (x + 10, y + 9)], "bubble", 2)
        elif p.name == "follow":
            self.flash(x + 6, y - 2, 6, "bubble", (0, 2))
            s.dots([(x + 12, y - 7), (x + 13, y + 2), (x + 7, y - 11)], "bubble", 1)

    def flipper_leg(self, foot, hip, tones):
        """Łuskowata noga zakończona płaską płetwą zamiast buta."""
        s, x, y = self.s, foot.x * 1.15, -foot.lift
        top = (hip + self.pose.lean * 0.35, self.hip + self.pose.bob)
        s.tube([(*top, 5.0), (*self.knee(top, (x, y - 2.6)), 4.4), (x, y - 2.6, 3.4)], "fish", tuple(t + 1 for t in tones), smooth=False)
        for k, side in ((0.25, -1), (0.5, 1), (0.75, -1)):
            s.dots([(top[0] + (x - top[0]) * k + side, top[1] + (y - 2.6 - top[1]) * k)], "fish", tones[0])
        with s.move(x, y, turn=foot.turn * 0.8, about=(0, -1)):
            s.poly("-2.4 -2.4!, -0.4 -4!, 2 -3!, 7.4 -1.4!, 6.4 -0.4!, 7 0!, -2 0!", "fin", tones, puff=2)
            s.line("1 -2, 5 -1", "fin", 1)

    @staticmethod
    def knee(top, ankle):
        return joint(top, ankle, 5.6, 5.3, -1)

    def fin_arm(self, shoulder, hand, tones):
        """Łuskowata ręka z koralową płetwą na przedramieniu."""
        s = self.s
        elbow = self.arm(shoulder, hand, 3.4, ("fish", tones), ("fish", tones), bones=(5.2, 5.2))
        mx, my = (elbow[0] * 0.5 + hand[0] * 0.5), (elbow[1] * 0.5 + hand[1] * 0.5)
        dx, dy = hand[0] - elbow[0], hand[1] - elbow[1]
        length = math.hypot(dx, dy) or 1
        ox, oy = dy / length, -dx / length
        side = -1 if ox > 0 else 1
        s.poly([(elbow[0], elbow[1]), (mx + ox * side * 5 - dx * 0.35, my + oy * side * 5 - dy * 0.35), (mx + ox * side * 1.4, my + oy * side * 1.4)], "fin", (3,))
        s.ball(*hand, 2.1, 2.0, "fish", tones)
        for (ax, ay), (bx, by) in ((shoulder, elbow), (elbow, hand)):
            for k, side in ((0.2, -0.8), (0.5, 0.8), (0.75, -0.6)):
                s.dots([(ax + (bx - ax) * k + side, ay + (by - ay) * k + side * 0.5)], "fish", tones[0])

    def helmet(self, p):
        s = self.s
        with self.head():
            # Wąż powietrza biegnie z hełmu do kosza.
            s.tube("-3 -33 3.2, -8 -34 3.0, -10.4 -29 2.8, -8 -22 2.8", "copper", (2, 3, 4))
            for dot in ("-6 -34.4", "-9.6 -32", "-10.6 -28", "-9.4 -25"):
                s.dots(dot, "copper", 1)
            s.tube("1.4 -36 4.6, 1.4 -37.6 4.2", "copper", (2, 3, 4))
            s.ball(1.4, -28.6, 9, 8.6, "brass", (2, 3, 4, 5), puff=8)
            s.ball(-5.4, -28, 1.9, 2.8, "glass", (2, 3, 4), edge=1)
            s.ball(4, -28, 6.6, 6.5, "copper", (2, 3, 4), puff=2)
            s.ball(4, -28, 5.2, 5.1, "glass", (1,), edge=None)
            # Rybia twarz w okienku: wyłupiaste oczy, koralowy grzebień i paszcza pełna zębów.
            s.blob("-0.4 -26, 0 -30, 2 -32, 6 -32, 8.2 -30, 8.6 -26, 6.4 -23.4, 1.8 -23.4", "fish", (3, 4, 5), edge=None)
            s.stamp("""
                .r.r.r.
                .rrrrr.
                yyffyyf
                kyffykf
                yyffyyf
                fffffff
                kwkwkwk
                .wkwkw.
            """, 1, -33, {"r": ("fin", 3), "y": ("ink", 1), "k": ("ink", 0), "w": ("ink", 4), "f": ("fish", 4)})
            for a in range(0, 360, 60):
                s.dots([(4 + math.cos(math.radians(a + 30)) * 6.1, -28 + math.sin(math.radians(a + 30)) * 6.0)], "brass", 5)
            s.line("-4 -34, -1.4 -36", "brass", 6)

    def basket(self, p):
        """Wiklinowy kosz pełen ryb."""
        s, w = self.s, p.sway
        for x, turn, ramp in ((-10.4, 4 + w * 3, "koi"), (-16, -22 - w * 3, "roach"), (-13, -6 + w * 4, "koi")):
            with s.move(x, -25, turn=turn):
                s.blob("-2 2, -2.2 -3, -0.8 -7, 0.8 -7, 2.2 -3, 2 2", ramp, (1, 2, 3), puff=2)
                s.poly("0 -6!, -3 -10.6!, 0 -9!, 3 -10.6!", ramp, (2, 3))
        body = s.blob("-17.4 -25!, -5 -25!, -5.4 -16, -6.6 -9.4, -15.6 -9.4, -17 -16", "wood", (2, 3, 4), puff=5)
        for y in (-21, -17, -13):
            s.line([(-17, y), (-11, y + 1), (-5, y)], "wood", 1, clip=body)
        for x in (-14.4, -11, -7.6):
            s.crease([(x, -24), (x, -10)], 1, clip=body)
        s.tube("-17.6 -25 2.4, -11 -24.2 2.4, -4.8 -25 2.4", "rope", (2, 3, 4))

    def harpoon(self, hand, turn, back=None):
        s = self.s
        with s.move(*hand, turn=turn):
            foot = back or max(-hand[1] / math.cos(math.radians(turn)) - 1, 6)
            s.tube([(0, foot, 1.9), (0, -17, 1.9)], "wood", (2, 3, 4))
            s.tube("0 -13.6 2.6, 0 -15.4 2.6", "rope", (3, 4))
            s.poly("0 -25.6!, 3.4 -19!, 1.2 -19.6!, 1.2 -16!, -1.2 -16!, -1.2 -19.6!, -3.4 -19!", "steel", (3, 4))
            s.line("-0.4 -24, -0.4 -17", "steel", 5)


class Porter(Fighter):
    """Szeroki, przygarbiony nieumarły w bordowej liberii; na plecach dźwiga stertę skrzyń i kufrów związanych liną."""

    palette = palette(portrait_porter, "flesh", "wood", "crate", "trunk", "gold", "rope", "metal", "hair",
                      skin="10200e 28381e 486232 6c8a48 92ac62 b6cc84 dce8b4", coat="280a14 4c1420 7c2430 a83a42 c85a54 e08470",
                      ink="0c0c08 f4f4a0 ffffff", light="f0b040 ffe080 fffbd8", smear="8cb060 d4f0a0 ffffff", iron="0c1014 2a323c 4c5a66 76889a a8b8c4")
    glow = ("smear", "light")
    size = (124, 78)
    zoom = 0.9
    pivot = (62, 69)
    shadow = (34, 9)
    hip = -12
    thigh = 5.6
    shin = 5.2
    stride = 1.1

    def draw(self):
        s, p = self.s, self.pose
        near = self.by_pose((1 - p.swing * 5, -8.6), windup=(-9, -34), strike=(21, -14), follow=(18, -8), recover=(6, -9))
        far = self.by_pose((15 + p.swing * 4, -9.6), windup=(8, -36), strike=(25, -18), follow=(22, -11), recover=(16, -10))
        # Sterta kołysze się z opóźnieniem względem kroku.
        lag = self.by_pose({"contact": 2, "pass": -1.5}.get(p.name, p.sway * 0.8), windup=-4, strike=6, follow=4, recover=-1)
        with s.move(p.lean * 0.5, p.bob + (1 if p.name == "contact" else 0)):
            self.luggage(lag)
        with self.body():
            if p.name == "windup":
                self.sleeve((7, -24), far, (1, 2, 3), (2, 3, 4), 1)
        for foot, hip, tones in ((p.far, 4, (1, 2)), (p.near, -4, (1, 2, 3))):
            self.leg(foot, hip, 5.0, "iron", tones, "metal", tones, boot_height=4, boot_width=5, toe=4, sole=3.2)
        with self.body():
            if p.name != "windup":
                self.sleeve((7, -23), far, (1, 2, 3), (2, 3, 4), -1)
            coat = s.blob("-11 -11, -13 -19, -11 -27, -4 -31.4, 4 -30.6, 10 -25, 11 -17, 9 -9.6, 3 -8, -6 -8.4", "coat", (2, 3, 4), puff=8)
            s.line("5 -24, 6.4 -9", "coat", 1, clip=coat)
            s.line("-11 -11, -4 -9.6, 3 -9.4, 9 -11", "gold", 3, clip=coat)
            s.crease("-7 -18, -5 -11", -1, coat)
            s.dots("3.4 -20, 4 -16, 4.4 -12, 8 -20, 8.4 -16, 8.6 -12", "gold", 4)
            # Lina od bagażu przecina ramię i pierś.
            s.tube("-7.4 -30.6 2.2, -4 -24 2.2, -8 -14 2.2", "rope", (2, 3, 4), edge=1)
        self.skull(p)
        with self.body():
            self.sleeve((-5, -24), near, (2, 3, 4), (3, 4, 5), 1 if p.name == "windup" else -1)
            x, y = s.at(*near)
        if p.name == "strike":
            for k, reach in enumerate((0, 4, 8)):
                s.arc(x - 13, y - 2 - k * 3, 20 + reach, -74 + k * 8, 26 - k * 6, 3.4, "smear", (0, 1, 2) if k == 1 else (0, 1))
            s.dots([(x + 16, y - 16), (x + 17, y + 2), (x + 13, y + 9)], "smear", 1)
        elif p.name == "follow":
            for k, reach in enumerate((0, 4, 8)):
                s.arc(x - 13, y - 6 - k * 3, 19 + reach, -14, 30 - k * 6, 1.8, "smear", (0,))

    def sleeve(self, shoulder, hand, upper, skin, side):
        """Długa, zwisająca ręka: rękaw ze złotym mankietem i sina łapa."""
        s = self.s
        elbow = self.arm(shoulder, hand, 5.6, ("coat", upper), ("coat", upper), bones=(9, 9), side=side)
        dx, dy = hand[0] - elbow[0], hand[1] - elbow[1]
        length = math.hypot(dx, dy) or 1
        ux, uy = dx / length, dy / length
        s.tube([(hand[0] - ux * 2.6 - uy * 2, hand[1] - uy * 2.6 + ux * 2, 1.5), (hand[0] - ux * 2.6 + uy * 2, hand[1] - uy * 2.6 - ux * 2, 1.5)], "gold", (3,), edge=None)
        s.ball(hand[0] + ux, hand[1] + uy, 3.3, 3.1, "skin", skin)
        for k in (-1.6, 0, 1.6):  # palce z paznokciami
            tip = (hand[0] + ux * 4 - uy * k, hand[1] + uy * 4 + ux * k)
            s.line([(hand[0] + ux * 2 - uy * k, hand[1] + uy * 2 + ux * k), tip], "skin", skin[0] - 1 if k else skin[-1])

    def skull(self, p):
        """Zwieszona głowa: wybałuszone oko, pusty oczodół, szwy, rozdziawiona szczęka i za mała czapka boya."""
        s = self.s
        jaw = self.by_pose(0, hold=1, exhale=1, windup=2, strike=2, follow=1)
        with s.move(p.lean * 1.1 + 0.5, p.bob + self.by_pose(0, strike=3, follow=3)):
            s.blob("4 -27, 1.6 -30, 3 -32.4, 6 -29", "skin", (2, 3, 4))
            s.blob(f"4 -25, 4 -32, 8 -36, 14 -36, 18 -32, 18 -26, 16.4 {-19.4 + jaw}, 11 {-17.6 + jaw}, 6.4 {-20 + jaw}", "skin", (3, 4, 5), puff=6)
            s.stamp("""
                .kkk..kkkk
                kwwwk.kkkk
                kwkwk.kkyk
                kwwwk.kkkk
                .kkk...kk.
                ....kk....
            """, 6, -31, {"k": ("skin", 0), "w": ("ink", 2), "y": ("ink", 1)})
            s.dots("8 -29, 9 -29", "ink", 0)
            s.dots("7 -30", "flesh", 4)
            mouth = s.poly(f"6.4 -24.6!, 16.4 -24.6!, 15.4 {-20.4 + jaw}!, 8.4 {-20 + jaw}!", "flesh", (1,), edge=0)
            s.line(f"9 {-21.4 + jaw}, 14 {-21.4 + jaw}", "flesh", 3, clip=mouth)
            s.dots(f"7 -24, 7 -23, 10 -24, 13 -24, 15 -24, 15 -23, 9 {-21 + jaw}, 12 {-21 + jaw}, 14 {-21 + jaw}", "ink", 2)
            s.line("14.6 -35, 17.6 -32.6", "flesh", 1)
            s.dots("15 -33.6, 17 -35", "flesh", 1)
            s.line("4 -32, 3.4 -28", "hair", 2)
            s.line("18.4 -32, 18.6 -30", "hair", 2)
            # Czapka boya hotelowego przekrzywiona na czubku.
            s.poly("5 -35!, 6 -41!, 9 -43!, 14.6 -42.4!, 16.4 -35.4!", "coat", (2, 3, 4), puff=4)
            s.tube("4.4 -35 2.2, 10.6 -34 2.2, 17 -35.4 2.2", "gold", (3, 4), edge=1)
            s.dots("11 -38.4, 10 -38.4, 11 -39.4, 10 -39.4", "gold", 4)

    def luggage(self, lag):
        """Skrzynia, kufer i mniejsza skrzynka; im wyżej, tym mocniej się chwieją."""
        s = self.s
        self.box(-31, -32, 23, 16, "wood", lag * 0.1)
        with s.move(lag * 0.45, 0, lag * 0.5, (-20, -32)):
            # Kufer z wypukłym wiekiem i złotymi okuciami.
            s.blob("-29.6 -32!, -29.6 -41, -27 -44.6, -20 -45.6, -12 -44.6, -9.4 -41, -9.4 -32!", "trunk", (2, 3, 4), puff=5)
            s.line("-29.4 -39.6, -9.6 -39.6", "trunk", 0)
            for x in (-26, -13.6):
                s.tube([(x, -33, 1.7), (x, -44.6, 1.7)], "gold", (3, 4), edge=1, smooth=False)
            s.poly("-21.4 -41!, -17.8 -41!, -17.8 -37.4!, -21.4 -37.4!", "gold", (3, 4), edge=1)
            s.dots("-20 -39", "trunk", 0)
        with s.move(lag, 0, lag * 0.9, (-20, -44)):
            self.box(-27, -54.4, 13, 9, "crate", 0)
            # Latarenka na boku stosu.
            s.line("-28 -52, -31.4 -51, -31.4 -48.6", "metal", 2)
            s.poly("-33.6 -46.6!, -31.4 -49!, -29 -46.6!", "metal", (2, 3))
            s.poly("-33 -46!, -29.8 -46!, -29.8 -41.6!, -33 -41.6!", "light", (1,), edge=None)
            s.dots("-32 -44, -31 -44", "light", 2)
            s.line("-33.4 -41, -29.4 -41", "metal", 1)
        for x in (-25, -14):
            s.tube([(x + lag, -54.6 if x < -20 else -46, 1.5), (x + lag * 0.5, -38, 1.5), (x, -16, 1.5)], "rope", (3, 4), edge=1)

    def box(self, x, y, w, h, ramp, tilt):
        """Skrzynia z desek z ramą i ukośną poprzeczką."""
        s = self.s
        with s.move(0, 0, tilt, (x + w / 2, y + h)):
            s.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], ramp, (3, 4), puff=3)
            inner = s.poly([(x + 2.4, y + 2.4), (x + w - 2.4, y + 2.4), (x + w - 2.4, y + h - 2.4), (x + 2.4, y + h - 2.4)], ramp, (3,), edge=1)
            for k in range(1, max(int((h - 4) // 4), 1) + 1):
                s.line([(x + 2, y + 2 + k * 4), (x + w - 2, y + 2 + k * 4)], ramp, 2, clip=inner)
            if h > 10:
                s.tube([(x + 3, y + h - 3, 1.8), (x + w - 3, y + 3, 1.8)], ramp, (4,), edge=1, clip=inner)
            s.dots([(x + 1, y + 1), (x + w - 2, y + 1), (x + 1, y + h - 2), (x + w - 2, y + h - 2)], ramp, 5)


class Gardener(Fighter):
    """Wielki, niezdarny czerwony demon: ogromne rogi, za mały słomkowy kapelusz, ogrodniczki, sekator i płomyk w dłoni."""

    palette = palette(portrait_gardener, "straw", "band", "horn", "steel", "wood", "flower", "tooth", "gold", "patch",
                      demon="3c0a12 701418 a8241c d83e20 f26434 fc9058 ffc490", overall="101c40 223a70 345c9c 5084c0 7cacdc",
                      fire="a82410 ec5414 ff8c20 ffc038 fff0a0", ink="2a0808 ffe040 ffffff", hedge="0c2412 1e4c24 3c7c34 64a844")
    glow = ("fire",)
    size = (136, 82)
    zoom = 0.92
    pivot = (68, 73)
    shadow = (34, 9)
    hip = -11
    thigh = 5.2
    shin = 4.8
    stride = 1.2

    def draw(self):
        s, p = self.s, self.pose
        waddle = {"contact": (2, -2)[p.i // 2]}.get(p.name, 0)  # człapie z boku na bok
        far = self.by_pose((20 + p.swing, -16), windup=(23, -39), strike=(22, -18), follow=(21, -13), recover=(20, -15))
        near = self.by_pose((-22 + p.swing * 2, -18), windup=(-21, -24), strike=(-19, -20), follow=(-20, -19), recover=(-22, -18))
        aim = self.by_pose(24 + p.swing * 5, inhale=20, windup=-34, strike=84, follow=99, recover=44)
        with s.move(waddle * 0.5, 0, waddle * 0.9, (0, -4)), self.body():
            s.tube(f"-12 -12 4, {-20 - p.sway} -6 3, {-25 - p.sway} -10 2.4, {-26 - p.sway * 2} -15 1.4", "demon", (2, 3))
            s.poly([(-29 - p.sway * 2, -15), (-26.4 - p.sway * 2, -20), (-23.4 - p.sway * 2, -14.6)], "demon", (2, 3))
            if p.name != "windup":
                self.paw_arm((12, -27), far, (2, 3, 4), -1)
            grip = s.at(*far)
        for foot, hip, tones in ((p.far, 6, (2, 3)), (p.near, -6, (2, 3, 4))):
            self.hoof_leg(foot, hip, tones)
        with s.move(waddle * 0.5, 0, waddle * 0.9, (0, -4)), self.body():
            # Gruszkowate cielsko i fartuch ogrodniczek.
            body = s.blob("-13 -8, -17 -15, -17 -23, -13 -31, -5 -35, 6 -35, 14 -31, 18 -23, 18 -15, 14 -8, 0 -6", "demon", (2, 3, 4, 5), puff=10)
            s.blob("-17.4 -18!, -8 -15.4, 3 -14.8, 12 -15.6, 18.6 -18!, 18 -12, 13.6 -7, 0 -5.4, -12.6 -7", "overall", (2, 3, 4), puff=6, clip=body)
            s.blob("-7 -28!, 12 -28!, 13.4 -14!, -8.4 -14!", "overall", (2, 3, 4), puff=5)
            for line in ("-6.6 -27, -12 -33.4", "11.6 -27, 14.4 -32"):
                (x0, y0), (x1, y1) = (tuple(map(float, c.split())) for c in line.split(","))
                s.tube([(x0, y0, 2.6), (x1, y1, 2.6)], "overall", (3, 4))
            s.dots("-7 -27, -6 -27, -7 -26, -6 -26, 11 -27, 12 -27, 11 -26, 12 -26", "gold", 4)
            s.line("-5.4 -26, 10.4 -26", "overall", 1)
            s.poly("1 -22!, 8 -22.6!, 8.4 -16!, 1.6 -15.4!", "patch", (2, 3), edge=1)
            s.dots("0 -21, 0 -18, 9 -21, 9 -18, 4 -15, 6 -23", "straw", 4)
            s.crease("-4 -13, -3 -7", -1)
        self.face(p, waddle)
        if p.name == "windup":
            with self.body():
                self.paw_arm((13, -28), far, (2, 3, 4), 1)
        if p.name in ("strike", "follow"):
            self.swipe(grip, p)
        self.shears(grip, aim, self.by_pose((13, 17, 20, 16)[p.i] if p.clip == "idle" else 15, windup=24, strike=5, follow=5, recover=12))
        with s.move(waddle * 0.5, 0, waddle * 0.9, (0, -4)), self.body():
            s.ball(*far, 3.6, 3.4, "demon", (3, 4, 5))
            for k in (-1.4, 0.8):
                s.line([(far[0] - 2, far[1] + k), (far[0] + 2.4, far[1] + k)], "demon", 1)
            self.paw_arm((-12, -27), near, (3, 4, 5), 1)
            palm = s.at(near[0] - 1.5, near[1] - 3.4)
        # Mały płomień tańczy tuż nad dłonią.
        i = p.i
        s.flame(palm[0], palm[1], 8.4, 11 + i % 2 * 1.6 + self.by_pose(0, windup=5, strike=2), "fire", (0, 1, 2, 3, 4), (0.5, -0.4, -0.7, 0.3)[i])
        s.dots([(palm[0] + (3, -4, 4, -3)[i], palm[1] - (15, 17, 14, 16)[i])], "fire", 3)

    def paw_arm(self, shoulder, hand, tones, side):
        s = self.s
        self.arm(shoulder, hand, 7.4, ("demon", tones), ("demon", tones), bones=(8.4, 8.4), side=side)
        s.ball(*hand, 4.0, 3.7, "demon", tones)
        for k in (-2, 0.4, 2.6):
            s.dots([(hand[0] + k, hand[1] + 3)], "horn", 5)

    def hoof_leg(self, foot, hip, tones):
        """Krótka, gruba noga w nogawce i bosa łapa z pazurami."""
        s, x, y = self.s, foot.x * self.stride + (-3 if hip < 0 else 3), -foot.lift
        s.tube([(hip, self.hip + 2, 10), (x, y - 5, 8)], "overall", tones, smooth=False)
        s.tube([(x - 4, y - 6.4, 2), (x + 4, y - 6.4, 2)], "overall", (tones[-1] + 1,), edge=1)
        s.blob([(x - 4.4, y - 1), (x - 4, y - 5), (x + 2, y - 5.4), (x + 7, y - 3), (x + 7.6, y - 0.4), (x - 3.6, y - 0.2)], "demon", tuple(t + 1 for t in tones), puff=3)
        for k in (2, 4.6, 7):
            s.dots([(x + k, y - 1)], "horn", 5)

    def face(self, p, waddle):
        s = self.s
        with s.move(p.lean * 0.9 + waddle * 0.5, p.bob + self.by_pose(0, strike=2, follow=2)):
            # Ogromne rogi z karbami.
            for side, tones, x in ((1, (1, 2, 3), 12), (-1, (2, 3, 4), -8)):
                s.tube([(x, -41, 6.4), (x + side * 7, -42, 5.8), (x + side * 11.6, -47, 4.6), (x + side * 11, -53.4, 2.8), (x + side * 8.6, -57.4, 0.9)], "horn", tones)
                for k in ("4.4 -42", "8.6 -43.4", "11 -46.6", "11.4 -50"):
                    kx, ky = map(float, k.split())
                    s.dots([(x + side * kx, ky), (x + side * kx, ky + 1)], "horn", 1)
            for side, x in ((1, 12.4), (-1, -8.4)):
                s.blob([(x, -38), (x + side * 7.4, -38.6), (x + side * 3, -33.6), (x, -32.6)], "demon", (2, 3) if side > 0 else (3, 4))
            s.blob("-9 -31, -9.6 -38, -6.4 -44, 2 -45.6, 10.4 -44, 13.6 -38, 13 -31, 9 -27, 2 -25.6, -5 -27", "demon", (3, 4, 5), puff=8)
            # Płonące brwi, żółte ślepia, kartoflowaty nos i szeroki wyszczerz.
            s.stamp("""
                .k......k.
                .kk....kk.
                wyyk..kyyw
                yyky..yyky
                .yy....yy.
            """, -3, -41, {"k": ("ink", 0), "y": ("ink", 1), "w": ("ink", 2)})
            flick = p.i % 2
            s.flame(-2, -40, 4.4, 4 + flick, "fire", (1, 2, 3), -0.6)
            s.flame(6.4, -40, 4.4, 5 - flick, "fire", (1, 2, 3), 0.6)
            s.blob("-1 -35, 2.4 -37.4, 6 -35, 5.4 -32.6, 2.4 -32, -0.4 -32.8", "demon", (4, 5, 6), puff=3)
            mouth = s.blob("-6 -32.4!, -3 -31.4, 2.4 -31, 8 -31.4, 11 -32.6!, 9 -28.6, 2.6 -27.4, -4 -28.6", "tooth", (3,), edge=0)
            s.line("-5 -30, 2.4 -29, 10 -30", "tooth", 1, clip=mouth)
            for x in (-3, 0, 3, 6, 8.6):
                s.line([(x, -32), (x, -28)], "tooth", 1, clip=mouth)
            s.tube("-5.4 -30 2, -6.4 -34 1", "tooth", (2, 3), edge=0)
            s.tube("10.6 -30 2, 11.4 -34 1", "tooth", (2, 3), edge=0)
            self.hat(p)

    def hat(self, p):
        """Za mały kapelusz ledwo trzyma się między rogami."""
        s = self.s
        with s.move(2, -45, turn=-4 + p.sway * 3):
            s.poly("-5.4 0!, -5 -5.4!, -3 -7!, 3 -7!, 5 -5.4!, 5.4 0!", "straw", (3, 4), puff=3)
            s.tube("-5 -1.4 2, 0 -0.8 2, 5 -1.4 2", "band", (2, 3), edge=None)
            s.blob("-9.4 -0.4!, -5 0.2, 5 0.2, 9.4 -0.8!, 6 2.4, 0 3, -6 2.4", "straw", (2, 3, 4), puff=2)
            s.dots("-9.6 0.6, 9 0.4, -2 -8, 1 -8", "straw", 4)
            s.dots("-4 -3, -2 -3, -3 -4, -3 -2", "flower", 2)
            s.dots("-3 -3", "gold", 5)

    def shears(self, hand, turn, spread):
        """Nożyce do żywopłotu: dwa ostrza na śrubie i drewniane uchwyty."""
        s = self.s
        with s.move(*hand, turn=turn):
            for side, tones in ((1, (2, 3)), (-1, (3, 4))):
                with s.move(turn=side * spread, about=(0, -6)):
                    s.tube([(side * 1.6, 5, 2.0), (-side * 0.4, -5, 2.0)], "wood", (2, 3, 4))
                    s.poly([(0, -5), (-side * 2.4, -8), (-side * 3, -15), (-side * 0.2, -23), (side * 0.6, -14)], "steel", tones, puff=2)
                    s.line([(-side * 0.2, -8), (-side * 0.2, -20)], "steel", 5)
            s.ball(0, -6, 1.6, 1.6, "gold", (3, 4))

    def swipe(self, grip, p):
        """Ognisty ślad sekatora."""
        s, (x, y) = self.s, grip
        if p.name == "strike":
            s.arc(x - 12, y + 2, 34, -88, 2, 8, "fire", (1, 2, 3, 4))
            s.dots([(x + 20, y - 24), (x + 26, y - 14), (x + 8, y - 34), (x + 27, y + 4)], "fire", 3)
        else:
            s.arc(x - 12, y - 2, 34, -36, 14, 3, "fire", (0, 1))
            s.dots([(x + 19, y - 24), (x + 25, y - 12), (x + 26, y - 2)], "fire", 2)


class Bodyguard(Fighter):
    """Potężny, bardzo szeroki ork w grubym granatowym płaszczu: ciemne okulary, kły, słuchawka i nabijana maczuga."""

    palette = palette(portrait_bodyguard, "shirt", "tie", "glass", "tusk", "gold", "scar",
                      skin="122410 284820 42703a 62943e 8cba56 b4d878 daf0a8", suit="0a0e20 182038 28345a 3c4c78 586a98 8092ba",
                      hair="0a080e 1c1824 342e3e 544a5e", club="1c1008 4a2c18 7c5028 a8763c cc9c5c", steel="1c2430 5c6c7c a8b8c4 f0f8ff",
                      shoe="08080c 181820 30303c 50505e", wire="a8b0b8 e8f0f4", smear="98a8d8 dce4ff ffffff")
    glow = ("smear",)
    size = (136, 78)
    zoom = 0.88
    pivot = (68, 69)
    shadow = (40, 10)
    hip = -11
    thigh = 5.2
    shin = 4.8
    stride = 1.5

    def draw(self):
        s, p = self.s, self.pose
        sway = {"contact": (2, -2)[p.i // 2]}.get(p.name, 0)
        far = self.by_pose((23 + p.swing, -13), windup=(25, -42), strike=(25, -18), follow=(24, -15), recover=(23, -13))
        near = self.by_pose((-22 - p.swing * 2, -11), windup=(-20, -20), strike=(-19, -17), follow=(-20, -14), recover=(-22, -12))
        aim = self.by_pose(14 + p.swing * 4, windup=-44, strike=86, follow=98, recover=40)
        with s.move(sway * 0.5, 0, sway * 0.7, (0, -4)), self.body():
            if p.name != "windup":
                self.sleeve((15, -28), far, (1, 2, 3), (2, 3, 4), -1)
            grip = s.at(*far)
        for foot, hip, tones in ((p.far, 6, (1, 2)), (p.near, -6, (1, 2, 3))):
            x = foot.x * self.stride + (3.4 if hip > 0 else -3.4)
            s.tube([(hip, -12, 9), (x, -foot.lift - 4, 7)], "suit", tones, smooth=False)
            s.blob([(x - 4.4, -foot.lift - 0.4), (x - 4, -foot.lift - 4.4), (x + 2, -foot.lift - 4.6), (x + 7.4, -foot.lift - 2.4), (x + 7.4, -foot.lift - 0.4)], "shoe", tones, puff=3)
        with s.move(sway * 0.5, 0, sway * 0.7, (0, -4)), self.body():
            self.coat(p)
        self.face(p, sway)
        if p.name == "windup":
            with self.body():
                self.sleeve((15, -30), far, (1, 2, 3), (2, 3, 4), 1)
        if p.name == "strike":
            s.arc(grip[0] - 14, grip[1] + 2, 38, -96, 4, 9, "smear", (0, 1, 2))
        elif p.name == "follow":
            s.arc(grip[0] - 14, grip[1] - 2, 37, -36, 18, 3, "smear", (0, 1))
        self.club(grip, aim)
        if p.name == "strike":
            x, y = grip[0] + 23, grip[1] + 2
            self.flash(x + 2, y + 2, 8, "smear", (1, 2), rays=5, turn=10)
            s.dots([(x + 10, y - 8), (x + 8, y + 9), (x - 2, y - 13)], "smear", 2)
        with s.move(sway * 0.5, 0, sway * 0.7, (0, -4)), self.body():
            s.ball(*far, 4.0, 3.8, "skin", (3, 4, 5))
            for k in (-1.6, 0.4, 2.2):
                s.line([(far[0] - 2.4, far[1] + k), (far[0] + 2.6, far[1] + k)], "skin", 2)
            self.sleeve((-16, -28), near, (2, 3, 4), (3, 4, 5), 1)

    def coat(self, p):
        """Gruby płaszcz z szerokimi barami i klapami, pod nim koszula i czerwony krawat."""
        s, w = self.s, p.sway
        body = s.blob(f"-15 -36, -21 -32, -22 -25, -18 -16, {-18 - w} -8!, -6 -6.4, 6 -6.4, {18 - w * 0.5} -8!, 18.4 -16, 22 -25, 20.6 -32, 15 -36, 0 -38", "suit", (2, 3, 4), puff=9)
        s.poly("-3.4 -37!, 8.4 -37!, 3.4 -20!", "shirt", (2, 3), edge=None)
        s.poly("1.4 -34.6!, 4.6 -34.6!, 4 -32!, 5.4 -24!, 3.2 -20.6!, 1 -24!, 2.2 -32!", "tie", (2, 3, 4), edge=0)
        # Klapy i zapięcie.
        s.poly("-8 -36!, -3.6 -37!, 3.4 -20!, 1 -18.6!, -6 -27!, -8.6 -28.4!, -7 -30!", "suit", (3, 4), edge=0)
        s.poly("12.6 -36!, 8.6 -37!, 3.4 -20!, 5 -18.6!, 10.6 -27!, 13 -28.6!, 11.4 -30.4!", "suit", (2, 3), edge=0)
        s.line(f"3.4 -19, {3.4 - w * 0.4} -7", "suit", 0, clip=body)
        s.dots("1 -16, 1 -12, 6 -16, 6 -12", "gold", 3)
        s.line("-15 -14, -9 -13", "suit", 1)
        s.line("11 -13, 16 -14", "suit", 1)
        s.crease(f"-12 -12, {-12 - w} -7.6", -1, body)
        s.line("-12 -27, -9 -27.6", "shirt", 3)

    def sleeve(self, shoulder, hand, tones, skin, side):
        s = self.s
        elbow = self.arm(shoulder, hand, 8.6, ("suit", tones), ("suit", tones), bones=(9, 9), side=side)
        dx, dy = hand[0] - elbow[0], hand[1] - elbow[1]
        length = math.hypot(dx, dy) or 1
        ux, uy = dx / length, dy / length
        s.tube([(hand[0] - ux * 2.4 - uy * 2.6, hand[1] - uy * 2.4 + ux * 2.6, 2), (hand[0] - ux * 2.4 + uy * 2.6, hand[1] - uy * 2.4 - ux * 2.6, 2)], "shirt", (2, 3), edge=None)
        s.ball(hand[0] + ux * 1.4, hand[1] + uy * 1.4, 4.2, 4.0, "skin", skin)
        for k in (-1.4, 0.8, 2.8):
            s.line([(hand[0] + k, hand[1] + 1.6), (hand[0] + k, hand[1] + 4)], "skin", skin[0] - 1)

    def face(self, p, sway):
        s = self.s
        with s.move(p.lean * 0.9 + sway * 0.5, p.bob + self.by_pose(0, strike=2, follow=1)):
            for side, x, tones in ((1, 11.6, (2, 3, 4)), (-1, -7, (3, 4, 5))):
                s.blob([(x, -43.6), (x + side * 7.6, -45.4), (x + side * 5.4, -40), (x, -36.6)], "skin", tones)
            # Kwadratowa głowa z ciężką szczęką zamiast szyi.
            s.blob("-7.6 -44, -6.6 -49, -2 -51, 6 -51, 11 -49, 12 -44, 13 -37, 10.4 -32.4, 3 -30.6, -5 -32.4, -8.4 -37", "skin", (3, 4, 5), puff=7)
            s.blob("-7.4 -44!, -8 -49.6, -4 -52.8, 3 -53.6, 9 -52.6, 12.4 -49, 11.8 -44.6!, 10 -48!, 3 -49.4, -5 -48!", "hair", (1, 2, 3), puff=2)
            s.line("9.6 -47.6, 8 -45, 9.4 -43.6", "scar", 1)
            # Ciemne okulary z refleksem.
            s.line("-7.4 -43.6, 12 -43.6", "glass", 0)
            s.stamp("""
                kkkkkkkkkkkkk
                kkkbwk.kkkbwk
                kkbwkk.kkbwkk
                kbwkkk.kbwkkk
                .kkkk...kkkk.
            """, -4, -44, {"k": ("glass", 1), "b": ("glass", 3), "w": ("glass", 5)})
            s.blob("1 -38.8, 3 -40.4, 6 -38.8, 5.6 -36.8, 3.2 -36.4, 1 -36.8", "skin", (4, 5, 6), puff=3)
            s.line("-4.6 -34.4, 2.6 -35, 10.4 -34.4", "skin", 1)
            s.line("-2 -32.6, 7 -32.6", "skin", 2)
            for x, y in ((-3.4, 0), (8.6, 0)):
                s.tube([(x, -33.4, 2.6), (x + 0.2, -38.4, 1.2)], "tusk", (2, 3, 4), edge=0)
            s.line("-5 -35, -2.6 -35", "gold", 4)
            # Skręcony kabelek słuchawki.
            s.ball(12.4, -40.4, 1.4, 1.4, "glass", (2, 3))
            s.dots("13 -38, 14 -37, 13 -36, 14 -35, 13 -34", "wire", 1)

    def club(self, hand, turn):
        """Maczuga z okutą, nabijaną kolcami głowicą."""
        s = self.s
        with s.move(*hand, turn=turn):
            s.tube("0 7 2.6, 0 -4 2.8, 0 -12 5, 0 -19 7.4, 0 -24 7", "club", (2, 3, 4), puff=3)
            s.line("-1 -3, -1.6 -12", "club", 4)
            for y in (-13.6, -20.6):
                s.tube([(-3.4, y, 1.7), (3.4, y, 1.7)], "steel", (1, 2), edge=None)
            for x, y in ((-4, -17), (4, -17), (-4, -24), (4, -24), (0, -28)):
                side = (x > 0) - (x < 0)
                s.poly([(x - (0 if side else 1.4), y - (1.4 if side else 0)), (x + side * 3, y - (0 if side else 3.4)), (x + (0 if side else 1.4), y + (1.4 if side else 0))], "steel", (2, 3))
            s.tube("0 7 3.4, 0 8 3.4", "steel", (1, 2))


CHARACTERS = {
    "goblin_steward": Steward,
    "pushover": Pushover,
    "diver": Diver,
    "zombie_porter": Porter,
    "keen_gardener": Gardener,
    "bodyguard": Bodyguard,
}
