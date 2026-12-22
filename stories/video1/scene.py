"""The missing aircraft. All times are absolute Cartesia seconds."""

from math import pi, sin, cos, sqrt
from engine.scene import Scene
from engine.camera import Shot
from engine.characters import pose
from engine.characters.presets import ren, dew
from engine.core import V, eye3, rot, tilt, roll, ease


# The map, briefing room and sky share a stage and never coexist.
def world(m):
    m.box(V(0, -35, 0), (360, 0.2, 360), 49)


def map_table(m):
    m.box(V(0, -0.21, 0), (32, 0.4, 32), 35)
    for i in range(-10, 11):
        m.box(V(i, 0, 0), (0.012, 0.008, 22), 25)
        m.box(V(0, 0.001, i), (22, 0.008, 0.012), 25)
    for d in [-1, 1]:
        m.box(V(4.65 * d, 0.01, 0), (0.035, 0.02, 10), 48)
        for i in range(-18, 19):
            m.box(V(4.52 * d, 0.01, i * 0.25), (0.24 if i % 4 == 0 else 0.1, 0.02, 0.024), 48)


# All aircraft geometry, including damage and propeller, uses the same rigid transform.
def plane(m, t, o, A=eye3, s=1.0, spin=0.0, hits=0, shield=0.0, patch=0.0, burn=False):
    def p(x, y, z):
        return o + s * (A @ V(x, y, z))

    def oval(x, y, z, r, k, B=eye3):
        m.ball(p(x, y, z), s * V(*r), k, R=A @ B, n=22, m=13)

    def box(x, y, z, r, k, B=eye3):
        m.box(p(x, y, z), s * V(*r), k, R=A @ B)

    oval(0, 0, -0.27, (0.49, 0.5, 2.96), 31)
    oval(0, 0.38, 0.05, (0.36, 0.36, 0.87), 35)
    oval(0, 0.4, 0.09, (0.37, 0.36, 0.043), 48)
    oval(0, 0.32, -2.51, (0.085, 0.7, 0.53), 32, tilt(-0.28))
    oval(0, 0.06, -2.52, (1.46, 0.09, 0.49), 31)
    oval(0, -0.07, 0.28, (4.13, 0.155, 0.91), 31)
    for d in (-1, 1):
        oval(3.88 * d, -0.07, 0.28, (0.29, 0.085, 0.32), 32)
        for x in (1.03, 1.19):
            box(x * d, 0.085, 0.28, (0.09, 0.012, 1.65), 35)
        # Wing roundel and star
        oval(3.14 * d, 0.043, 0.28, (0.35, 0.025, 0.35), 35)
        for j in range(5):
            a = 2 * pi * j / 5
            box(
                3.14 * d + 0.103 * sin(a),
                0.069,
                0.28 + 0.103 * cos(a),
                (0.087, 0.013, 0.27),
                31,
                rot(a),
            )
        for j, (x, z) in enumerate(
            (
                (1.52, 0.58),
                (1.94, 0.02),
                (2.35, 0.54),
                (2.64, 0.15),
                (1.67, -0.22),
                (2.12, 0.82),
                (2.45, -0.23),
                (1.46, 0.18),
            )
        ):
            if j >= hits:
                continue
            z += 0.09 * d * sin(j * 8)
            h = -0.07 + 0.155 * sqrt(max(0.01, 1 - (x / 4.13) ** 2 - ((z - 0.28) / 0.91) ** 2))
            oval(d * x, h + 0.006, z, (0.111, 0.021, 0.113), 32)
            oval(d * x, h + 0.024, z, (0.065, 0.015, 0.069), 8)
        if patch > 0:
            box(2.03 * d, 0.15 + 1.8 * (1 - patch), 0.28, (1.4 * patch, 0.065, 1.15 * patch), 48)
    # Radial engine, cooling ribs and three-blade propeller
    oval(0, 0, 1.98, (0.535, 0.535, 0.685), 35)
    for j in range(12):
        a = j * pi / 6
        box(0.47 * sin(a), 0.47 * cos(a), 2.12, (0.12, 0.1, 0.48), 25, roll(-a))
    oval(0, 0, 2.37, (0.51, 0.51, 0.19), 32)
    if shield > 0:
        for d in (-1, 1):
            x = d * (0.246 + 1.1 * (1 - shield))
            box(x, 0.49, 2.04, (0.51, 0.129, 0.87), 48, roll(-d * 0.32))
            box(x + d * 0.221, 0.213, 2.04, (0.105, 0.49, 0.87), 48, roll(d * 0.24))
            for z in (1.81, 2.08, 2.32):
                oval(x, 0.565, z, (0.035, 0.035, 0.035), 31)
    for i in range(3):
        a = spin + i * 2 * pi / 3
        oval(0.62 * cos(a), 0.62 * sin(a), 2.59, (0.63, 0.095, 0.04), 35, roll(a))
        oval(1.17 * cos(a), 1.17 * sin(a), 2.59, (0.105, 0.059, 0.044), 48, roll(a))
    oval(0, 0, 2.62, (0.21, 0.21, 0.29), 48)
    if burn:
        dt = t - 23.2
        for i in range(19):
            age = (dt - i * 0.046) % 0.874
            if age > dt:
                continue
            r = 0.13 + 0.46 * age
            oval(
                0.19 * sin(20 * age + i),
                0.39 + age * 1.9,
                2.04 - 8 * age,
                (r, r, r * 1.35),
                46 if age < 0.14 else 32 if age < 0.22 else 25,
            )
        for i in range(12):
            a = i * 2.4
            if dt < 0.35:
                oval(
                    dt * 4 * cos(a),
                    0.5 + dt * (3 + 3 * sin(a)),
                    2 + dt * sin(i * 6),
                    (0.04, 0.09, 0.04),
                    46,
                    roll(a),
                )


