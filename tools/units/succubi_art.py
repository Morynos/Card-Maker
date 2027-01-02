"""Modele sześciu Sukubów. Barwy pochodzą z palet portretów w tools/cards, więc model i karta to ta sama postać."""


from fighter import Fighter, palette

import portrait_brawler
import portrait_fire
import portrait_frost
import portrait_hunter
import portrait_mother
import portrait_tavern


class Brawler(Fighter):
    """Atletka w gardzie: czerwona skóra, dzikie czarne włosy, owinięte przedramiona i ćwiekowane rękawice."""

    palette = palette(portrait_brawler, "horn", "wing", "leather", "wrap", "steel",
                      skin="4a1420 7c2430 a83c44 c8544c e07058 f29474 ffc09a",
                      hair="170d18 2a1c28 43303c 5e4652 7c6068", shirt="120e14 26212a 3c343e 544a54 6e626a",
                      bone="1e1018 42242e 6a3c46 8c5a60", ink="1c0c12 ffe060 fff6ec", smear="ffb648 ffe48a fffbe0")
    glow = ("smear",)
    FACE = """
        .stttffs.
        stkkftkk.
        tfiyffiyf
        ttffffffs
        .swwwwwf.
        ..swwws..
    """
    INK = {"s": ("skin", 3), "t": ("skin", 4), "f": ("skin", 5), "k": ("hair", 0), "i": ("ink", 0), "y": ("ink", 1), "w": ("ink", 2)}

    def draw(self):
        s, p = self.s, self.pose
        skin, wrap = ("skin", (3, 4, 5)), ("wrap", (2, 3, 4))
        near, far = self.by_pose(
            ((4.5 - p.swing * 2, -18 + p.swing), (10.5 + p.swing * 1.5, -20.5 - p.swing)),
            inhale=((4.5, -18.5), (10.5, -21)), hold=((4.5, -17.5), (10.5, -20)), exhale=((4.5, -17.5), (10.5, -20)),
            windup=((-9, -18), (7, -21)), strike=((15, -21), (1, -19)), follow=((13, -19), (2, -19)), recover=((7, -18), (9, -20)),
        )
        with self.body():
            f = p.flap * 2.5
            self.wing((3, -18), (13, -30 - f), [(20, -25 - f), (18, -16 - f * 0.6), (11, -13)], "wing", "bone", (1, 2), claw="horn", dip=0.2)
            self.wing((-3, -18), (-13, -31 - f), [(-22, -26 - f), (-20, -16 - f * 0.6), (-13, -11 - f * 0.3)], "wing", "bone", (2, 3, 4), claw="horn", dip=0.2)
            self.arm((4, -19), far, 2.8, ("skin", (2, 3, 4)), ("wrap", (1, 2, 3)), fist=("leather", (1, 2, 3), 2.5))
        self.leg(p.far, 2, 3.6, "shirt", (1, 2, 3), "leather", (1, 2), boot_height=3.2, toe=2.4, boot_width=2.8)
        self.leg(p.near, -1.8, 3.8, "shirt", (2, 3, 4), "leather", (2, 3, 4), boot_height=3.2, toe=2.4, boot_width=3)
        with self.body():
            # Tułów: barki szersze od bioder, czarny top i pasy na krzyż.
            s.blob("-5.5 -20, 0 -21.5, 5 -20, 4.4 -15.5, 3.4 -11.6, -3.4 -11.6, -4.2 -15.5", *skin)
            top = s.blob("-3.6 -19!, 0.8 -17.4, 4 -19!, 4.4 -15.5, 3.6 -11.4, -3.6 -11.4, -4.2 -15", "shirt", (2, 3, 4), edge=1)
            s.line("-3.4 -18.6, 4 -13.4", "leather", 4, top)
            s.line("4 -18, -4 -13", "leather", 3, top)
            s.tube("-3.6 -11.6 1.6, 3.6 -11.6 1.6", "leather", (3,), edge=None)
            s.dots("0 -12, 1 -12", "steel", 4)
        with self.head(self.by_pose(0, windup=-1, strike=1)):
            self.hair_back()
            s.tube("1 -21.5 3, 1.2 -19.6 3", "skin", (3,), edge=None)
            s.blob("-4 -29, 0 -33, 5 -32, 6.6 -28, 6 -24, 3 -21.2, 0 -21.6, -3 -24.5", "skin", (3, 4, 5))
            s.stamp(self.FACE, -2, -28, self.INK)
            self.hair_front()
        if p.name == "strike":
            s.arc(4, -18, 18, -66, 4, 5, "smear", (0, 1, 2), squash=0.85)
        with self.body():
            self.arm((-4.2, -18.6), near, 3.2, skin, wrap, fist=("leather", (2, 3, 4), 2.7))
            s.dots([(near[0] + 2, near[1] - 1.5), (near[0] + 2.4, near[1] + 0.5)], "steel", 4)
        if p.name == "strike":
            for line, tone in (("23 -19, 29 -19", 2), ("22 -23, 26 -26", 1), ("22 -15, 26 -12", 1)):
                s.line(line, "smear", tone)
        elif p.name == "follow":
            s.arc(4, -18, 17, -30, 0, 1.6, "smear", (0, 1), squash=0.85)
            for line in ("22 -24, 24 -26", "22 -14, 24 -12"):
                s.line(line, "smear", 0)

    def hair_back(self):
        s, w = self.s, self.pose.sway * 1.2
        s.blob(f"-1 -35, 5 -34, 7 -30, 4 -26, 0 -20, {-5 - w} -16!, -5.4 -19, {-9 - w} -18!, -7.4 -22, {-11 - w} -23!, -8 -26, -10 -30!, -6.5 -32, -6 -36!, -3.4 -35",
               "hair", (1, 2, 3), puff=5, slope=0.3)

    def hair_front(self):
        s = self.s
        s.blob("-5 -25, -6 -30, -3 -34, 2 -35.4, 6 -33, 7.4 -29!, 5 -30.4, 4 -28.4!, 2.4 -30.6, 0.6 -28!, -1 -30, -2.6 -26!, -3.4 -23!", "hair", (2, 3, 4), puff=4)
        for x, lean, tones in ((5, 1.6, (2, 3, 4)), (-2.5, -1.6, (3, 4))):
            s.tube(f"{x} -33 3.4, {x + lean * 1.3} -36 2.8, {x + lean * 1.1} -39 1.8, {x + lean * 0.5} -41.4 0.9", "horn", tones)
            s.dots(f"{x + lean * 0.5} -41.4, {x + lean * 0.9} -40.2", "horn", 6)


