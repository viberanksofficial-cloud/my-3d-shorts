"""2 AM Gulab Jamun Heist. Absolute seconds, +Y up, +Z toward camera."""

from math import sin, cos, pi, exp
import numpy as np
from engine.core import V, up, roll, rot, tilt, eye3, lerp, ease
from engine.scene import Scene
from engine.camera import Shot
from engine.characters import pose
from engine.characters.presets import pip, ren
from engine.animation import steps

# SCENE_API surface hooks. Cool window light, amber night lamp and fridge spill.
shader = """
void deform(inout vec3 p,inout vec3 n){}
void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit){
 float key=.38+.62*smoothstep(-.4,.85,dot(n,vec3(-.48,.72,.46)));
 float pool=smoothstep(20.18,20.83,tm)*exp(-.41*dot(p.xz-vec2(.87,-.4),p.xz-vec2(.87,-.4)));
 if(k==35)col=vec3(.37,.50,.68)*(.52+.25*key+.095*a)+.05*grit;
 if(k==25)col=vec3(.49,.70,.89)*(.45+.54*key)+.25*col;
 if(k==23)col=vec3(.14,.93,.58)*key;
 if(k==24)col=vec3(2.93,2.32,1.50)*key;
 if(k==31)col=vec3(2.37,1.77,1.20)*key+.12*col;
 if(k==32)col=vec3(3.12,.52,.22)*key+.17*col;
 if(k==22)col=vec3(2.56,.60,.124)*key+.17*grit+vec3(1.56,.82,.50)*pow(max(0.,dot(n,normalize(vec3(-.38,.6,.72)))),17.);
 if(k==44)col=col*vec3(1.85,1.50,1.29)+vec3(.24,.11,.07)+vec3(.16,.30,.41)*max(0.,n.y)*(1.-smoothstep(1.28,1.47,abs(p.x-.4*p.z+.45)));
 if(k==48)col=col*vec3(3.1,2.26,1.60)+vec3(.35,.08,.01);
 if(k==49)col=vec3(.39,1.42,1.59)*(.53+.47*key)+vec3(.34,.67,.68)*pool;
 col+=vec3(1.72,.53,.095)*exp(-1.47*length(p-vec3(-1.84,1.47,-1.27)))*(1.-smoothstep(10.3,10.4,tm));
 col+=vec3(.56,1.16,1.01)*pool*(.25+.64*max(0.,n.y));
}
"""


def world(m):
    m.box(V(0, -0.47, 0), (36, 0.34, 24), 35)
    for i in range(-10, 11):
        h = 1.6 + 0.55 * sin(3.4 * i)
        m.box(V(i * 1.42, h / 2, -8.5), (1.34, h, 0.7), 35)
        for j in range(3):
            if (i + j) % 4:
                m.box(
                    V(i * 1.42 + (j - 1) * 0.34, h - 0.29, -8.13),
                    (0.16, 0.22, 0.045),
                    46,
                )
    for i in range(48):
        m.ball(
            V(-10 + (i * 3.71) % 19, 2.2 + (i * 1.71) % 7, -9.8), 0.031, 24, n=7, m=5
        )


def line(m, pts, r, k):
    for a, b in zip(pts, pts[1:]):
        m.rod(a, b, r, k, n=8)


def ring(m, o, rx, ry, r, k, B=eye3):
    line(
        m,
        [o + B @ V(rx * cos(i * pi / 12), ry * sin(i * pi / 12), 0) for i in range(25)],
        r,
        k,
    )


def ping(m, o, s):
    for d in (-1, 1):
        line(
            m,
            [
                o + s * V(x * d, y, 0)
                for x, y in ((0.79, 0.25), (1.02, 0.53), (0.93, 0.56), (1.14, 0.88))
            ],
            0.034 * s,
            46,
        )
        m.rod(o + s * V(0.49 * d, 0.74, 0), o + s * V(0.59 * d, 1.02, 0), 0.03 * s, 31)


def jamun(m, o, r):
    m.ball(o, r, 22, n=25, m=16)
    for d in (-1, 1):
        m.ball(
            o + r * V(0.21 * d, 0.91, 0.32),
            r * V(0.25, 0.063, 0.091),
            31 if d == 1 else 23,
            R=rot(0.48 * d),
        )
    m.ball(o + r * V(-0.39, 0.48, 0.782), r * V(0.134, 0.075, 0.056), 31, R=roll(0.58))


def bowl(m, o, r):
    m.shape(
        o,
        r * V(0.005, 0.53, 0.68, 0.93, 1, 0.98, 0.91, 0.54, 0.01),
        r * V(-0.44, -0.44, -0.37, -0.055, 0.17, 0.24, 0.24, -0.25, -0.26),
        31,
    )
    m.shape(o, r * V(0.95, 1.015, 1.012), r * V(-0.04, 0.13, 0.16), 32)
    m.ball(o + up * 0.09 * r, r * V(0.84, 0.065, 0.84), 22)


