"""A fictional rail gag. Absolute seconds, train-relative exterior coordinates."""

from math import sin, cos, pi, exp
from engine.scene import Scene
from engine.camera import Shot
from engine.characters import pose
from engine.characters.presets import pip, ren
from engine.core import V, roll, eye3, ease

HIT = 6.16


def world(m):
    m.box(V(0, -0.36, 0), (460, 0.52, 300), 23)
    m.box(V(0, -0.05, 0), (250, 0.2, 4), 25)
    for d in (-1, 1):
        m.box(V(0, 0.19, d * 0.73), (240, 0.15, 0.12), 31)
    for j in range(-9, 10):
        m.ball(V(j * 12, -2, -39 - 4 * cos(j)), (14, 6 + 3 * sin(j * 7), 11), 23, n=14, m=8)


def landscape(m, u):
    # Recycle scenery behind the camera. Wheels and sleepers share one speed.
    for j in range(-55, 57):
        m.box(V(j * 0.84 - u % 0.84, 0.087, 0), (0.23, 0.095, 2.75), 22)
    for j in range(-8, 10):
        x = 8 * j - u % 8
        m.box(V(x, 2.46, -2.75), (0.105, 5.08, 0.13), 25)
        m.box(V(x, 4.91, -1.16), (0.12, 0.11, 3.43), 25)
        m.rod(V(x, 3.8, -2.75), V(x, 4.9, -1.26), 0.048, 35)
    m.box(V(0, 4.77, 0), (170, 0.042, 0.046), 35)
    for j in range(-6, 9):
        x = j * 11 - u % 11
        for dx, z in [(0, -9), (5, -16)]:
            m.box(V(x + dx, 1, z), (0.38, 2, 0.38), 22)
            m.ball(V(x + dx, 2.6, z), (1.55, 1.9, 1.52), 23, n=10, m=8)
        m.box(V(x + 2, 0.86, -23), (4.7, 1.82, 3), 31)
        m.box(V(x + 2, 1.85, -23), (4.97, 0.23, 3.24), 32)
        for k in (-1, 0, 1):
            m.box(V(x + 2 + k, 1, -21.46), (0.5, 0.74, 0.11), 35)
        m.box(V(x, 0.48, 2.37), (0.16, 1, 0.15), 31)
        m.box(V(x, 0.83, 2.37), (0.17, 0.17, 0.16), 32)