class Mother(Fighter):
    """Królowa: wyższa od reszty, wielkie zakręcone rogi ze złotem, rozłożyste skrzydła i złoto-karmazynowa szata."""

    palette = palette(portrait_mother, "horn", "gold", "gem", "wing", "bone",
                      skin="4c1032 861e4c b43a68 d4567e ea7898 fa9eb2 ffc8d0", hair="140c18 241828 3a2a40 54405a 74607a",
                      velvet="2c0a18 54142a 7c1c38 a42c48 c84a5c", armor="15101c 282032 40364c 5c5068 7e7288 a296a8",
                      magic="5a22a0 9a50f0 cc9cff fbf4ff", ink="1c0a24 b07cff fdf8ff")
    glow = ("magic",)
    size = (112, 84)
    pivot = (56, 77)
    shadow = (26, 8)
    hip = -18
    stride = 0.9
    FACE = """
        .sttttttf.
        skkkttkkkf
        tkwwkfkwwf
        ttywyffywf
        tttfffffff
        .ttfffffs.
        .stflllfs.
        ..stfffs..
    """
    INK = {"s": ("skin", 3), "t": ("skin", 4), "f": ("skin", 5), "k": ("ink", 0), "y": ("ink", 1), "w": ("ink", 2), "l": ("skin", 1)}

    def draw(self):
        s, p, f = self.s, self.pose, self.pose.flap * 3
        near, far = self.by_pose(
            ((-10 - p.swing * 1.5, -19), (11 + p.swing, -27)),
            inhale=((-10, -19), (11, -28)), hold=((-10, -18), (11, -26)), exhale=((-10, -18), (11, -26)),
            windup=((-3, -47), (9, -42)), strike=((17, -31), (12, -26)), follow=((15, -29), (12, -24)), recover=((7, -24), (11, -25)),
        )
        with self.body():
            self.wing((3, -29), (16, -51 - f), [(28, -45 - f * 1.4), (28, -29 - f), (21, -18 - f * 0.5), (11, -15)], "wing", "bone", (1, 2, 3), claw="gold", dip=0.22, width=2.2)
            self.wing((-4, -29), (-17, -52 - f), [(-30, -45 - f * 1.4), (-30, -28 - f), (-23, -16 - f * 0.5), (-12, -13)], "wing", "bone", (2, 3, 4), claw="gold", dip=0.22, width=2.2)
            self.hair_back()
            self.arm((5, -29), far, 3.0, ("armor", (2, 3)), ("skin", (2, 3, 4)), bones=(6.5, 6.5), fist=("skin", (3, 4), 1.9))
        for foot, x in ((p.far, 1), (p.near, 0)):
            s.tube([(foot.x * 0.9 + x, -foot.lift - 1.3, 2.6), (foot.x * 0.9 + x + 2.6, -foot.lift - 1.2, 2.2)], "armor", (2, 3))
        self.robe()
        with self.body():
            # Gorset ze zbroi z klejnotem i dekolt w złocie.
            s.blob("-5.5 -30, 0 -32, 5.5 -30, 5 -25, 3.6 -19.5, -3.6 -19.5, -5 -25", "armor", (2, 3, 4))
            s.blob("-2.6 -31.6!, 3.4 -31.6!, 2.2 -28.6, 0.8 -27!, -1.2 -28.6", "skin", (4, 5), edge=None)
            s.line("-3.4 -31, 0.6 -26.4, 4.4 -31", "gold", 4)
            s.poly("-1.6 -25!, 2.6 -25!, 2.2 -19!, -1.2 -19!", "velvet", (3, 4), edge=None)
            s.dots("0 -25, 1 -25, 0 -24, 1 -24", "gem", 3)
            s.dots("0 -25", "gem", 4)
            s.tube("-4 -19.4 1.8, 4 -19.4 1.8", "gold", (3, 4), edge=1)
        with self.head(self.by_pose(0, strike=1)):
            self.face()
        with self.body():
            self.pauldron(5.6, -29.5, (2, 3), 1)
            self.arm((-5.4, -29), near, 3.2, ("armor", (2, 3, 4)), ("skin", (3, 4, 5)), bones=(6.5, 6.5), fist=("skin", (4, 5), 2.1))
            self.pauldron(-6, -29.5, (2, 3, 4), -1)
            hand = s.at(*near)
            palm = s.at(*far)
        self.magic(hand, palm)

    def robe(self):
        mask, point = self.gown(-20, 4, 10.5, "velvet", (2, 3, 4), trim=("gold", 4), folds=(0.16, 0.34), puff=6)
        # Ciemne poły płaszcza po bokach karmazynowego środka, rozdzielone złotem.
        for a, b, tones in ((0.0, 0.26, (2, 3, 4)), (0.86, 1.0, (2, 3))):
            self.s.poly([point(a, 0), point(b, 0), point(b, 1.1), point(a - 0.05 if a == 0 else a + 0.2, 1.1)], "armor", tones, edge=None, clip=mask, puff=3)
        for u in (0.28, 0.86):
            self.s.line([point(u, 0), point(u, 1)], "gold", 3, mask)
        self.s.line([(x, y - 0.6) for x, y in (point(u, 1) for u in (0.03, 0.3, 0.5, 0.7, 0.97))], "gold", 4, mask)
        for v in (0.3, 0.55):
            self.s.dots([point(0.57, v)], "gold", 4)

    def pauldron(self, x, y, tones, side):
        s = self.s
        s.ball(x, y, 3.6, 3.0, "armor", tones)
        s.line([(x - 3, y + 1.8), (x, y + 2.6), (x + 3, y + 1.8)], "gold", 3)
        s.poly([(x + side * 0.4 - 1.2, y - 2), (x + side * 3.4, y - 6.4), (x + side * 0.4 + 1.6, y - 1.6)], "gold", (4,), edge=1)

    def hair_back(self):
        w = self.pose.sway * 1.4
        self.s.blob(f"-6 -47, 0 -49, 6 -47, 8 -40, 8.4 -32, {7 - w * 0.5} -25!, 4 -28, -4 -28, {-7 - w} -19!, {-9.6 - w * 0.6} -28, -8.6 -38", "hair", (1, 2, 3), puff=5)

    def face(self):
        s, w = self.s, self.pose.sway
        s.tube("0.4 -34 3.4, 0.6 -31 3.4", "skin", (3, 4), edge=None)
        for points in ("-5 -39!, -10.6 -42.4!, -5.4 -36.4!", "6.4 -39!, 11 -42!, 6.4 -36.6!"):
            s.poly(points, "skin", (4, 5))
        s.blob("-5.4 -42, -1 -47, 5 -46.4, 7.2 -41, 6.4 -36.8, 3.2 -33.4, 0.4 -33.4, -3.8 -36.6", "skin", (3, 4, 5))
        s.stamp(self.FACE, -2, -42, self.INK)
        # Włosy z przedziałkiem i dwa kosmyki opadające na gorset.
        s.blob("-6.6 -36, -7.4 -42, -4.4 -48, 1.4 -49.4, 6.6 -47.4, 8.2 -42, 7.8 -36, 6.8 -40, 4.8 -43.4, 1.4 -45!, -1.6 -43.6, -3.4 -40, -4 -35", "hair", (2, 3, 4), puff=4)
        s.tube(f"-6 -38 3, -7 -32 3, {-6.4 - w} -25 1.4", "hair", (2, 3, 4))
        # Diadem i rogi jak u barana ze złotymi okuciami.
        s.line("-3.4 -43.6, 1.6 -45, 6.6 -43.4", "gold", 4)
        s.dots("1 -45, 2 -45, 2 -46", "gem", 3)
        s.dots("1 -46", "gem", 4)
        for side, x, tones in ((1, 5.4, (2, 3, 4)), (-1, -3.8, (3, 4, 5))):
            path = [(x, -47.4, 4.4), (x + side * 3.6, -52, 4.6), (x + side * 9, -52, 4.0), (x + side * 11.6, -47, 3.2), (x + side * 9.6, -42.6, 2.2), (x + side * 7, -43, 1.2)]
            s.tube(path, "horn", tones)
            for cx, cy, dx, dy in ((x + side * 1.8, -50, 1.6, -1.8), (x + side * 11.4, -46.6, 1.8, 0.2)):
                s.line([(cx - dx, cy + dy * side), (cx + dx, cy - dy * side)], "gold", 4)
                s.line([(cx - dx, cy + 1 + dy * side), (cx + dx, cy + 1 - dy * side)], "gold", 3)
            for cx, cy in ((x + side * 5, -52.8), (x + side * 8, -52.6), (x + side * 10.6, -50)):
                s.crease([(cx - 0.5, cy - 1.5), (cx + 0.5, cy + 1.5)], -1)
        s.dots("-8 -35, 9 -35", "gold", 4)
        s.dots("-8 -34, 9 -34", "gem", 3)

    def magic(self, hand, palm):
        s, name, i = self.s, self.pose.name, self.pose.i
        if name == "windup":
            s.ball(hand[0] + 5, hand[1] - 7, 4.6, 4.6, "magic", (0, 1, 2), edge=None)
            s.ball(hand[0] + 4.2, hand[1] - 8, 1.8, 1.8, "magic", 3, edge=None)
            s.dots([(hand[0] - 3, hand[1] - 9), (hand[0] + 12, hand[1] - 11), (hand[0] + 11, hand[1] - 2), (hand[0] - 1, hand[1] - 14)], "magic", 2)
        elif name == "strike":
            self.flash(hand[0] + 7, hand[1] - 0.5, 11, "magic", (0, 1, 2), turn=8)
            s.ball(hand[0] + 7, hand[1] - 0.5, 3.4, 3.4, "magic", 3, edge=None)
            s.dots([(hand[0] + 13, hand[1] - 9), (hand[0] + 16, hand[1] + 6), (hand[0] + 4, hand[1] - 11)], "magic", 2)
        elif name == "follow":
            self.flash(hand[0] + 5, hand[1], 5, "magic", (0, 1), turn=45)
            s.dots([(hand[0] + 12, hand[1] - 5), (hand[0] + 14, hand[1] + 3), (hand[0] + 7, hand[1] - 9)], "magic", 1)
        else:
            # Kula mocy nad otwartą dłonią; pulsuje w spoczynku.
            r = 2.4 + (0.5 if i in (1, 2) else 0)
            s.ball(palm[0] + 1, palm[1] - 5, r, r, "magic", (1, 2), edge=None)
            s.dots([(palm[0] + 0.4, palm[1] - 6)], "magic", 3)
            s.dots([(palm[0] - 2 + i * 1.6, palm[1] - 10 + i % 2 * 2)], "magic", 2)