def sky(m, t):
    for j in range(16):
        z = (j * 7 - 8 * t) % 54 - 44
        x = 16 * sin(j * 4.1)
        for i in range(3):
            m.ball(V(x + i * 2, -6 - j % 4 + 0.55 * sin(i * 2), z), (3, 1.2, 2), 24, n=12, m=8)


def briefing(m, t):
    m.box(V(0, -0.1, 0), (24, 0.2, 24), 44)
    m.box(V(0, 3, -4), (18, 7, 0.2), 35)
    for x in range(-5, 6):
        m.box(V(x, 3, -3.82), (0.08, 6, 0.1), 48)
        for y in (2.5, 3.8):
            m.box(V(x + 0.5, y, -3.85), (0.93, 1.22, 0.07), 34)
    m.box(V(0, 1.38, 1.36), (5, 0.16, 1.65), 44)
    m.box(V(0, 1.47, 1.36), (2.5, 0.025, 1.46), 35)
    plane(m, t, V(0, 1.69, 1.35), rot(0.32), 0.215, hits=8)
    for d, spec in [(-1, ren), (1, dew)]:
        point = ease(7.45, 8.22, t) * (1 - ease(8.5, 8.99, t))
        if t > 14:
            point = ease(14.35, 15.1, t)
        hands = [None, None]
        hands[int(d < 0)] = V(d * (0.46 - 0.22 * point), 1.72 + 0.37 * point, 0.49 + 0.32 * point)
        look = ease(7.72, 8.5, t) if t < 14 else 1 - ease(14.27, 15.27, t)
        head, H = pose(
            m,
            t,
            spec,
            V(0.88 * d, 0, 0),
            yaw=-d * 0.32,
            turn=-d * 0.45 * look,
            nod=0.35 - 0.39 * look + 0.055 * sin(7 * t),
            hands=hands,
            id=spec.name,
            expression=(
                "blink"
                if 8.23 < t < 8.33
                else "sad" if t > 14 else "surprised" if (t > 8.46) == (d > 0) else "squint"
            ),
        )

        # Peaked service caps, attached to the posed head rather than the camera.
        m.ball(head + H @ V(0, 0.415, 0), (0.619, 0.216, 0.613), 35, R=H, n=28)
        m.ball(head + H @ V(0, 0.326, 0.437), (0.466, 0.047, 0.323), 35, R=H, n=24)
        m.ball(head + H @ V(0, 0.438, 0.601), (0.087, 0.095, 0.022), 48, R=H)
        for side in (-1, 1):
            m.box(
                V(0.88 * d, 2.26, 0) + rot(-d * 0.32) @ V(side * 0.31, 0, 0.066),
                (0.18, 0.047, 0.23),
                48,
                R=rot(-d * 0.32),
            )


def exams(m, t):
    m.box(V(0, -0.16, 0), (24, 0.3, 22), 44)
    # Failed scripts are pulled out of the sample before the pass pile is inspected.
    for row in (-1, 1):
        for j in (-1, 0, 1):
            out = ease(19.3, 20.1, t) if row == 1 else 0
            x = j * 1.56
            z = row * 1.05 + out * 3
            y = 0.055 + 0.15 * sin(out * pi)
            m.box(V(x, y, z), (1.37, 0.064, 1.85), 31)
            for i in range(5):
                m.box(
                    V(x - 0.06, y + 0.039, z - 0.67 + i * 0.133), (1 - 0.09 * (i % 3), 0.009, 0.035), 35
                )

            def stroke(a, b, k):
                m.rod(V(x + a[0], y + 0.065, z + a[1]), V(x + b[0], y + 0.065, z + b[1]), 0.058, k)

            if row < 0:
                stroke((-0.38, 0.34), (-0.12, 0.62), 23)
                stroke((-0.12, 0.62), (0.38, 0.08), 23)
            else:
                for d in [-1, 1]:
                    stroke((-0.32, 0.36 - 0.32 * d), (0.32, 0.36 + 0.32 * d), 32)


