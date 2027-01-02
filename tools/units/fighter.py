"""Wspólna baza jednostek: pozy czterech klatek bezczynności, marszu i ataku oraz kończyny ze stawami.

Wszystkie postacie patrzą w prawo w ujęciu 3/4. Wzorcem wzrostu jest alchemik: ok. 34 px bez rogów i kapelusza.
"""

import math
import sys
from dataclasses import dataclass
from pathlib import Path

from sprite import Sprite, joint

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cards"))


@dataclass(frozen=True)
class Foot:
    x: float = 0.0
    lift: float = 0.0
    turn: float = 0.0  # dodatnie: pięta w górze, ujemne: palce w górze


@dataclass(frozen=True)
class Pose:
    clip: str
    name: str
    i: int = 0
    bob: int = 0  # tułów i głowa w pionie, dodatnie = niżej
    lean: int = 0  # przesunięcie barków i głowy, dodatnie = w stronę wroga
    tilt: float = 0.0  # pochylenie tułowia w stopniach
    near: Foot = Foot(-2.8)  # stopa bliżej widza
    far: Foot = Foot(3)
    swing: float = 0.0  # wymach rąk w marszu, -1..1
    flap: float = 0.0  # skrzydła: -1 opuszczone, 1 uniesione
    sway: float = 0.0  # włosy, tkaniny i ogon, -1..1

    @property
    def turn(self) -> float:
        """Faza pętli w radianach."""
        return math.tau * self.i / 4


POSES = {
    "idle": [
        Pose("idle", "rest", 0, 0, flap=0.0, sway=0.0),
        Pose("idle", "inhale", 1, 0, flap=0.8, sway=0.7),
        Pose("idle", "hold", 2, 1, flap=0.3, sway=0.2),
        Pose("idle", "exhale", 3, 1, flap=-0.7, sway=-0.7),
    ],
    "walk": [
        Pose("walk", "contact", 0, 1, 1, 3, near=Foot(5.5, 0, -18), far=Foot(-5, 1, 30), swing=-1, flap=-0.6, sway=0.9),
        Pose("walk", "pass", 1, -1, 0, 3, near=Foot(0.5), far=Foot(0, 3, 24), swing=-0.1, flap=0.7, sway=0.2),
        Pose("walk", "contact", 2, 1, 1, 3, near=Foot(-5.5, 1, 30), far=Foot(6, 0, -18), swing=1, flap=-0.6, sway=0.9),
        Pose("walk", "pass", 3, -1, 0, 3, near=Foot(-0.5, 3, 24), far=Foot(2), swing=0.1, flap=0.7, sway=0.2),
    ],
    "attack": [
        Pose("attack", "windup", 0, 1, -3, -9, near=Foot(-4), far=Foot(2.5), flap=1.0, sway=-0.8),
        Pose("attack", "strike", 1, 1, 4, 11, near=Foot(-6, 0, 12), far=Foot(7), flap=-1.0, sway=1.0),
        Pose("attack", "follow", 2, 1, 3, 8, near=Foot(-5, 0, 6), far=Foot(6), flap=-0.4, sway=0.5),
        Pose("attack", "recover", 3, 0, 1, 2, near=Foot(-3), far=Foot(4), flap=0.3, sway=0.0),
    ],
}


def palette(module, *names: str, **extra: str) -> dict[str, str]:
    """Rampy portretu karty, więc model i karta mają te same barwy; [extra] dodaje albo podmienia."""
    return {name: module.RAMPS[name] for name in names} | extra