def vehicle(m, x, t, u, impact):
    engine = x == 17
    hot = abs(x) == 12
    w = 1.78 if engine else 2.86
    rattle = 0.038 * sin(42 * t + x) if hot else 0
    kick = impact if x >= 12 else 0
    A = roll((rattle * 0.42 if hot else 0) + kick * (0.16 if hot else -0.12))
    center = V(x - (0.34 if engine else 0.13) * kick, 1.78 + rattle + 0.48 * abs(kick), 0)

    def p(a, b, c):
        return center + A @ V(a, b, c)

    def b(a, h, z, l, y, d, k, B=eye3):
        m.box(p(a, h, z), (l, y, d), k, R=A @ B)

    body = 31 if engine else 32 if hot else 49
    b(0, -0.82, 0, 2 * w + 0.22, 0.29, 2.07, 35)
    b(0, 0.08, 0, 2 * w, 1.66, 2.04, body)
    b(0, 0.94, 0, 2 * w + 0.02, 0.145, 2.1, 25 if hot else 31)
    b(0, 1.04, 0, 2 * w - 0.09, 0.092, 1.78, 31)
    for d in (-1, 1):
        b(d * w * 0.61, 1.15, 0, 0.8, 0.18, 1.01, 25)
        b(d * w * 0.61, -1.01, 0, 1.21, 0.33, 1.63, 35)
        b(d * (w + 0.085), -0.56, 0, 0.19, 1.22, 1.43, 35)
        for offset in (-0.34, 0.34):
            wx = d * w * 0.61 + offset
            for side in [-1, 1]:
                m.ball(p(wx, -1.18, 0.82 * side), (0.346, 0.346, 0.134), 35, R=A, n=12, m=8)
            m.ball(p(wx, -1.18, 0.953), (0.19, 0.19, 0.039), 25, n=12, m=8)
            b(wx, -1.18, 1, 0.25, 0.043, 0.032, 31, roll(-u / 0.346))
    b(0, -0.38, 1.034, 2 * w, 0.126, 0.042, 48 if hot else 32 if engine else 31)
    b(0, 0.792, 1.036, 2 * w, 0.085, 0.044, 48 if hot else 35)
    if engine:
        for d in (-1, 1):
            b(w + 0.012, 0.34, 0.454 * d, 0.074, 0.63, 0.79, 35)
            b(w + 0.044, -0.33, 0.67 * d, 0.095, 0.22, 0.33, 46)
            b(1.08 * d, 0.31, 1.04, 0.74, 0.67, 0.07, 35)
            b(d * 0.4, 1.46, 0, 0.083, 1.14, 0.08, 35, roll(d * 0.8))
        b(0, 1.88, 0, 0.84, 0.08, 1.15, 35)
        b(w + 0.045, -0.05, 0, 0.083, 0.17, 2.06, 32)
        b(w + 0.1, -0.76, 0, 0.24, 0.23, 2.12, 32)
        for i in range(6):
            b(0, -0.065 + i * 0.122, 1.05, 1.10, 0.059, 0.08, 35)
        for i, k in enumerate((23, 31, 48)):
            b(w + 0.111, -0.33 + 0.077 * i, 0, 0.026, 0.08, 0.59, k)
        return
    for d in (-1, 1):
        b(2.47 * d, -0.019, 1.036, 0.55, 1.43, 0.046, 48 if hot else 35)
        b(2.47 * d, 0.289, 1.071, 0.35, 0.464, 0.041, 35 if hot else 49)
        b(2.17 * d, -0.23, 1.1, 0.04, 0.83, 0.05, 31)
        b(2.47 * d, -0.78, 1.13, 0.63, 0.067, 0.25, 25)
    for i in range(-2, 3):
        a = i * 0.822
        b(a, 0.118, 1.04, 0.737, 0.706, 0.069, 31)
        b(a, 0.118, 1.085, 0.66, 0.62, 0.05, 35)
        if hot:
            for h in (-0.06, 0.107, 0.274):
                b(a, h, 1.119, 0.68, 0.029, 0.022, 25)
        else:
            b(a, 0.33, 1.114, 0.6, 0.046, 0.02, 49)
    b(0, 0.685, 1.117, 2.4 if hot else 1.03, 0.432, 0.066, 50 if hot else 51)
    if x == -12:
        for d in (-1, 1):
            m.rod(p(-w - 0.25, -0.28, 0.48 * d), p(-w - 0.25, 0.67, -0.48 * d), 0.071, 46)
            m.ball(p(-w - 0.16, -0.45, 0.81 * d), 0.105, 32)


def crash(m, t):
    dt = t - HIT
    x = 19.08 + max(0, -dt) * 14
    for d in (-1, 1):
        m.box(V(x, 0.74, d * 0.73), (0.34, 1.44, 0.23), 35)
        m.box(V(x + 0.42, 0.65, d * 0.73), (0.2, 1.52, 0.18), 25, R=roll(0.68))
    m.box(V(x, 1.21, 0), (0.37, 0.62, 2.72), 32)
    for j in range(-2, 3):
        m.box(V(x - 0.19, 1.21, 0.54 * j), (0.04, 0.59, 0.235), 31)
    if dt < 0:
        return
    for i in range(44):
        a = i * 2.4
        age = dt - 0.013 * (i % 9)
        if not 0 <= age < 0.54:
            continue
        v = V(7 * cos(a), 3 + 7 * abs(sin(a)), 2 + 3 * sin(i * 5))
        start = V(18.89, 1.29, 0.75)

        def pos(q):
            return start + q * v - V(0, 12 * q * q, 0)

        m.rod(pos(age), pos(age + 0.045), 0.039 if i % 3 else 0.065, 46 if i % 3 else 48)
    for i in range(7):
        q = dt - 0.032 * i
        if 0 < q < 0.56:
            m.ball(
                V(18.82 + q * 2 * cos(i), 1.38 + q * (3 + sin(i)), 0.61 + q * sin(i)),
                0.13 + q * 0.62,
                31,
                n=10,
                m=7,
            )