def window(m, x, y, w, h, z):
    for d in (-1, 1):
        a = x + d * w / 2
        m.box(V(a + d * 6, 3.6, z), (12, 9, 0.21), 35)
        m.box(V(a, y + h / 2, z + 0.14), (0.13, h + 0.27, 0.29), 25)
        for j in range(4):
            m.box(
                V(a - d * (0.09 * j - 0.09), y + h / 2, z + 0.26 + 0.049 * (j % 2)),
                (0.114, h + 0.24, 0.078),
                32 if j % 2 else 22,
            )
        m.box(V(a - d * 0.06, y + 0.39 * h, z + 0.38), (0.44, 0.107, 0.092), 48)
    m.box(V(x, y / 2 - 0.13, z), (w, y + 0.26, 0.21), 35)
    m.box(V(x, y + h + 2, z), (w, 4, 0.21), 35)
    for v in (y - 0.09, y + h + 0.08):
        m.box(V(x, v, z + 0.12), (w + 0.53, 0.18, 0.51), 31)
    m.ball(V(x + 0.67, y + h - 0.55, z - 1.19), (0.41, 0.41, 0.069), 24, n=30, m=18)


def hall(m, t, sag=0):
    for i in range(-10, 11):
        if i:
            m.box(V(0.74 * i, -0.075, 0), (0.726, 0.15, 13), 44)
    for i in range(-5, 6):

        def edge(z):
            return V(0, -sag * max(0, 1 - ((z - 0.24) / 2.66) ** 2), z)

        a, b = edge(i - 0.5), edge(i + 0.5)
        B = tilt(-np.arctan2(b[1] - a[1], 1))
        m.box(
            (a + b) * 0.5 - B @ V(0, 0.074, 0),
            (0.727, 0.148, np.linalg.norm(b - a) + 0.003),
            44,
            R=B,
        )
    if t > 7.58:
        return
    window(m, 0.49, 1.13, 2.82, 3.66, -1.92)
    m.box(V(0.49, 2.96, -1.91), (0.067, 3.66, 0.09), 25)
    m.box(V(0.49, 2.68, -1.91), (2.82, 0.072, 0.11), 25)
    o = V(-2.07, 3.56, -1.67)
    m.ball(o, (0.808, 0.808, 0.108), 48, n=44)
    m.ball(o + V(0, 0, 0.059), (0.731, 0.731, 0.086), 24, n=44)
    for j in range(12):
        a = j * pi / 6
        m.box(
            o + V(0.613 * sin(a), 0.613 * cos(a), 0.139),
            (0.036, 0.1, 0.032),
            8,
            R=roll(-a),
        )
    p = o + V(0, 0, 0.178)
    for a, l, r, k in [
        (pi / 3, 0.417, 0.043, 8),
        (0, 0.563, 0.03, 8),
        (pi + int(t) * pi / 30, 0.495, 0.013, 32),
    ]:
        m.rod(p, p + l * V(sin(a), cos(a), 0), r, k)
    m.ball(p, 0.061, 32)
    m.box(V(-2.19, 1.01, -1.37), (1.42, 0.13, 0.69), 44)
    for x in (-2.74, -1.66):
        m.box(V(x, 0.5, -1.31), (0.11, 1, 0.16), 44)
    m.shape(
        V(-1.84, 1.08, -1.27),
        [0.07, 0.22, 0.19, 0.08, 0.04, 0.03, 0.13],
        [0, 0.03, 0.094, 0.12, 0.38, 0.46, 0.48],
        48,
    )
    m.shape(V(-1.84, 1.46, -1.27), [0.28, 0.29, 0.17, 0.16], [0, 0.03, 0.38, 0.40], 46)


def cushion(m, heel, yaw, squash):
    B = rot(yaw)
    h = 0.204 - 0.047 * squash
    o = heel + B @ V(0, -h + 0.027, 0.083)
    a = np.linspace(-1, 1, 15)
    x, z = np.meshgrid(a, a)
    v = np.sqrt(np.maximum(0, (1 - x * x) * (1 - z * z)))
    for d in (-1, 1):
        q = np.stack(
            [
                0.345 * x * (0.9 + 0.1 * z * z),
                d * (0.017 + h * v),
                0.543 * z * (0.92 + 0.08 * x * x),
            ],
            axis=2,
        )
        m.add((q[::-1] if d > 0 else q) @ B.T + o, 24, closed=False)
        line(
            m,
            [o + B @ V(0.345 * d * (0.9 + 0.1 * u * u), 0, 0.543 * u) for u in a],
            0.022,
            31,
        )
        line(
            m,
            [o + B @ V(0.345 * u, 0, 0.543 * d * (0.92 + 0.08 * u * u)) for u in a],
            0.022,
            31,
        )
        line(
            m,
            [
                o + B @ V(0.324 * cos(u), (0.096 + h) * sin(u), d * 0.108 * cos(u))
                for u in np.linspace(0, pi, 16)
            ],
            0.034,
            32,
        )
    m.ball(o + up * (h + 0.09), 0.06, 48)