def animate(m, t):
    name = m.shot
    if name in ("doubt", "question"):
        briefing(m, t)
    elif name in ("papers", "excluded"):
        exams(m, t)
    elif name in ("raid", "strike", "fall"):
        sky(m, t)
        if name == "raid":
            u = ease(5.24, 7.48, t)
            plane(
                m,
                t,
                V(0.25 * sin(t * 3), 0.55 - 5 * u, 1.6 * (t - 5.6)),
                tilt(0.98 * u) @ roll(0.9 * u),
                0.86,
                t * 23,
            )
            for d in (-1, 1):
                plane(m, t, V(d * 3.4, 1.6, -8 + 2 * (t - 4)), roll(d * 0.32), 0.55, t * 24)
        else:
            q = ease(23.34, 24.96, t)
            A = tilt(1.15 * q) @ roll(0.95 * q)
            o = V(0.2 * q, -4.8 * q, 2.1 * q)
            plane(
                m, t, o, A, spin=22 * min(0, t - 23.2) + 0.3 + 2 * ease(23.2, 23.62, t), burn=t >= 23.2
            )
            if 22.94 <= t < 23.2:
                u = (23.2 - t) / 0.26
                b = V(0, 0.5, 2.04) + V(2, 1.5, 1) * u
                m.rod(b, b + V(0.42, 0.315, 0.21), 0.04, 46)
    elif name == "missing":
        map_table(m)
        for i in (-1, 0, 1):
            z = 3 * i
            for d in (-1, 1):
                for j in range(-4, 5):
                    m.box(V(j * 0.51, 0.02, z + d * 1.31), (0.31, 0.02, 0.035), 31)
            if i != 0 or t < 16.8:
                u = ease(16.04, 16.8, t) if i == 0 else 0
                plane(m, t, V(0, 0.38 + u * 2, z), s=0.47 * (1 - u * 0.99), hits=6)
            else:
                for d in (-1, 1):
                    m.box(V(0, 0.04, 0), (0.17, 0.04, 2.44), 32, R=rot(0.94 * d))
    else:
        map_table(m)
        shield = patch = 0.0
        hits = 8
        if name in ("hook", "armor"):
            shield = ease(1.9, 2.64, t)
        elif name == "wing":
            hits = min(8, max(0, int((t - 10.72) * 15) + 1))
        elif name == "proposal":
            patch = ease(12.36, 13.4, t)
        elif name == "answer":
            shield = ease(25.72, 26.56, t)
        plane(m, t, V(0, 1.35, 0), spin=0.31, hits=hits, shield=shield, patch=patch)