class Fighter:
    palette: dict[str, str]
    glow: tuple[str, ...] = ()  # rampy bez konturu
    alpha: dict[str, float] = {}
    size = (80, 64)
    pivot = (40, 58)
    shadow = (20, 7)  # elipsa pod stopami w pikselach modelu
    hover = 0  # wysokość lotu w pikselach modelu
    zoom = 1.0  # skala konstrukcji przed rasteryzacją; piksel i kontur zostają te same
    # Dodatkowe zasoby i węzły sceny modelu, np. cząsteczki.
    scene_resources = ""
    scene_nodes = ""
    hip = -12.5
    thigh = 5.6
    shin = 5.3
    stride = 1.0

    def __init__(self, pose: Pose):
        self.pose = pose
        self.s = Sprite(self.size, self.pivot, self.palette, self.glow, self.alpha, self.zoom)
        self.draw()

    def draw(self) -> None:
        raise NotImplementedError

    def by_pose(self, default, **poses):
        """Wartość dla nazwanej klatki, np. położenie dłoni w zamachu."""
        return poses.get(self.pose.name, default)

    def body(self, about=(0.0, 0.0)):
        """Układ tułowia: kołysanie, wychylenie i pochylenie wokół bioder."""
        pose = self.pose
        return self.s.move(pose.lean * 0.5, pose.bob, pose.tilt, (about[0], self.hip))

    def head(self, extra=0):
        """Głowa się nie obraca, tylko przesuwa o całe piksele, więc rysy twarzy się nie rozmywają."""
        return self.s.move(self.pose.lean + extra, self.pose.bob)

    def leg(self, foot: Foot, hip_x: float, width: float, ramp: str, tones, boot: str, boot_tones, boot_height=4.5, boot_width=None, toe=3.0, sole=2.6) -> None:
        pose, s = self.pose, self.s
        x, turn = foot.x * self.stride, math.radians(foot.turn)
        # Oś obrotu stopy: przy uniesionej pięcie palce, przy uniesionych palcach pięta.
        ankle = (x - (math.sin(turn) * 1.0 if turn > 0 else 0), -foot.lift - sole - (math.sin(turn) * 1.6 if turn > 0 else 0))
        hip = (hip_x + pose.lean * 0.35, self.hip + pose.bob)
        knee = joint(hip, ankle, self.thigh, self.shin, -1)
        s.tube([(*hip, width + 0.6), (*knee, width), (*ankle, width - 0.6)], ramp, tones, smooth=False)
        boot_width = boot_width or width
        up = (knee[0] - ankle[0], knee[1] - ankle[1])
        length = math.hypot(*up) or 1.0
        top = (ankle[0] + up[0] / length * (boot_height - sole), ankle[1] + up[1] / length * (boot_height - sole))
        s.tube([(*top, boot_width + 0.5), (*ankle, boot_width)], boot, boot_tones)
        tip = (ankle[0] + math.cos(turn) * toe, ankle[1] + math.sin(turn) * toe + sole / 2 - 0.1)
        heel = (ankle[0] - 0.3, ankle[1] + sole / 2 - 0.1)
        s.tube([(*heel, sole), (*tip, sole - 0.2)], boot, boot_tones, edge=None)

    def arm(self, shoulder, hand, width: float, upper, lower, bones=(5.0, 5.0), side=1, fist=None, smooth=False):
        """Ręka ze stawem; [upper] i [lower] to (rampa, tony), [fist] to (rampa, tony, promień)."""
        elbow = joint(shoulder, hand, *bones, side)
        self.s.tube([(*elbow, width), (*hand, width - 0.5)], lower[0], lower[1], smooth=smooth)
        self.s.tube([(*shoulder, width + 0.6), (*elbow, width)], upper[0], upper[1], smooth=smooth)
        if lower != upper:
            # Łokieć należy do przedramienia, więc rękaw nie odcina się kreską w połowie ręki.
            self.s.tube([(*elbow, width - 0.4), (*hand, width - 0.5)], lower[0], lower[1], smooth=smooth, edge=None)
        if fist:
            self.s.ball(*hand, fist[2], fist[2], fist[0], fist[1])
        return elbow

    def wing(self, root, wrist, tips, membrane: str, bone: str, tones=(2, 3, 4), bone_tones=(2, 3), dip=0.3, claw: str | None = None, width=1.7) -> None:
        """Skrzydło nietoperza: błona wycięta w łuki między palcami, kości na wierzchu."""
        outline = [(*root,), (*wrist,)]
        sharp = ["!", "!"]
        for i, tip in enumerate(tips):
            outline.append(tip)
            sharp.append("!")
            after = tips[i + 1] if i + 1 < len(tips) else root
            middle = ((tip[0] + after[0]) / 2, (tip[1] + after[1]) / 2)
            outline.append((middle[0] + (wrist[0] - middle[0]) * dip, middle[1] + (wrist[1] - middle[1]) * dip))
            sharp.append("")
        text = ", ".join(f"{x:.2f} {y:.2f}{mark}" for (x, y), mark in zip(outline, sharp))
        mask = self.s.blob(text, membrane, tones, puff=5.0, slope=0.35)
        for tip in tips[:-1]:
            self.s.line([wrist, tip], bone, bone_tones[0], clip=mask)
        self.s.tube([(*root, width + 0.3), (*wrist, width)], bone, bone_tones, edge=None)
        if claw:
            self.s.dots([(wrist[0], wrist[1] - 1.5), (wrist[0], wrist[1] - 2.5)], claw, 4)

    def gown(self, waist_y: float, waist: float, hem: float, ramp: str, tones=(2, 3, 4), hem_y=-0.5, trim: tuple[str, int] | None = None, folds=(0.2, 0.55, 0.8), puff=5.0, flare=1.0):
        """Suknia albo płaszcz: pas idzie z tułowiem, a rąbek za stopami i powiewem. Zwraca maskę i funkcję punktu."""
        pose, s = self.pose, self.s
        steps = [foot.x * self.stride for foot in (pose.near, pose.far)]
        front, back = max(*steps, 0) * 0.55, min(*steps, 0) * 0.55
        with self.body():
            left, right = s.at(-waist, waist_y), s.at(waist, waist_y)
        low_left = (-hem + back - pose.sway * 1.6 * flare, hem_y - 0.6)
        low_right = (hem + front * 0.7 - pose.sway * 0.5 * flare, hem_y - 0.6)

        def point(u: float, v: float) -> tuple[float, float]:
            """Punkt tkaniny: [u] od tyłu do przodu, [v] od pasa do rąbka."""
            bulge = math.sin(u * math.pi) * 0.9
            top = (left[0] + (right[0] - left[0]) * u, left[1] + (right[1] - left[1]) * u)
            low = (low_left[0] + (low_right[0] - low_left[0]) * u, low_left[1] + bulge)
            return top[0] + (low[0] - top[0]) * v, top[1] + (low[1] - top[1]) * v

        outline = [point(u, 0) for u in (0, 1)] + [point(1, 0.5)] + [point(u, 1) for u in (1, 0.75, 0.5, 0.25, 0)] + [point(0, 0.5)]
        mask = s.poly(outline, ramp, tones, puff=puff, slope=0.15)
        for i, u in enumerate(folds):
            s.crease([point(u, 0.25 + 0.1 * (i % 2)), point(u, 1)], -1, mask)
        if trim:
            s.line([(x, y - 0.6) for x, y in (point(u, 1) for u in (0.04, 0.3, 0.5, 0.7, 0.96))], *trim, clip=mask)
        return mask, point

    def tail(self, root, ramp: str, tones=(2, 3), width=1.8, length=1.0) -> None:
        w, n = self.pose.sway, length
        x, y = root
        end = (x - 11 * n - w, y - 4 * n - w * 2.2)
        self.s.tube([(x, y, width + 0.6), (x - 5 * n, y + 4.5 * n, width), (x - 10 * n, y + 2.5 * n - w, width - 0.3), (*end, 1.0)], ramp, tones)
        self.s.poly([(end[0] - 2, end[1] + 0.4), (end[0] + 0.2, end[1] - 3.6), (end[0] + 2.2, end[1] + 0.4)], ramp, (tones[-1],))

    def flash(self, x, y, radius, ramp: str, tones=(0, 1, 2), rays=4, turn=0.0) -> None:
        """Rozbłysk magii albo strzału: gwiazda z jasnym środkiem."""
        for i, tone in enumerate(tones):
            size = radius * (1 - i * 0.3)
            star = []
            for k in range(rays * 2):
                a = math.pi * k / rays + math.radians(turn)
                r = size if k % 2 == 0 else size * 0.42
                star.append((x + math.cos(a) * r, y + math.sin(a) * r))
            self.s.poly(star, ramp, tone, edge=None)

    def facets(self, points, ramp: str, tones=(1, 2, 3, 4, 5), center=None, edge: int | None = 0) -> None:
        """Bryła lodu: ścianki zbiegają się w środku i jaśnieją od strony światła."""
        if isinstance(points, str):
            points = [tuple(map(float, chunk.split())) for chunk in points.split(",")]
        cx, cy = center or (sum(x for x, _ in points) / len(points), sum(y for _, y in points) / len(points))
        self.s.poly(points, ramp, tones[len(tones) // 2], edge=edge)
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
            dx, dy = (ax + bx) / 2 - cx, (ay + by) / 2 - cy
            lit = (dx * -0.55 + dy * -0.83) / (math.hypot(dx, dy) + 1e-6)
            tone = tones[round((lit + 1) / 2 * (len(tones) - 1))]
            self.s.poly([(cx, cy), (ax, ay), (bx, by)], ramp, tone, edge=None)

    def icicles(self, spots, ramp="ice", tones=(5, 3)) -> None:
        """Sople: (x, y, długość); jasny środek i ciemniejszy czubek."""
        for x, y, length in spots:
            self.s.line([(x, y), (x, y + length)], ramp, tones[1])
            self.s.line([(x, y), (x, y + length * 0.55)], ramp, tones[0])