def tiptoe(m, t):
    hall(m, t)
    q = 1.58 * t
    o = V(-1.87 + q * 0.29, 0, 0)
    feet = steps(
        q,
        lambda j, d: V(-1.87 + (j + 0.5) * 0.29, 0, -d * 0.22),
        heading=lambda j: 1.32,
    )
    h, H = pose(
        m,
        t,
        pip,
        o,
        yaw=1.32,
        turn=-0.6 + 0.21 * sin(t * 3.25),
        nod=0.04 + 0.135 * sin(4 * t),
        lean=0.14,
        bank=0.042 * sin(q * pi),
        feet=feet,
        bob=-0.13 + 0.085 * sin(q * pi) ** 2,
        hands=[
            o
            + V(0.51 + 0.15 * d * cos(q * pi), 2.04 + 0.12 * sin(t * 6 + d), -d * 0.37)
            for d in (-1, 1)
        ],
        expression="smile" if 1.38 < t < 2.12 else "determined",
    )
    s = ease(1.27, 1.54, t) * (1 - ease(2.12, 2.47, t))
    if s > 0.02:
        c = h + V(0.64, 1.14, 0.15)
        for i in range(2):
            m.ball(
                h + V(0.38 + i * 0.11, 0.59 + 0.136 * i, 0.18),
                s * (0.041 + 0.024 * i),
                24,
            )
        m.ball(c, s * V(0.55, 0.393, 0.071), 24, n=25)
        bowl(m, c + s * V(0, -0.096, 0.16), 0.302 * s)
        jamun(m, c + s * V(0, 0.092, 0.161), 0.19 * s)


def squeak(m, t):
    q = ease(2.83, 4.46, t)
    age = max(0, t - 4.6)
    sag = 0.122 * ease(4.44, 4.62, t) + 0.052 * sin(36 * age) * exp(-6 * age)
    hall(m, t, sag)
    o = V(-0.66 + 0.32 * q, 0, 0)
    foot = V(-0.94 + 0.94 * q, 0.41 * sin(pi * q) - sag, 0.24)
    f = ease(4.56, 4.79, t)
    h, H = pose(
        m,
        t,
        pip,
        o,
        yaw=1.2,
        turn=-0.55 - 0.43 * f,
        lean=0.16 - 0.27 * f,
        nod=0.44 - 0.28 * f,
        feet=[(foot, None, rot(1.34)), (V(-0.61, 0, -0.188), 0, rot(1.25))],
        hands=[o + V(0.33, 1.96 + f * 0.53, -d * (0.39 + 0.29 * f)) for d in (-1, 1)],
        bob=-0.05 - 0.42 * sag,
        expression="surprised" if f > 0.07 else "neutral",
    )
    if t > 4.55:
        ping(m, foot + V(0.06, 0.075, 0.24), 0.41 + 0.04 * sin(55 * t))
    if t > 4.94:
        ping(m, h, 0.66)


def padded(m, t):
    hall(m, t)
    q = (t - 5.38) * 1.87 + 0.14
    feet = steps(
        q,
        lambda j, d: V(-1.52 + 0.516 * j, 0.328, 0.056 - 0.476 * d),
        heading=lambda j: 1.32,
    )
    o = V(-1.52 + 0.516 * (q - 0.5), 0.365, 0)
    for pt, tag, B in feet:
        lift = max(0.0, pt[1] - 0.328)
        pt[1] += 0.86 * lift
        cushion(m, pt, 1.32, 1 - ease(0, 0.22, lift))
    pose(
        m,
        t,
        pip,
        o,
        yaw=0.67 + 0.36 * ease(6.1, 7.6, t),
        turn=-0.36,
        nod=0.37 - 0.29 * ease(6.77, 7.5, t),
        feet=feet,
        bank=0.148 * cos(q * pi),
        bob=-0.18 + 0.148 * sin(q * pi) ** 2,
        hands=[
            o + V(0.08 + d * 0.70, 1.93 + 0.29 * d * cos(q * pi), 0.29 - d * 0.33)
            for d in (-1, 1)
        ],
        expression="smile",
    )