def cabin(m, t, ac):
    # Cutaway: passenger faces +Z. The window opens onto moving scenery.
    dt = t - 6.67
    j = 0 if ac else 0.17 * sin(dt * 31) * exp(-1.4 * max(0, dt))
    m.box(V(0, -0.13, 1), (11, 0.25, 6), 44)
    m.box(V(0, 4.28, 1), (11, 0.16, 6), 31)
    for h in (0.56, 4.22):
        m.box(V(0, h, -1.4), (11, 1.48, 0.18), 31 if ac else 32)
    for d in (-1, 1):
        m.box(V(2.97 * d, 2.39, -1.4), (2.44, 2.28, 0.18), 49 if ac else 32)
        m.box(V(1.72 * d, 2.39, -1.28), (0.1, 2.32, 0.13), 35)
        for i in range(4):
            m.box(
                V(d * (1.55 + 0.105 * i), 2.45, -1.12 + 0.07 * (i % 2)),
                (0.12, 2.46, 0.13),
                49 if ac else 48,
            )
    for h in (1.31, 3.48):
        m.box(V(0, h, -1.29), (3.51, 0.11, 0.13), 35)
    if not ac:
        for h in (1.83, 2.48, 3.12):
            m.box(V(0, h, -1.35), (3.5, 0.045, 0.063), 25)
    for i in range(-4, 6):
        x = i * 6 - (t * 9) % 6
        m.box(V(x, 1.21, -10), (3, 2.4, 3), 31)
        m.box(V(x, 2.5, -10), (3.22, 0.23, 3.32), 32)
        m.ball(V(x + 2.5, 1.47, -7), (1.05, 1.58, 1), 23)
    m.box(V(0, 0.08, -11), (90, 0.28, 20), 23)
    seat = 49 if ac else 44
    m.box(V(0, 0.61, -0.28), (2.21, 0.29, 0.82), seat)
    m.box(V(0, 1.31, -0.49), (2.21, 1.63, 0.31), seat)
    for d in (-1, 1):
        m.box(V(0.95 * d, 0.93, 0), (0.22, 0.74, 1.26), 35)
        m.box(V(0.95 * d, 1.31, 0), (0.23, 0.09, 1.29), 31)
    if ac:
        m.box(V(0, 1.98, -0.313), (1.38, 0.55, 0.053), 31)
        sip = ease(8.32, 8.94, t) * (1 - ease(9.27, 9.85, t))
        cup = V(0.47 - 0.4 * sip, 1.43 + 0.67 * sip, 0.61 + 0.05 * sip)
        hands = [V(-0.86, 1.44, 0.38), cup + V(0.213, 0, 0)]
        bob = -0.56
        face = "blink" if 8.96 < t < 9.28 else "smile"
        lean = -0.074 + 0.14 * sip
        m.box(V(0, 3.81, -1.22), (1.25, 0.44, 0.06), 51)
    else:
        jump = 0.45 * abs(sin(dt * 6.1)) + 0.38 * ease(7.54, 7.8, t)
        bob = -0.53 + jump
        hands = [
            V(d * (0.77 + 0.09 * sin(dt * 19 + d)), 2.42 + jump + 0.19 * sin(dt * 21 * d), 0.3)
            for d in (-1, 1)
        ]
        face = "surprised"
        lean = 0.11 + j * 0.61
        m.box(V(0, 3.81, -1.22), (2.42, 0.44, 0.06), 50)
        for d in [-1, 1]:
            for k in range(3):
                a = 0.35 + k * 0.39
                q = V(d * cos(a), sin(a), 0)
                h = V(0, 2.32 + jump, 0.15)
                m.rod(h + q * 0.73, h + q * (0.96 + 0.09 * sin(29 * t)), 0.038, 46)
    feet = [(V(d * 0.29, 0, 1.12), 1) for d in (-1, 1)]
    pose(
        m,
        t,
        ren if ac else pip,
        V(0, 0, 0),
        feet=feet,
        hands=hands,
        bob=bob,
        expression=face,
        lean=lean,
        bank=j,
        turn=0.09 * sin(t * 4) if ac else -j,
        nod=0.04 if ac else -0.13,
        id="relaxed" if ac else "startled",
    )
    if ac:
        m.shape(cup, [0.001, 0.139, 0.176, 0.164, 0.001], [-0.15, -0.15, 0.15, 0.154, 0.14], 31, n=22)
        m.ball(cup + V(0, 0.155, 0), (0.149, 0.01, 0.149), 44)
        for i in range(3):
            q = (t * 1.33 + i / 3) % 1
            m.ball(cup + V(0.04 * sin(8 * q), 0.19 + 0.34 * q, 0), (0.018, 0.05, 0.019), 31)


def animate(m, t):
    if m.shot in ("panic", "chai"):
        cabin(m, t, m.shot == "chai")
        return
    dt = max(0, t - HIT)
    u = 14 * min(t, HIT)
    kick = sin(17 * dt) * exp(-3.4 * dt)
    landscape(m, u)
    for x in (-12, -6, 0, 6, 12, 17):
        vehicle(m, x, t, u, kick)
    if m.shot == "buffer":
        crash(m, t)