class Hunter(Fighter):
    """Łowczyni: oliwkowy kaptur z rożkami, leśny płaszcz, blada różowa twarz i sztylet chowany za plecami."""

    palette = palette(portrait_hunter, "wing", "bone", "linen", "vest", "strap", "steel", horn="1e1016 3e2630 644650 8c6a72 b49498",
                      skin="56202f 8c4258 b8647a d88698 eca6b0 f8c6c8 ffe4de", hair="10101c 1c1c2a 2e2e40 464658 66667a",
                      hood="1a1f10 313a1c 4a552a 667236 869044 a8a860", cape="10201a 1e3a28 2c5238 407048 5c8c58",
                      patch="2c1a0e 503e1e 745c2e 987c42 bc9c58", ink="161420 8a98a8 ffffff", smear="8ca6b2 d4e6ec ffffff")
    glow = ("smear",)
    FACE = """
        sttffff.
        tkkffkkf
        tkiffkif
        ttfffffs
        .tfllfs.
        ..tffs..
    """
    INK = {"s": ("skin", 3), "t": ("skin", 4), "f": ("skin", 5), "k": ("ink", 0), "i": ("ink", 1), "l": ("skin", 2)}

    def draw(self):
        s, p = self.s, self.pose
        near, far = self.by_pose(
            ((-4 - p.swing * 2.6, -12), (7 + p.swing * 2.4, -13)),
            inhale=((-4, -12.4), (7, -13.4)), windup=((-8, -25), (10, -19)), strike=((14, -20), (-1, -13)), follow=((13, -17), (0, -13)), recover=((6, -14), (5, -13)),
        )
        f, w = p.flap * 1.6, p.sway
        with self.body():
            self.wing((-2, -17), (-12, -22 - f), [(-18, -17 - f), (-15, -9 - f * 0.5), (-9, -7)], "wing", "bone", (2, 3, 4), dip=0.2)
            # Peleryna za plecami, rozwiewana krokiem.
            s.blob(f"-4 -20!, 4 -20!, 4 -10, {1 - w} -4, {-4 - w * 2} -2.4!, {-5 - w * 2} -4, {-9 - w * 2.6} -2.6!, {-8 - w} -10, -6.6 -16", "cape", (2, 3, 4), puff=5)
            s.crease(f"-3 -16, {-5 - w * 1.6} -5", -1)
            self.arm((3.6, -18.6), far, 2.5, ("linen", (2, 3)), ("linen", (2, 3)), fist=("skin", (3, 4), 1.6))
        self.leg(p.far, 1.8, 3.0, "vest", (1, 2), "strap", (1, 2), boot_height=5.4, toe=2.2, boot_width=2.8)
        self.leg(p.near, -1.6, 3.2, "vest", (2, 3, 4), "strap", (2, 3), boot_height=5.4, toe=2.3, boot_width=3)
        with self.body():
            s.blob("-4.4 -19.4, 0 -20.6, 4.4 -19.4, 3.8 -15, 3.8 -10, -3.8 -10, -3.8 -15", "vest", (2, 3, 4))
            s.crease("1.4 -18, 1.4 -10", -1)
            s.tube("-3.6 -12.6 1.6, 3.6 -12.6 1.6", "strap", (3,), edge=None)
            s.dots("1 -13, 2 -13", "steel", 3)
            held = s.at(*near)
        if p.name in ("rest", "inhale", "hold", "exhale", "contact", "pass", "recover"):
            self.dagger(held, 196 if p.name != "recover" else 30)
        elif p.name == "windup":
            self.dagger(held, 250)
        with self.head():
            self.hood()
        with self.body():
            # Postrzępiony brązowy karczek na ramionach.
            s.blob("-5.8 -18.4, -3 -21, 2 -21.4, 5.6 -19, 6 -15.6!, 4 -16.6, 2.4 -14.2!, 0.6 -16, -1.6 -13.8!, -3.4 -15.8, -6 -14!", "patch", (2, 3, 4), puff=3.5)
            self.arm((-4, -18), near, 2.7, ("linen", (2, 3, 4)), ("linen", (2, 3, 4)), fist=("skin", (4, 5), 1.7))
            s.ball(-4, -18.4, 2.2, 2.0, "patch", (3, 4), edge=None)
            hand = s.at(*near)
        if p.name == "windup":
            self.flash(held[0] - 3, held[1] - 9, 3.5, "smear", (1, 2))
        elif p.name == "strike":
            s.arc(3, -19, 16, -58, -14, 2.6, "smear", (0, 1))
            self.flash(hand[0] + 4, hand[1], 6, "smear", (0, 1, 2))
            for y, far_x, tone in ((-4, 9, 1), (0, 13, 2), (4, 9, 1)):
                s.line([(hand[0] + 6, hand[1] + y), (hand[0] + far_x, hand[1] + y)], "smear", tone)
        elif p.name == "follow":
            s.line([(hand[0] + 5, hand[1] - 3), (hand[0] + 8, hand[1] - 3)], "smear", 0)
            s.line([(hand[0] + 6, hand[1]), (hand[0] + 11, hand[1])], "smear", 1)

    def dagger(self, hand, angle):
        s = self.s
        with s.move(*hand, turn=angle):
            s.tube("-1.6 0 1.4, 1.4 0 1.4", "strap", (3,))
            s.poly("2 -1.5!, 8 -1.2!, 11 0!, 8 1.2!, 2 1.5!", "steel", (3,))
            s.line("2 -0.4, 9 -0.4", "steel", 4)
            s.line("1.6 -2.2, 1.6 2", "horn", 4)

    def hood(self):
        s, w = self.s, self.pose.sway
        # Wnętrze kaptura i twarz w jego cieniu.
        s.blob("-6 -22, -7 -29, -4 -34, 1 -36, 5.4 -34, 6 -29, 4.6 -24, 2 -20, -3 -20", "hood", (1,))
        s.blob("-2.6 -30, 1 -33, 5.6 -31.6, 6.8 -27.4, 6 -24, 3.4 -21.4, 1 -21.6, -1.8 -24.6", "skin", (3, 4, 5))
        s.stamp(self.FACE, -1, -28, self.INK)
        s.blob("-3.6 -23, -3.4 -30, 0 -33.6, 5 -33, 7.4 -29!, 5 -30.6, 3.6 -27.4!, 2 -30.2, 0 -28!, -1.4 -26, -1.8 -20!", "hair", (1, 2, 3), puff=3)
        # Płótno kaptura: miękki czub odchylony do tyłu.
        s.blob(f"-1.4 -20.6, -5.6 -20, -8.4 -24, {-11 - w} -25.4!, -9.4 -30, -6.6 -34.6, -1.6 -37.2, 3.4 -36.8, 7 -33.8, 8.4 -29!, 5.6 -31.6, 1.6 -32.4, -1.6 -30.4, -3 -26", "hood", (2, 3, 4, 5), puff=4)
        s.crease("-5.4 -22, -6 -27, -4 -32.6", -1)
        s.crease("-1.4 -31.4, 1.8 -33.4, 6 -32.6", -1)
        for x, lean, tones in ((5.4, 1.4, (2, 3)), (-0.6, -1.2, (3, 4))):
            s.tube(f"{x} -34.4 2.8, {x + lean} -37.4 2.2, {x + lean * 0.7} -40 1.0", "horn", tones)