def entry(m, t):
    hall(m, 8)
    for d in (-1, 1):
        x = 1.01 + d * 1.04
        m.box(V(x + d * 5, 3, -0.69), (10, 7, 0.16), 35)
        m.box(V(x, 2, -0.58), (0.12, 4.18, 0.277), 31)
    m.box(V(1.01, 5, -0.69), (2.1, 2, 0.16), 35)
    m.box(V(1.01, 4.04, -0.58), (2.22, 0.14, 0.277), 31)
    for i in range(17):
        x = 0.09 + i * 0.116
        y = 3.98 - 0.21 * abs(sin(pi * i / 8))
        m.ball(V(x, y, -0.342), (0.075, 0.085, 0.067), 48 if i % 2 else 32)
        if i % 2 == 0:
            m.ball(V(x, y - 0.132, -0.35), (0.056, 0.148, 0.036), 23)
    m.box(V(0, 2, -4.7), (12, 5, 0.16), 25)
    age = max(0, t - 9.66)
    s = ease(9.08, 9.94, t)
    w = ease(9.61, 9.79, t)
    A = rot(-0.86 * s + 0.105 * sin(56 * age) * exp(-4 * age))

    def p(x, y, z):
        return V(2.01, 0, -0.59) + A @ V(x, y, z)

    m.box(p(-1, 2, 0), (2, 3.98, 0.106), 44, R=A)
    for i in (-1, 1):
        for j in (-1, 1):
            m.box(p(-1 + j * 0.438, 2 + i * 0.86, 0.071), (0.766, 1.43, 0.048), 22, R=A)
            m.box(p(-1 + j * 0.438, 2 + i * 0.86, 0.096), (0.66, 1.31, 0.058), 44, R=A)
    knob = p(-1.81, 1.92, 0.192)
    m.rod(p(-1.81, 1.92, 0.021), knob, 0.05, 48)
    m.ball(knob, 0.121, 48)
    o = V(-0.53, 0.33, 0.26)
    feet = [
        (o + V(-0.13, 0, 0.44), 0, rot(0.98)),
        (o + V(0.21, 0, -0.37), 0, rot(0.98)),
    ]
    for foot, _, B in feet:
        cushion(m, foot, 0.98, 1)
    hand = lerp(o + V(0.39, 1.48, 0.29), knob, ease(7.86, 8.77, t))
    h, H = pose(
        m,
        t,
        pip,
        o,
        feet=feet,
        yaw=1.02,
        turn=0.01 - 0.83 * w,
        lean=0.21 * s - 0.30 * w,
        bank=0.11 * w,
        bob=-0.1 - 0.23 * w,
        nod=0.13 - 0.25 * w,
        hands=[
            lerp(o + V(0.3, 1.28, -0.35), o + V(-0.525, 2.66, 0.025), w),
            lerp(hand, o + V(0.522, 2.68, 0.309), w),
        ],
        expression="squint" if age > 0 else "determined",
    )
    if age > 0:
        for j in range(3):
            size = 0.33 + j * 0.25 + 0.057 * sin(48 * age - j)
            line(
                m,
                [
                    V(0.445 + size * cos(a), 2.69 + size * sin(a), 0.185)
                    for a in np.linspace(-0.91, 0.91, 15)
                ],
                0.038,
                46 if j != 1 else 24,
            )
        ping(m, h, 0.66)


HUB = V(-1.05, 6.42, 0.32)