shots = [
    Shot(
        "express",
        0,
        [
            (0, (24, 2.08, 4.8), (17, 1.7, 0), 56, -7),
            (0.68, (19, 3.8, 8), (13.9, 1.55, 0), 57, 3),
            (1.22, (13, 2.78, 6.86), (12, 1.79, 0), 55, 0),
        ],
        light="noon",
    ),
    Shot(
        "sweep",
        1.22,
        [
            (1.22, (13, 3.15, 7), (12, 1.75, 0), 56, 1),
            (1.7, (4, 7.3, 10), (2, 1.51, 0), 64, -8),
            (2.12, (-9, 4.5, 8), (-10, 1.71, 0), 59, 3),
            (2.5, (-15, 2.74, 7.65), (-12, 1.7, 0), 56, 5),
        ],
        sd=0.155,
        fast=((1.35, 2.3),),
    ),
    Shot(
        "middle",
        2.5,
        [
            (2.5, (-15, 2.74, 7.65), (-12, 1.7, 0), 56, 5),
            (3, (-21, 10, 4), (-2, 1.4, 0), 59, -4),
            (3.4, (-18, 7, 5), (-10, 1.65, 0), 53, -2),
            (4.2, (-5, 4.6, 9), (-2.88, 1.62, 0), 54, 1),
            (4.86, (-0.8, 2.89, 7), (0, 1.83, 0), 55, 0),
            (5.5, (1.2, 2.48, 5.1), (0, 1.92, 0), 52, 0),
        ],
        light="noon",
    ),
    Shot(
        "buffer",
        5.5,
        [
            (5.5, (24.4, 3.6, 7), (18.6, 1.68, 0), 62, -5),
            (6, (20.5, 2.39, 7.3), (18.49, 1.47, 0), 59, 0),
            (6.16, (19.7, 2.51, 6.8), (18.61, 1.56, 0), 57, 1),
            (6.24, (18.4, 2.99, 7.6), (18.26, 1.31, 0), 62, -14),
            (6.33, (17, 2.23, 8.8), (17.15, 1.9, 0), 61, 13),
            (6.47, (15.8, 3.52, 10.7), (15.9, 1.46, 0), 64, -9),
            (6.66, (13, 3.3, 11.8), (13.1, 1.6, 0), 62, 2),
        ],
        sd=0.144,
        fast=((6.1, 6.55),),
    ),
    Shot(
        "panic",
        6.66,
        [
            (6.66, (-0.68, 2, 5.87), (0, 2.09, 0), 59, -6),
            (7, (0.36, 2.63, 4.58), (0, 2.54, 0), 58, 4),
            (7.37, (-0.34, 2.29, 4.06), (0, 2.43, 0), 56, -4),
            (7.68, (0.09, 2.85, 3.15), (0, 2.46, 0), 58, 3),
            (7.8, (0.22, 2.98, 2.85), (0, 2.62, 0), 58, 2),
        ],
        sd=0.135,
    ),
    Shot(
        "chai",
        7.8,
        [
            (7.8, (0.85, 2.18, 6), (0, 2.07, 0), 55, 0),
            (8.46, (0.39, 2.26, 5.2), (0, 2.07, 0), 54, 0),
            (8.94, (0, 2.51, 4.4), (0, 2.14, 0), 51, 0),
            (10, (-0.42, 2.48, 4.29), (0, 2.13, 0), 50, 0),
        ],
        light="noon",
    ),
]
scene = Scene(
    length=10.0,
    fps=30,
    shots=shots,
    world=world,
    animate=animate,
    cast=(pip, ren),
    signs=("EXPRESS", "GENERAL", "AC"),
    music=0,
    cues=[
        (0, "rumble"),
        (0.68, "pass"),
        (1.22, "click"),
        (1.75, "pass"),
        (2.12, "thump"),
        (2.7, "click"),
        (3.4, "click"),
        (3.68, "pass"),
        (4.38, "chime"),
        (5.5, "pass"),
        (6.16, "crack"),
        (6.19, "thump"),
        (6.27, "click"),
        (6.37, "crack"),
        (6.66, "thump"),
        (7.22, "click"),
        (7.68, "thump"),
        (7.98, "click"),
        (8.94, "chime"),
    ],
)