class Frost(Fighter):
    """Wędkarka: błękitna skóra, długie białe włosy, kryształowe rogi i skrzydła, futro i wędka na ramieniu."""

    palette = palette(portrait_frost, "bone", "leather", "strap", "fur", "wood", "lure",
                      hair="5a5c96 8488bc aeb4da ced4ee e8ecfa ffffff", ice="1c4a7a 2f76a6 4ea6cc 7cd0e6 b4eef6 f2ffff",
                      skin="233c7c 4a74ae 6a9cce 8abce4 a8d8f4 ccf0fe",
                      wing="1c447c 2c68a0 3f8abc 5cacd4 86cfe8", ink="14204c 1470c8 7cf0ff ffffff", smear="5cb8e0 b4eef6 ffffff")
    glow = ("smear",)
    size = (96, 72)
    pivot = (48, 66)
    FACE = """
        sttffff.
        tkkffkkf
        tikffikf
        ttfffffs
        .tfllfs.
        ..tffs..
    """
    INK = {"s": ("skin", 3), "t": ("skin", 4), "f": ("skin", 5), "k": ("ink", 0), "i": ("ink", 1), "w": ("ink", 3), "l": ("skin", 1)}

    def draw(self):
        s, p, f = self.s, self.pose, self.pose.flap * 2.5
        near, far = self.by_pose(
            ((4 + p.swing * 0.6, -16.5), (8 - p.swing * 2, -12)),
            inhale=((4, -17), (8, -12.4)), windup=((-5, -25), (1, -24)), strike=((13, -18), (10, -15)), follow=((12, -14), (9, -12)), recover=((7, -16), (8, -14)),
        )
        # Kąt wędki; w spoczynku leży na ramieniu i kołysze się z krokiem.
        angle = self.by_pose(-143 + p.sway * 2.5, windup=-148, strike=2, follow=14, recover=-70)
        with self.body():
            self.wing((3, -18), (12, -29 - f), [(19, -25 - f), (18, -17 - f * 0.6), (11, -13)], "wing", "bone", (2, 3), dip=0.2)
            self.wing((-3, -18), (-13, -30 - f), [(-22, -26 - f), (-21, -16 - f * 0.6), (-13, -11 - f * 0.3)], "wing", "bone", (2, 3, 4), dip=0.2)
            self.hair_back()
            self.arm((4, -18.6), far, 2.5, ("skin", (2, 3, 4)), ("skin", (2, 3, 4)), fist=("leather", (2, 3), 1.8))
            grip = s.at(*near)
        if p.name not in ("strike", "follow"):
            self.rod(grip, angle)
        self.leg(p.far, 1.8, 2.8, "skin", (2, 3), "leather", (1, 2), boot_height=3.6, toe=2.3, boot_width=2.8)
        self.leg(p.near, -1.6, 3.0, "skin", (3, 4, 5), "leather", (2, 3), boot_height=3.6, toe=2.3, boot_width=3)
        for foot in (p.far, p.near):  # futrzane mankiety butów
            s.tube([(foot.x - 1.2, -foot.lift - 5.2, 1.5), (foot.x + 1.2, -foot.lift - 5.2, 1.5)], "fur", (3, 4), edge=1)
        mask, point = self.gown(-12.4, 3.6, 5.6, "leather", (2, 3, 4), hem_y=-9.6, folds=(0.3, 0.7))
        s.tube([(*point(u, 1), 1.5) for u in (0.04, 0.3, 0.6, 0.96)], "fur", (4,), edge=1)
        with self.body():
            s.blob("-4.4 -19.6, 0 -21, 4.4 -19.6, 3.8 -15, 3.6 -11.6, -3.6 -11.6, -3.8 -15", "skin", (3, 4, 5))
            s.blob("-4 -18.6, 0.6 -17.8, 4 -18.6, 3.2 -14.6, 3.6 -11.4, -3.6 -11.4, -3.4 -14.6", "leather", (2, 3, 4))
            for y in (-16, -14, -12):
                s.dots([(1, y), (0 if y % 4 else 2, y + 1)], "strap", 3)
            s.tube("-3.6 -18.4 2.4, 0.6 -17.8 2.2, 3.8 -18.4 2.2", "fur", (3, 4), edge=1)
        with self.head():
            self.face()
        if p.name in ("strike", "follow"):
            self.rod(grip, angle)
        with self.body():
            self.arm((-4, -18.4), near, 2.7, ("skin", (3, 4, 5)), ("skin", (3, 4, 5)), fist=("leather", (2, 3, 4), 1.9))
            s.ball((near[0] * 2 - 4) / 3, near[1] - 0.2, 1.4, 1.5, "fur", (3, 4), edge=1)
        if p.name == "strike":
            s.arc(2, -17, 33, -92, -4, 6, "smear", (0, 1, 2), squash=0.82)
            s.dots("37 -24, 39 -14, 34 -32, 38 -6", "smear", 2)
        elif p.name == "follow":
            s.arc(2, -17, 33, -46, 6, 2.4, "smear", (0, 1), squash=0.82)
            s.dots("38 -12, 37 -24", "smear", 1)

    def rod(self, grip, angle):
        s, sway = self.s, self.pose.sway
        with s.move(*grip, turn=angle):
            bend = {"strike": -3.0, "windup": 2.0}.get(self.pose.name, 1.2)
            s.tube([(-6, 0, 1.8), (4, 0, 1.7), (17, bend * 0.3, 1.3), (28, bend, 0.9)], "wood", (3, 4))
            s.tube("-6 0 2.2, -3 0 2.2", "leather", (3,), edge=None)
            s.ball(2.6, 1.4, 1.5, 1.5, "ice", (3, 4))
            tip = s.at(28, bend)
        drop = self.by_pose((tip[0] - 1.6 - sway * 1.5, tip[1] + 13), strike=(tip[0] + 2, tip[1] + 8), follow=(tip[0] + 1, tip[1] + 5), windup=(tip[0] - 5, tip[1] + 11))
        s.line([tip, ((tip[0] + drop[0]) / 2 - sway, (tip[1] + drop[1]) / 2), drop], "ice", 4)
        s.ball(drop[0] + 0.4, drop[1] + 0.5, 1.2, 1.2, "lure", (2,))
        s.dots([(drop[0], drop[1] + 1)], "fur", 4)

    def hair_back(self):
        w = self.pose.sway * 1.6
        self.s.blob(f"-3 -34, 3 -35, 5 -28, 0 -22, -3 -18, {-5 - w * 0.6} -10!, {-7 - w} -12, {-10 - w * 1.3} -8!, {-10.6 - w} -16, -9.4 -25, -7 -31", "hair", (1, 2, 3), puff=4)
        self.s.crease(f"-6 -28, -7.4 -20, {-7.4 - w} -12", -1)

    def face(self):
        s, w = self.s, self.pose.sway
        s.tube("1 -22 2.8, 1 -20 2.8", "skin", (3,), edge=None)
        s.blob("-3.6 -29, 0 -33, 5 -32, 6.8 -28, 6 -24, 3.4 -21.4, 0.6 -21.6, -2.6 -24.6", "skin", (3, 4, 5))
        s.poly("-3.4 -26.4!, -8 -29!, -3.6 -24!", "skin", (4, 5))
        s.stamp(self.FACE, -1, -28, self.INK)
        s.blob("-5 -25, -6 -30, -3.4 -34.6, 2 -36, 6.4 -33.6, 7.6 -28!, 5.4 -30.6, 3.8 -28.2!, 2.2 -30.8, 0.4 -28.4!, -1.4 -30, -2.4 -26.4, -3.6 -24", "hair", (3, 4, 5), puff=4)
        s.tube(f"-3.6 -26 2.6, -4.4 -20 2.4, {-3.8 - w * 0.6} -14 1.0", "hair", (3, 4, 5))
        s.tube(f"6.6 -29 1.6, 7 -24 1.6, {6.4 - w * 0.4} -20 0.9", "hair", (3, 4), edge=1)
        s.crease("1 -35, -2 -33, -3.4 -30", 1)
        # Rogi z odłamków lodu.
        for points, tones in (
            ("4 -34!, 5 -39!, 8.6 -44!, 7.6 -38.6!, 11 -40!, 7 -34!", (3, 4)),
            ("-4.6 -34!, -5 -37.4!, -9.6 -39!, -5.4 -39.6!, -8 -45.4!, -2.4 -40.4!, -1.6 -43!, -0.6 -35!", (3, 4, 5)),
        ):
            s.poly(points, "ice", tones, puff=2.5)
        s.line("-2.6 -36, -6.4 -43", "ice", 5)
        s.line("5.6 -36, 7.8 -42", "ice", 5)
        s.dots("-3 -23, -3 -22", "ice", 4)