def kitchen(m, t):
    for i in range(-5, 6):
        for j in range(-2, 4):
            m.box(
                V(i * 1.48, -0.095, j * 1.48),
                (1.46, 0.19, 1.46),
                25 if (i + j) % 2 else 35,
            )
    window(m, -2.47, 2.34, 2.97, 4.02, -2.48)
    m.box(V(0, 7.51, 0.08), (20, 0.18, 15), 35)
    for x in [-4.54, -3.39, -2.24, -1.09, 2.94, 4.09]:
        m.box(V(x, 0.76, -1.94), (1.142, 1.51, 0.89), 35)
        m.box(V(x, 0.817, -1.44), (1.08, 1.324, 0.094), 23)
        m.box(V(x, 1.23, -1.366), (0.395, 0.064, 0.069), 48)
        m.box(V(x, 1.56, -1.91), (1.158, 0.123, 1.12), 31)
    for x in (-3.5, 2.53):
        for i, k in enumerate([32, 23, 48]):
            o = V(x + i * 0.43, 1.63, -1.84)
            m.shape(o, [0.01, 0.15, 0.15, 0.12, 0.01], [0, 0.04, 0.37, 0.44, 0.45], k)
            m.box(o + 0.45 * up, (0.29, 0.063, 0.29), 31)
    m.rod(HUB, HUB + up * 1.08, 0.048, 25)
    m.shape(
        HUB,
        [0.03, 0.19, 0.35, 0.36, 0.31, 0.08],
        [0, 0.06, 0.135, 0.214, 0.31, 0.392],
        48,
    )
    for i in range(3):
        B = rot(2 * pi * i / 3 + 2.96 * t)
        m.box(HUB + B @ V(0.42, 0.182, 0), (0.52, 0.086, 0.15), 48, R=B)
        m.box(HUB + B @ V(1.18, 0.18, 0), (1.3, 0.07, 0.338), 31, R=B)
        m.ball(HUB + B @ V(1.79, 0.18, 0), (0.199, 0.038, 0.169), 31, R=B)
        m.box(HUB + B @ V(1.66, 0.19, 0), (0.069, 0.083, 0.344), 32, R=B)
    # Hinge, door trim and grip share the same rotation.
    angle = 0.38 * ease(20.04, 21.22, t) + 1.77 * ease(21.08, 21.76, t)
    B = rot(angle)

    def p(x, y, z):
        return V(1.94, 0, -0.48) + B @ V(x, y, z)

    m.box(V(0.86, 2.38, -1.988), (2.19, 4.55, 0.18), 49)
    for x in (-0.167, 1.886):
        m.box(V(x, 2.35, -1.246), (0.14, 4.52, 1.447), 49)
        m.box(V(x, 2.35, -0.511), (0.129, 4.49, 0.047), 24)
        m.box(
            V(x + (0.101 if x < 0 else -0.101), 2.02, -1.077), (0.045, 3.63, 0.081), 24
        )
    m.box(V(0.86, 0.16, -1.213), (2.2, 0.15, 1.411), 31)
    m.box(V(0.86, 4.244, -1.239), (2.192, 0.833, 1.477), 49)
    m.box(V(0.86, 4.24, -0.437), (2.192, 0.768, 0.155), 49)
    m.box(V(0.86, 3.87, -1.18), (2.11, 0.071, 1.35), 24)
    m.box(V(0.86, 4.37, -0.34), (0.696, 0.08, 0.055), 31)
    m.box(p(-1.08, 2.004, 0.026), (2.15, 3.642, 0.144), 49, R=B)
    m.box(p(-1.08, 2.004, -0.059), (2.07, 3.556, 0.041), 31, R=B)
    for y in (0.76, 2.52):
        m.box(p(-1.08, y, -0.138), (1.68, 0.17, 0.14), 49, R=B)
    m.box(p(-1.937, 2.04, 0.199), (0.072, 0.85, 0.072), 31, R=B)
    for y in (1.63, 2.45):
        m.box(p(-1.937, y, 0.148), (0.129, 0.095, 0.131), 48, R=B)
    m.box(p(-0.94, 2.78, 0.108), (0.677, 0.789, 0.023), 31, R=B @ roll(0.109))
    m.ball(p(-1, 3.09, 0.142), 0.071, 32)
    m.ball(p(-0.93, 2.68, 0.136), (0.245, 0.102, 0.028), 32, R=B)
    for i in [-1, 0, 1]:
        m.ball(
            p(-0.935 + i * 0.13, 2.772 + 0.069 * (1 - abs(i)), 0.168),
            (0.087, 0.087, 0.051),
            22,
            R=B,
        )
    return p(-1.937, 2.089, 0.213)


def belt(m, o, B):
    m.shape(
        o,
        [0.366, 0.388, 0.385, 0.373],
        [0.088, 0.116, 0.238, 0.253],
        48,
        R=B,
        n=24,
        depth=0.882,
    )
    m.box(o + B @ V(0, 0.169, 0.337), (0.166, 0.125, 0.052), 35, R=B)