shots = [
    Shot(
        "hook",
        0,
        [
            (0, (-3, 6, 5), (0, 1.3, 0.4), 56, -13),
            (1.02, (0, 10, 3), (0, 1.3, 0), 72, 0),
            (1.9, (2, 8, 4), (0, 1.3, 1), 62, 6),
        ],
        light="dawn",
    ),
    Shot(
        "armor",
        1.9,
        [
            (1.9, (-1.4, 5.8, 4.8), (0, 1.46, 2), 63, -6),
            (2.64, (-0.35, 4.7, 4.1), (0, 1.53, 2.1), 52, 0),
            (3.92, (1.25, 4.1, 3.5), (0, 1.55, 2), 49, 5),
        ],
        light="dawn",
    ),
    Shot(
        "raid",
        3.92,
        [
            (3.92, (-3, 1, 10), (0, 0.6, -2.7), 63, 6),
            (5.24, (1, 2, 8), (0, 0.5, -0.5), 59, -5),
            (6.3, (3, 3.3, 7), (0, -0.85, 1), 59, -11),
            (7.24, (2, 4, 6), (0, -4.6, 2.6), 62, 6),
        ],
        sd=0.2,
        light="dawn",
    ),
    Shot(
        "doubt",
        7.24,
        [
            (7.24, (-1, 2.6, 6.3), (0, 2.36, 0), 54, -3),
            (8.22, (0, 2.97, 5.2), (0, 2.55, 0), 55, 0),
            (8.94, (1.42, 2.7, 3.1), (0.88, 2.74, 0), 51, 5),
        ],
    ),
    Shot(
        "returned",
        8.94,
        [(8.94, (-4, 11, 4), (0, 1.2, 0), 71, -10), (10.44, (1, 7.1, 2), (1.6, 1.26, 0.3), 54, 4)],
    ),
    Shot(
        "wing",
        10.44,
        [
            (10.44, (1, 5, 2), (2.11, 1.34, 0.27), 59, 7),
            (11.7, (2.61, 4.26, 1.1), (2.02, 1.36, 0.31), 56, -6),
        ],
    ),
    Shot(
        "proposal",
        11.7,
        [
            (11.7, (2.8, 5.9, 3.4), (1.9, 1.38, 0.23), 55, -6),
            (13, (1, 6.1, 2.7), (1.6, 1.61, 0.28), 63, 0),
            (14.12, (-1, 8, 3), (0, 1.36, 0.28), 70, 6),
        ],
    ),
    Shot(
        "question",
        14.12,
        [(14.12, (-1.5, 2.7, 3.4), (-0.85, 2.7, 0), 46, 3), (15.44, (0, 3.7, 5.7), (0, 2, 1), 59, -3)],
        sd=0.19,
        light="dusk",
    ),
    Shot(
        "missing",
        15.44,
        [
            (15.44, (-1.2, 8.7, 2.3), (0, 0.3, 0), 59, -7),
            (16.8, (0, 7, 0.9), (0, 0.2, 0), 58, 0),
            (17.84, (0.3, 5.6, 0.7), (0, 0.15, 0), 55, 2),
        ],
    ),
    Shot(
        "papers",
        17.84,
        [
            (17.84, (-1, 8, 1.8), (0, 0.1, 0), 59, -8),
            (19.18, (0, 7.5, 1), (0, 0.1, 0), 59, 0),
            (20.36, (0.4, 4.8, -0.25), (0, 0.07, -0.88), 61, 3),
        ],
    ),
    Shot(
        "excluded",
        20.36,
        [
            (20.36, (0.5, 7, 4.1), (0, 0.1, 1.5), 66, 3),
            (21.44, (0, 5.5, 5.1), (0, 0.1, 4.2), 57, 0),
            (22.1, (-0.6, 3.8, 5), (0, 0.1, 4.3), 52, -5),
        ],
    ),
    Shot(
        "strike",
        22.1,
        [
            (22.1, (-2, 2.7, 5.2), (0, 0.04, 1.83), 52, -9),
            (22.94, (0, 2.36, 3.6), (0, 0.31, 2), 54, 0),
            (23.56, (1.48, 2.21, 3.8), (0, 0.3, 2), 59, 8),
        ],
        light="dusk",
        fast=((22.94, 23.56),),
    ),
    Shot(
        "fall",
        23.56,
        [
            (23.56, (5, 3, 8), (0, -0.2, 0.8), 60, -9),
            (24.16, (4, 2.7, 9), (0, -2.6, 1.3), 62, 4),
            (24.76, (1, 2, 10), (0, -4.9, 2.4), 66, 13),
        ],
        light="dusk",
    ),
    Shot(
        "answer",
        24.76,
        [
            (24.76, (-2, 11, 3), (0, 1.34, 0), 74, -8),
            (25.72, (0, 7.8, 3.3), (0, 1.4, 1.36), 60, 0),
            (26.56, (0.7, 5, 3.8), (0, 1.5, 2), 52, 4),
            (28, (1.16, 4.3, 3.4), (0, 1.56, 2), 52, 0),
        ],
        light="dawn",
    ),
]
cues = [
    (0, "pass"),
    (1.9, "click"),
    (2.64, "thump"),
    (3.92, "wind"),
    (5.98, "pass"),
    (6.46, "rumble"),
    (8.48, "click"),
    (8.94, "pass"),
    (10.72, "crack"),
    (11.2, "click"),
    (12.36, "pass"),
    (13.4, "thump"),
    (15.44, "click"),
    (16.8, "thump"),
    (17.84, "pass"),
    (19.68, "click"),
    (21.44, "thump"),
    (22.1, "wind"),
    (22.94, "pass"),
    (23.2, "crack"),
    (23.56, "rumble"),
    (24.76, "pass"),
    (26.56, "click"),
    (27.26, "chime"),
]
scene = Scene(
    length=28.0,
    fps=30,
    shots=shots,
    world=world,
    animate=animate,
    cast=(ren, dew),
    audio_start=0,
    music=0,
    cues=cues,
)