class Tavern(Fighter):
    """Barmanka: kok z rożkami, biała bluzka z bufami, zielony gorset, pełna spódnica i spieniony kufel."""

    palette = palette(portrait_tavern, "horn", "vest", "bead", "beer", "wood",
                      skin="5a2420 984a3e c87a5c e6a078 f8c49a ffdcb4 fff0d4", hair="160e18 281c26 403040 5c4858 7c6470",
                      cloth="4a3824 8c7856 b8a47c dccca4 f2e8c8 fffaea", metal="1a1614 3c3430 605850 8c847a b8b0a4",
                      skirt="241008 4a2a16 6c4020 8e5a30 b07a46", vest="1a200c 34401a 50602a 6e803a 92a252",
                      ink="1c0e10 8a4a26 fff8ec", blush="ea8a78", foam="e8dcb0 fff6dc ffffff", smear="e0a838 ffe08a fffbe4")
    glow = ("smear",)
    FACE = """
        sttffff.
        tkkffkkf
        twkffwkf
        tbffffbs
        .tfllfs.
        ..tffs..
    """
    INK = {"s": ("skin", 3), "t": ("skin", 4), "f": ("skin", 5), "k": ("ink", 0), "w": ("ink", 2), "l": ("skin", 1), "b": ("blush", 0)}

    def draw(self):
        s, p = self.s, self.pose
        near, far = self.by_pose(
            ((-7 - p.swing * 2, -12.5), (9.6 + p.swing * 0.6, -16)),
            inhale=((-7, -13), (9.6, -16.6)), windup=((6, -15), (-9, -28)), strike=((-6, -15), (15, -19)), follow=((-7, -14), (13, -13)), recover=((-7, -13), (11, -15)),
        )
        angle = self.by_pose(p.sway * 3, windup=-70, strike=64, follow=40, recover=8)
        with self.body():
            self.tail((-2, -12), "horn", (2, 3, 4))
            if p.name == "windup":
                self.arm((4.4, -18.4), far, 2.6, ("cloth", (2, 3)), ("skin", (3, 4)), fist=("skin", (3, 4), 1.7), side=-1)
                self.mug(far, angle)
        self.leg(p.far, 1.8, 2.8, "skin", (2, 3), "wood", (2, 3), boot_height=3.6, toe=2.3, boot_width=2.7)
        self.leg(p.near, -1.8, 2.9, "skin", (3, 4, 5), "wood", (2, 3, 4), boot_height=3.6, toe=2.3, boot_width=2.9)
        mask, point = self.gown(-12.6, 3.8, 7.4, "skirt", (2, 3, 4), hem_y=-4.2, folds=(0.14, 0.9))
        apron = s.poly([point(0.36, 0), point(0.86, 0), point(0.84, 0.8), point(0.6, 0.94), point(0.36, 0.8)], "cloth", (3, 4), edge=1, clip=mask)
        s.crease([point(0.6, 0.2), point(0.6, 0.9)], -1, apron)
        with self.body():
            s.blob("-4.2 -19.4, 0 -20.8, 4.2 -19.4, 3.8 -15, 3.6 -11.6, -3.6 -11.6, -3.8 -15", "skin", (4, 5))
            s.tube("-3.4 -17.6 2.2, 0.6 -16.8 2.2, 3.6 -17.6 2.2", "cloth", (3, 4, 5), edge=1)
            s.blob("-3.8 -16.6, 0.8 -15.8, 3.8 -16.6, 3.4 -13.6, 3.8 -11.2, -3.8 -11.2, -3.4 -13.6", "vest", (2, 3, 4))
            s.line("-3.6 -19.4, -3.2 -16.4", "vest", 3)
            s.line("3.4 -19.4, 3.2 -16.4", "vest", 2)
            s.dots("0 -15, 1 -14, 0 -13", "bead", 3)
            s.line("-2.4 -19.6, 0.6 -18.2, 2.8 -19.6", "bead", 3)
            s.dots("0 -18", "bead", 4)
            if p.name != "windup":
                self.arm((4.4, -18), far, 2.5, ("cloth", (2, 3)), ("skin", (3, 4, 5)))
                s.ball(4.6, -17.4, 2.4, 2.4, "cloth", (2, 3, 4))
        with self.head():
            self.face()
        if p.name == "strike":
            s.arc(3, -17, 20, -96, 6, 5.5, "smear", (0, 1, 2), squash=0.95)
        with self.body():
            if p.name != "windup":
                self.mug(far, angle)
                s.ball(far[0] + 0.4, far[1] + 0.2, 1.7, 1.7, "skin", (4, 5))
            self.arm((-4.4, -18), near, 2.6, ("cloth", (3, 4, 5)), ("skin", (3, 4, 5)), fist=("skin", (4, 5), 1.7))
            s.ball(-5, -17.2, 2.9, 2.8, "cloth", (3, 4, 5))
            mug = s.at(*far)
        if p.name == "strike":  # rozlana piana
            for x, y, r in ((6, -5, 1.6), (9, 1, 1.3), (8, 6, 1.0), (3, -9, 1.1)):
                s.ball(mug[0] + x, mug[1] + y, r, r, "foam", (1, 2), edge=None)
            s.dots([(mug[0] + 12, mug[1] - 4), (mug[0] + 12, mug[1] + 5), (mug[0] + 6, mug[1] - 11)], "smear", 1)
        elif p.name == "follow":
            s.arc(3, -17, 20, -30, 18, 2, "smear", (0, 1), squash=0.95)
            s.dots([(mug[0] + 8, mug[1] - 3), (mug[0] + 9, mug[1] + 4), (mug[0] + 6, mug[1] + 7)], "foam", 1)

    def mug(self, hand, angle):
        s = self.s
        with s.move(hand[0], hand[1], turn=angle):
            s.tube("4.6 -2.6 1.3, 7.4 -2 1.3, 7.2 1 1.3, 4.6 1.4 1.3", "metal", (3, 4))
            s.poly("-1.4 -4!, 5 -4!, 4.6 3!, -1 3!", "wood", (3, 4, 5), puff=3)
            s.line("-1.4 -2.4, 5 -2.4", "metal", 4)
            s.line("-1.2 1.6, 4.8 1.6", "metal", 3)
            s.blob("-2 -4, -1.6 -6.4, 0.6 -7.4, 3 -7, 5.4 -6, 5.4 -4, 4.4 -3.4, 3.6 -1.8, 3 -3.6", "foam", (0, 1, 2), edge=None, puff=2)

    def face(self):
        s, w = self.s, self.pose.sway
        s.tube("0.8 -22 2.8, 0.8 -20 2.8", "skin", (4,), edge=None)
        s.ball(-5, -35.4, 3.4, 3.0, "hair", (2, 3, 4))
        s.line("-6.6 -35.4, -4 -37.2", "hair", 4)
        s.blob("-3 -34.6, 3 -34.6, 5 -29, 1 -23, -3 -22, -6.2 -24, -6.8 -28, -5.8 -32", "hair", (1, 2, 3))
        s.blob("-3.6 -29, 0 -33, 5 -32, 6.8 -28, 6 -24, 3.4 -21.4, 0.6 -21.6, -2.6 -24.6", "skin", (3, 4, 5))
        s.poly("-3.2 -26.4!, -7 -29!, -3.4 -24!", "skin", (4, 5))
        s.stamp(self.FACE, -1, -28, self.INK)
        s.blob("-4.4 -25.4, -6.4 -30, -3.6 -34.4, 2 -35.8, 6.4 -33.4, 7.6 -28!, 5.2 -30.6, 2.6 -31.4, 0.4 -29!, -1.6 -29.6, -2.8 -26.4", "hair", (2, 3, 4), puff=4)
        s.tube(f"-3.6 -25 1.8, -4.4 -21.6 1.6, {-3.4 - w * 0.5} -18.4 0.9", "hair", (2, 3))
        s.tube("7 -29 1.5, 7.2 -25.6 1.0", "hair", (2, 3), edge=1)
        for x, lean, tones in ((5.2, 1.4, (3, 4)), (-1.4, -1.0, (3, 4, 5))):
            s.tube(f"{x} -33.6 3.0, {x + lean} -36.4 2.4, {x + lean * 0.8} -39 1.1", "horn", tones)