def stunt(m, t):
    kitchen(m, t)
    rise = ease(10.55, 11.32, t)
    haul = ease(11.21, 11.97, t)
    cast = ease(12.14, 12.74, t)
    swing = ease(13.04, 13.91, t)
    down = ease(13.83, 15.92, t)
    flip = ease(15.43, 16.19, t)
    o = V(-2.54 + 0.52 * haul, 1.08 + 1.79 * rise + 0.836 * haul, -2.95 + 1.39 * haul)
    o = lerp(o, V(-1.06, 4.22, 0.39), swing)
    o += V(
        0.165 * sin(2 * pi * down), -2.08 * down + 0.336 * sin(flip * pi), -0.07 * down
    )
    spin = pi * (ease(13.04, 13.94, t) - flip)
    yaw = 0.08 + 0.32 * haul - 0.42 * swing + 0.82 * flip
    lean = 0.29 * (1 - haul) - 0.048 * down
    B = rot(yaw) @ roll(spin) @ tilt(lean)
    feet = []
    hands = []
    knot = o + B @ V(-0.312, 0.135, -0.135)
    for d in (-1, 1):
        leg = ease(11.08 + 0.084 * d, 11.88 + 0.084 * d, t)
        f = V(
            -2.46 + 0.274 * d,
            0.042 + 2.30 * ease(10.85, 11.45 + 0.038 * d, t) + 0.35 * sin(pi * leg),
            -3.55 + 1.75 * ease(11.4 + 0.039 * d, 11.99 + 0.039 * d, t),
        )
        target = o + B @ V(
            0.205 * d, -1.323 + 0.13 * (1 - flip) * sin(5 * t + d), 0.05 + 0.136 * d
        )
        feet.append((lerp(f, target, ease(12.94, 13.25, t)), None, B))
        palm = V(-2.45 + 0.448 * d, 2.416, -2.31)
        throw = o + V(
            0.38 * d + 0.255, 0.54 + 1.065 * sin(pi * ease(11.91, 12.92, t)), 0.205
        )
        grip = lerp(palm, throw, ease(11.63, 12.11, t))
        if d == -1:
            grip = lerp(grip, knot + V(-0.067, 0.227, 0.16), ease(12.26, 12.78, t))
        reach = o + B @ V(
            d * (0.716 + 0.18 * sin(pi * down)), 0.894 + 0.17 * cos(5 * t + d), 0.142
        )
        hands.append(lerp(grip, reach, ease(12.88, 13.47, t)))
    pose(
        m,
        t,
        pip,
        o - 1.36 * up,
        yaw=yaw,
        lean=lean,
        bank=spin,
        feet=feet,
        hands=hands,
        nod=-0.4 * ease(11.65, 12.04, t) * (1 - ease(12.9, 13.12, t)) + 0.192 * down,
        turn=-0.14 + 0.3 * ease(14.13, 15.12, t),
        expression="surprised" if 13.01 < t < 13.59 else "determined",
    )
    belt(m, o, B)
    if t >= 11.88:
        end = lerp(hands[1], HUB, cast) + V(0, 0.39 * sin(cast * pi), 0)
        mid = (knot + end) * 0.5 + V(-0.27, -0.58, 0.28) * (1 - cast)
        line(
            m,
            [
                lerp(lerp(knot, mid, u), lerp(mid, end, u), u)
                for u in np.linspace(0, 1, 14)
            ],
            0.032,
            48,
        )
        size = 0.396 - 0.287 * ease(12.62, 12.91, t)
        ring(m, end, size, size, 0.034, 48, tilt(1.18))
        if 12.76 < t < 13.08:
            ping(m, HUB, 0.41)


def papa(m, t):
    # The bowl rises, the single sweet disappears into the bite, then the hush.
    bite = ease(22.48, 23.14, t)
    chew = sin((t - 23.06) * 25) * ease(23, 23.13, t) * (1 - ease(23.59, 23.91, t))
    hush = ease(23.52, 24.06, t)
    o = V(0.89, 0.235, -1.026)
    c = V(1.24 - 0.18 * bite, 2.22 + 0.325 * bite + 0.048 * chew, -0.401)
    hand = lerp(V(0.306, 1.76, -0.65), V(0.72, 2.739, -0.414), hush)
    h, H = pose(
        m,
        t,
        ren,
        o,
        yaw=-0.18,
        turn=-0.077 - 0.24 * ease(25.36, 25.96, t),
        nod=0.17 * (1 - bite) + 0.062 * chew,
        bank=0.027 * sin(3 * t),
        hands=[hand, c + V(0.245, -0.035, 0)],
        expression=(
            "blink" if 23.08 < t < 23.39 else "smile" if t > 26.32 else "neutral"
        ),
    )

    def p(x, y, z):
        return h + H @ V(x, y, z)

    for d in (-1, 1):
        ring(m, p(0.163 * d, -0.007, 0.475), 0.135, 0.12, 0.014, 8, H)
        m.rod(p(d * 0.298, 0, 0.475), p(d * 0.481, 0.03, 0.03), 0.014, 8)
        m.ball(
            p(0.076 * d, -0.132 + 0.01 * chew, 0.464),
            (0.10, 0.034, 0.024),
            8,
            R=H @ roll(-0.26 * d),
        )
    m.rod(p(-0.04, 0.012, 0.49), p(0.04, 0.012, 0.49), 0.014, 8)
    bowl(m, c, 0.326)
    if t < 23.17:
        jamun(
            m,
            lerp(c + up * 0.153, p(0, -0.192, 0.502), bite),
            0.182 * (1 - 0.96 * ease(22.97, 23.17, t)),
        )
    if hush > 0.02:
        end = lerp(hand + up * 0.099, p(0.015, -0.102, 0.60), hush)
        m.rod(hand, end, 0.042, 8)
        m.ball(end, 0.043, 8)
    if 23.53 < t < 26.52:
        m.ball(
            p(0, -0.203, 0.44),
            (0.065, 0.015 + 0.019 * (1 + sin(t * 29)), 0.014),
            8,
            R=H,
        )


def finish(m, t):
    knob = kitchen(m, t)
    drop = 0.8 * (1 - ease(16.19, 16.53, t))
    step = ease(17.12, 17.71, t)
    shock = ease(21.32, 21.74, t)
    crouch = 0.37 * sin(pi * ease(16.42, 16.96, t))
    o = V(-1.06 + 0.31 * step, drop, 0.32)
    feet = [
        (V(-1.26, drop, 0.47), None if drop else 0, rot(0.8)),
        (
            V(-0.86 + 0.494 * step, drop + 0.278 * sin(pi * step), 0.197),
            None if drop or 0 < step < 1 else int(step),
            rot(0.92),
        ),
    ]
    grip = lerp(o + V(0.41, 1.58, -0.36), knob, ease(19.02, 19.93, t))
    grip = lerp(grip, o + V(0.34, 2.29, -0.39), ease(20.87, 21.35, t))
    lean = 0.14 * step - 0.34 * shock
    h, H = pose(
        m,
        t,
        pip,
        o,
        yaw=0.82,
        turn=0.18 - 0.46 * shock,
        nod=0.13 - 0.22 * step + 0.08 * sin(3 * t),
        lean=lean,
        bob=-crouch,
        feet=feet,
        hands=[o + V(-0.29, 1.75 + 0.69 * shock, 0.47), grip],
        expression="surprised" if t > 21.35 else "smile" if t > 18.1 else "determined",
    )
    hip = o + up * (1.36 - crouch)
    belt(m, hip, rot(0.82) @ tilt(lean))
    if t < 17.11:
        m.rod(
            lerp(hip + V(-0.32, 0.135, 0.11), HUB, 0.99 * ease(16.62, 17.11, t)),
            HUB,
            0.032,
            48,
        )
    if t > 20.17:
        for j in range(9):
            q = (t * 1.13 + j * 0.382) % 1
            m.ball(
                V(-0.17 + 0.24 * sin(j * 5), 0.7 + j * 0.315 + 0.43 * q, -0.24),
                0.005 + 0.03 * sin(pi * q),
                24,
                n=8,
                m=6,
            )
        m.uniforms.update(flash=0.068 * ease(20.17, 20.68, t), burst=(0, 2.65, -0.35))
    if 21.42 < t < 21.98:
        ping(m, h, 0.67)
    if m.shot == "papa":
        papa(m, t)


def animate(m, t):
    actions = {
        "tiptoe": tiptoe,
        "squeak": squeak,
        "padded": padded,
        "entry": entry,
        "stunt": stunt,
    }
    actions.get(m.shot, finish)(m, t)


def night(name, start, keys, sd=0.16, fast=()):
    return Shot(
        name,
        start,
        keys,
        light="night",
        shadow=((0, 3, 0), 12),
        sd=sd,
        fast=fast,
        rim=1.09,
    )