class Fire(Fighter):
    """Magini ognia: ciemna szata z karminem i złotem, popękane rogi, żarzące się końce dredów i płonące dłonie."""

    palette = palette(portrait_fire, "horn", "gold",
                      skin="4c1018 842028 b43238 d44c44 ea6a50 fa9468 ffc08a", hair="160c14 281a24 40303a 5c4650 7a605e",
                      cloth="2a0a10 54141c 84202a b03030 d4503a", dark="1a1020 32222e 4a3644 66505c 847076",
                      burn="3c1008 a83010 e05a14 ff9020 ffc438 fff08c", ink="1c080c ffc030 fff6d8", fire="a82808 ec5410 ff9420 ffd048 fff6b8")
    glow = ("fire",)
    FACE = """
        sttffff.
        tkkffkkf
        tiyffiyf
        ttfffffs
        .tfllfs.
        ..tffs..
    """
    INK = {"s": ("skin", 3), "t": ("skin", 4), "f": ("skin", 5), "k": ("hair", 0), "i": ("ink", 0), "y": ("ink", 1), "l": ("skin", 1)}

    def draw(self):
        s, p = self.s, self.pose
        near, far = self.by_pose(
            ((-8 - p.swing, -14.5), (10 + p.swing, -17)),
            inhale=((-8, -15), (10, -18)), windup=((-10, -26), (9, -28)), strike=((14, -20), (12, -16)), follow=((13, -18), (11, -14)), recover=((4, -16), (9, -16)),
        )
        with self.body():
            self.tail((-2, -12), "skin", (2, 3, 4))
            self.hair_back()
            self.arm((4, -18.4), far, 2.7, ("dark", (1, 2, 3)), ("skin", (2, 3, 4)), fist=("skin", (3, 4), 1.8))
        for foot in (p.far, p.near):
            s.tube([(foot.x * 0.9, -foot.lift - 1.2, 2.4), (foot.x * 0.9 + 2.4, -foot.lift - 1.1, 2.0)], "dark", (2, 3))
        mask, point = self.gown(-12.6, 3.6, 8.4, "dark", (2, 3, 4), folds=(0.16,))
        panel = s.poly([point(0.36, 0), point(0.84, 0), point(0.88, 1.1), point(0.3, 1.1)], "cloth", (2, 3, 4), edge=None, clip=mask, puff=3)
        for u, v in ((0.36, 0.3), (0.84, 0.88)):
            s.line([point(u, 0), point(v, 1)], "gold", 3, mask)
        s.crease([point(0.6, 0.3), point(0.6, 1)], -1, panel)
        for i, u in enumerate((0.02, 0.14, 0.26, 0.4, 0.54, 0.68, 0.82, 0.95)):  # żar na rąbku
            x, y = point(u, 1)
            s.dots([(x, y - 0.8), (x + 0.9, y - 0.8)], "burn", 3 if (i + p.i) % 2 else 2)
        with self.body():
            s.blob("-4.4 -19.6, 0 -21, 4.4 -19.6, 3.8 -15, 3.6 -11.6, -3.6 -11.6, -3.8 -15", "dark", (2, 3, 4))
            s.poly("-1.6 -20.4!, 3 -20.4!, 3 -12!, -1.4 -12!", "cloth", (3, 4), edge=None)
            s.line("-2 -20, -2 -12", "gold", 3)
            s.line("3 -20, 3 -12", "gold", 3)
            s.dots("0 -18, 1 -18, 0 -17, 1 -17", "gold", 4)
            s.dots("0 -18", "gold", 5)
            s.tube("-3.6 -12.4 1.6, 3.6 -12.4 1.6", "gold", (3, 4), edge=1)
        with self.head():
            self.face()
        with self.body():
            self.arm((-4, -18.2), near, 2.9, ("dark", (2, 3, 4)), ("skin", (3, 4, 5)), fist=("skin", (4, 5), 1.9))
            s.ball(-4.4, -18.6, 2.3, 2.0, "dark", (3, 4), edge=None)
            s.line("-6.4 -16.6, -2.6 -16.2", "gold", 3)
            hand, palm = s.at(*near), s.at(*far)
        self.fire(hand, palm)

    def fire(self, hand, palm):
        s, name, i = self.s, self.pose.name, self.pose.i
        lick = (0.5, -0.3, -0.6, 0.3)[i]
        if name == "windup":
            s.flame(hand[0], hand[1] + 0.5, 9, 15, "fire", (0, 1, 2, 3), lick)
            s.flame(palm[0], palm[1] + 0.5, 9, 15, "fire", (0, 1, 2, 3), -lick)
            s.dots([(hand[0] + 6, hand[1] - 13), (palm[0] - 5, palm[1] - 12), (1, -50)], "fire", 3)
        elif name == "strike":
            s.flame(hand[0] - 1, hand[1], 13, 19, "fire", (0, 1), 0.2, turn=90)
            self.flash(hand[0] + 6, hand[1], 9, "fire", (1, 2, 3), rays=5)
            s.ball(hand[0] + 6, hand[1], 3.0, 3.0, "fire", 4, edge=None)
            s.dots([(hand[0] + 14, hand[1] - 8), (hand[0] + 16, hand[1] + 6), (hand[0] + 6, hand[1] - 12), (hand[0] + 9, hand[1] + 10)], "fire", 3)
        elif name == "follow":
            s.flame(hand[0] + 2, hand[1] + 2, 8, 9, "fire", (0, 1, 2, 3), 0.8)
            s.dots([(hand[0] + 10, hand[1] - 6), (hand[0] + 13, hand[1] + 1), (hand[0] + 8, hand[1] - 11)], "fire", 2)
        else:
            s.flame(palm[0] + 0.5, palm[1] + 1, 7.4, 11 + i % 2, "fire", (0, 1, 2, 3), lick)
            s.flame(hand[0], hand[1] + 1, 5, 7 + (i + 1) % 2, "fire", (0, 1, 3), -lick)
            s.dots([(palm[0] + (3, -3, 2, -2)[i], palm[1] - 13 - i % 3)], "fire", 3)

    def hair_back(self):
        s, w = self.s, self.pose.sway * 1.4
        s.blob("-3 -34, 3 -35, 5 -28, 0 -22, -4 -19, -8 -21, -8.6 -28, -6.6 -32", "hair", (1, 2, 3), puff=4)
        # Dredy stygną u nasady, a żarzą się na końcach.
        for x, y, ex, ey in ((-7.6, -25, -11, -17), (-5.6, -22, -8, -13.6), (-3, -21, -4.6, -14)):
            s.tube([(x, y, 2.8), ((x + ex) / 2 - 1, (y + ey) / 2, 2.6), (ex - w, ey, 1.4)], "hair", (2, 3))
            mx, my = (x + ex * 2) / 3 - 0.5, (y + ey * 2) / 3
            s.tube([(mx - w * 0.5, my, 2.2), (ex - w, ey, 1.5)], "burn", (2, 3), edge=None)
            s.dots([(ex - w, ey), (ex - w, ey - 1)], "burn", 4 if (self.pose.i + int(y)) % 2 else 5)

    def face(self):
        s, w = self.s, self.pose.sway
        s.tube("0.8 -22 2.8, 0.8 -20 2.8", "skin", (3,), edge=None)
        s.blob("-3.6 -29, 0 -33, 5 -32, 6.8 -28, 6 -24, 3.4 -21.4, 0.6 -21.6, -2.6 -24.6", "skin", (3, 4, 5))
        s.poly("-3 -26.4!, -7.4 -30!, -3.4 -24!", "skin", (4, 5))
        s.stamp(self.FACE, -1, -28, self.INK)
        s.blob("-4.4 -24, -6.4 -30, -3.6 -34.4, 2 -35.8, 6.4 -33.4, 7.8 -27!, 5.4 -30.4, 3 -31.6, 0.6 -30, -1.6 -28.6, -3 -24.6", "hair", (2, 3, 4), puff=4)
        s.tube(f"-3.8 -25 2.2, -4.6 -20 2.0, {-4 - w * 0.5} -16 1.2", "hair", (2, 3))
        s.tube(f"-4.5 -18.6 1.8, {-4 - w * 0.5} -15.6 1.2", "burn", (3, 4), edge=None)
        s.tube(f"7.2 -28 1.8, 7.6 -24 1.6, {7.2 - w * 0.3} -20.6 1.0", "hair", (2, 3), edge=1)
        s.dots(f"{7.2 - w * 0.3} -21, {7.2 - w * 0.3} -20", "burn", 4)
        # Rogi: bliższy zawija się do tyłu, dalszy sterczy; w pęknięciach świeci żar.
        s.tube("4.8 -33 3.4, 7.4 -36 3.0, 7.6 -40 2.0, 5.6 -43 1.0", "horn", (3, 4))
        s.tube("-1.6 -33.4 4.2, -5 -37.4 3.8, -9.6 -38.2 2.8, -11.6 -41.6 1.8, -9.6 -44 1.0", "horn", (3, 4, 5))
        s.line("-2.4 -36, -3.4 -35, -4.6 -37", "burn", 4)
        s.line("-5.6 -36.6, -6.6 -38.6", "burn", 3)
        s.line("6.6 -35.4, 7.6 -37.4", "burn", 4)


CHARACTERS = {
    "succubus_mother": Mother,
    "succubus_hunter": Hunter,
    "succubus_frost": Frost,
    "succubus_tavern": Tavern,
    "succubus_fire": Fire,
    "succubus_brawler": Brawler,
}