shots = [
    night(
        "tiptoe",
        0,
        [
            (0, (-2.01, 3.57, 1.67), (-2.07, 3.56, -1.67), 52, -5),
            (0.52, (-1.86, 3.53, 2.33), (-2.05, 3.52, -1.64), 52, -3),
            (1.22, (-0.54, 2.66, 4.72), (-1.06, 2.27, -0.04), 55, 1),
            (2.07, (0.44, 2.07, 4.57), (-0.55, 2.32, 0.07), 56, 3),
            (2.72, (1.12, 1.43, 4.17), (-0.43, 1.67, 0.08), 54, 4),
        ],
    ),
    night(
        "squeak",
        2.72,
        [
            (2.72, (-0.44, 0.79, 3.42), (-0.625, 0.48, 0.09), 50, 4),
            (3.82, (0.42, 0.61, 2.56), (-0.17, 0.20, 0.19), 48, 1),
            (4.6, (0.44, 0.41, 2.17), (0.049, -0.068, 0.19), 55, -4),
            (4.8, (0.44, 0.48, 2.4), (0.05, 0.025, 0.18), 53, -3),
            (5.23, (0.59, 2.61, 2.62), (-0.31, 2.78, 0.08), 49, 4),
            (5.42, (0.29, 2.82, 2.05), (-0.41, 2.68, 0.07), 52, 2),
        ],
        0.126,
        ((4.77, 5.29),),
    ),
    night(
        "padded",
        5.38,
        [
            (5.38, (-0.66, 2.6, 5.22), (-1.63, 1.84, 0.08), 54, -3),
            (6.08, (-0.13, 1.64, 4.28), (-1.11, 1.13, 0.06), 55, -6),
            (6.67, (-0.32, 0.82, 3.8), (-0.45, 0.255, 0), 56, 2),
            (7.18, (0.41, 1.05, 3.98), (0.02, 0.345, 0.03), 54, 4),
            (7.6, (1.24, 1.86, 5.26), (0.45, 1.79, 0.06), 55, 0),
        ],
    ),
    night(
        "entry",
        7.6,
        [
            (7.6, (-1.43, 2.72, 6.6), (0.47, 2.15, -0.16), 52, -4),
            (8.36, (-0.47, 2.42, 5.91), (0.47, 2.28, -0.1), 54, 1),
            (9.14, (0.51, 2.17, 4.36), (-0.16, 2.18, -0.16), 54, 2),
            (9.66, (1.14, 2.69, 4.7), (0.12, 2.56, -0.12), 52, -3),
            (9.92, (0.75, 2.81, 4.23), (-0.207, 2.68, 0.13), 58, 6),
            (10.4, (-0.02, 2.95, 2.83), (-0.66, 2.86, 0.24), 51, -4),
        ],
        0.145,
    ),
    night(
        "stunt",
        10.38,
        [
            (10.38, (-2.24, 3.61, 2.63), (-2.48, 3.44, -2.48), 46, -4),
            (11.14, (-1.47, 3.18, 3.55), (-2.4, 4.02, -2.41), 46, 3),
            (11.77, (-0.83, 3.53, 4.66), (-2.03, 4.07, -1.69), 50, 3),
            (12.28, (-2.82, 3.81, 5.38), (-1.59, 4.99, -0.49), 60, -6),
            (12.85, (-3.79, 4.8, 5.16), (-1.43, 5.42, -0.11), 58, -7),
            (13.47, (-1.97, 4.25, 7.63), (-1.55, 3.99, 0.28), 60, -1),
            (14.12, (-0.34, 3.44, 6.8), (-0.68, 3.05, 0.23), 61, 6),
            (14.90, (0.47, 1.53, 5.14), (-0.611, 1.52, 0.31), 59, 3),
            (15.41, (-0.69, 1.15, 5.03), (-0.97, 1.18, 0.27), 60, -3),
            (15.83, (-1.87, 1.96, 7.38), (-1.48, 2.39, 0.2), 60, -5),
            (16.22, (-1.47, 1.74, 5.76), (-0.84, 2.32, 0.25), 58, 0),
        ],
        0.166,
        ((13.16, 13.88), (15.56, 16.16)),
    ),
    night(
        "land",
        16.22,
        [
            (16.22, (-1.47, 1.74, 5.76), (-0.84, 2.32, 0.25), 58, 0),
            (16.57, (-0.71, 1.02, 5), (-0.78, 1.25, 0.18), 58, -3),
            (17.46, (-0.15, 1.6, 4.68), (-0.53, 1.65, 0.11), 52, 1),
            (18.22, (0.19, 2.41, 4.26), (-0.22, 2.54, 0.16), 51, 3),
            (18.98, (0.47, 2.77, 3.27), (-0.38, 2.62, 0.17), 47, 0),
        ],
    ),
    night(
        "open",
        18.98,
        [
            (18.98, (-1.29, 2.9, 5.32), (0.16, 2.43, -0.13), 52, -2),
            (20.02, (-0.48, 2.25, 4.5), (-0.19, 2.37, 0.13), 48, 1),
            (20.76, (0.37, 2.63, 3.6), (-0.33, 2.55, 0.34), 49, 3),
            (21.32, (0.29, 2.93, 3.4), (-0.47, 2.81, 0.38), 47, 0),
        ],
    ),
    night(
        "papa",
        21.32,
        [
            (21.32, (-0.8, 2.94, 5.73), (0.19, 2.54, -0.18), 51, -3),
            (21.86, (-0.27, 2.81, 5.42), (0.13, 2.57, -0.22), 54, 0),
            (22.49, (0.52, 2.9, 3.3), (0.88, 2.61, -0.65), 46, 2),
            (23.06, (0.94, 3.07, 2.37), (0.93, 2.81, -0.59), 47, -2),
            (24.06, (0.59, 3.12, 2.61), (0.79, 2.86, -0.67), 47, 0),
            (25.38, (0.18, 3.04, 2.64), (0.8, 2.86, -0.69), 45, 0),
            (26.15, (-0.32, 2.95, 5.62), (0.03, 2.65, -0.12), 55, 1),
            (27, (-0.41, 2.73, 5.52), (0.03, 2.6, -0.09), 54, 0),
        ],
    ),
]
cues = [
    (0.36, "click"),
    (0.74, "step"),
    (1.38, "chime"),
    (2.34, "step"),
    (3.82, "pass"),
    (4.6, "crack"),
    (5.38, "pass"),
    (5.84, "thump"),
    (6.38, "step"),
    (6.91, "thump"),
    (7.45, "step"),
    (8.76, "click"),
    (9.66, "crack"),
    (10.38, "wind"),
    (11.68, "pass"),
    (12.49, "pass"),
    (12.76, "click"),
    (13.57, "wind"),
    (15.46, "pass"),
    (16.54, "step"),
    (17.7, "step"),
    (18.62, "chime"),
    (20.2, "click"),
    (20.62, "chime"),
    (21.6, "thump"),
    (23.06, "click"),
    (24.06, "click"),
    (26.52, "chime"),
]
scene = Scene(
    length=27.0,
    fps=30,
    shots=shots,
    world=world,
    animate=animate,
    cast=(pip, ren),
    cues=cues,
    music=0,
    shader=shader,
)
