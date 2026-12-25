"""2 AM Gulab Jamun Heist — Indian 3D comedic Short (27.0s)."""

from math import sin, cos, pi, exp
import numpy as np
from engine.scene import Scene
from engine.camera import Shot
from engine.characters import pose
from engine.characters.presets import pip, ren
from engine.core import V, roll, eye3, ease


def yaw(a):
    c, s = cos(a), sin(a)
    return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]], float)


def world(m):
    # Ground plane outside windows
    m.box(V(0, -0.45, -18), (90, 0.3, 40), 23)
    for j in range(-4, 5):
        m.box(V(j * 6, 1.4, -14), (0.5, 2.8, 0.5), 22)
        m.ball(V(j * 6, 3.2, -14), (1.7, 2.0, 1.6), 23, n=10, m=8)


def hallway_room(m, t, door_ang=0.0, creak_amt=0.0):
    # Wooden plank floor (planks along X, one loose board dips on creak)
    for i in range(-8, 9):
        dip = -0.09 * creak_amt if i == 1 else 0.0
        tilt = roll(0.05 * creak_amt) if i == 1 else eye3
        col = 44 if i % 2 else 22
        m.box(V(i * 0.72, -0.08 + dip, 0.5), (0.68, 0.16, 7.5), col, R=tilt)

    # Back wall, left wall, ceiling (midnight cool teal-blue + white trim)
    m.box(V(0, 2.6, -2.2), (14, 5.4, 0.25), 49)
    m.box(V(0, 0.18, -2.06), (14, 0.36, 0.08), 31)
    m.box(V(-5.8, 2.6, 0.5), (0.25, 5.4, 8.0), 49)
    m.box(V(0, 5.3, 0.5), (14, 0.25, 8.0), 31)

    # Moonlit hallway window on back-left wall
    m.box(V(-3.1, 2.85, -2.05), (2.1, 1.9, 0.12), 35)
    m.box(V(-3.1, 2.85, -2.09), (1.85, 1.65, 0.06), 35)
    m.ball(V(-3.55, 3.25, -2.03), (0.28, 0.28, 0.05), 46, n=14, m=10)
    for sx, sy in [(-2.6, 3.35), (-2.9, 2.95), (-2.45, 2.65)]:
        m.ball(V(sx, sy, -2.03), (0.05, 0.05, 0.03), 31, n=8, m=6)
    m.box(V(-3.1, 2.85, -1.98), (0.08, 1.85, 0.08), 31)
    m.box(V(-3.1, 2.85, -1.98), (2.0, 0.08, 0.08), 31)

    # 2:00 AM Wall Clock + Sign
    m.ball(V(-0.3, 3.65, -2.03), (0.56, 0.56, 0.08), 48, n=18, m=10)
    m.ball(V(-0.3, 3.65, -1.98), (0.48, 0.48, 0.05), 31, n=18, m=10)
    # 12 o'clock minute hand + 2 o'clock hour hand
    m.rod(V(-0.3, 3.65, -1.92), V(-0.3, 4.02, -1.92), 0.025, 35)
    m.rod(V(-0.3, 3.65, -1.92), V(-0.04, 3.80, -1.92), 0.032, 32)
    m.box(V(-0.3, 2.78, -2.02), (1.45, 0.42, 0.08), 50)

    # Framed family painting / hallway shelf
    m.box(V(1.65, 3.1, -2.03), (1.1, 1.35, 0.09), 22)
    m.box(V(1.65, 3.1, -1.98), (0.9, 1.15, 0.05), 48)

    # Kitchen Door Frame on right side (x = 3.7)
    m.box(V(3.7, 2.6, -2.02), (1.75, 3.55, 0.16), 35)
    m.box(V(3.7, 4.55, -2.01), (1.7, 0.42, 0.08), 51)
    # Hinged wooden door swinging open around x = 2.92, z = -1.96
    hinge = V(2.92, 1.72, -1.96)
    R_door = yaw(door_ang)
    m.box(hinge + R_door @ V(0.78, 0, 0.05), (1.56, 3.35, 0.12), 22, R=R_door)
    m.box(hinge + R_door @ V(0.78, 0.65, 0.12), (1.1, 1.1, 0.05), 44, R=R_door)
    m.box(hinge + R_door @ V(0.78, -0.75, 0.12), (1.1, 1.0, 0.05), 44, R=R_door)
    # Brass doorknob + rusty hinges
    m.ball(hinge + R_door @ V(1.38, -0.05, 0.16), 0.085, 48, n=12, m=8)
    for hy in (0.7, 2.7):
        m.box(V(2.92, hy, -1.89), (0.10, 0.24, 0.10), 25)

    # Comic creak shock lines on floorboard
    if creak_amt > 0.05:
        for k in range(5):
            a = 0.35 + k * 0.6
            p1 = V(0.75 + 0.32 * cos(a), 0.14 + 0.12 * sin(a), 0.35)
            p2 = p1 + V(0.45 * cos(a), 0.42 + 0.18 * sin(t * 36 + k), 0.15)
            m.rod(p1, p2, 0.036, 46 if k % 2 == 0 else 32)

    # Comic SCREECH sound-wave zigzags from hinges when door opens
    if door_ang > 0.08:
        pulse = 0.8 + 0.25 * sin(t * 42)
        for k in range(6):
            ang = -0.6 + k * 0.28
            base = V(2.92, 2.55, -1.78)
            p1 = base + V(0.28 * cos(ang), 0.28 * sin(ang), 0.1)
            p2 = base + V((0.75 + 0.22 * pulse) * cos(ang), (0.75 + 0.22 * pulse) * sin(ang), 0.35)
            m.rod(p1, p2, 0.042, 46 if k % 2 == 0 else 32)


def draw_pillow_foot(m, pos):
    # Giant fluffy white pillow strapped onto foot with red ribbon
    m.ball(pos + V(0, 0.18, 0.08), (0.42, 0.22, 0.56), 31, n=14, m=10)
    m.box(pos + V(0, 0.20, 0.08), (0.86, 0.08, 0.14), 32)
    m.box(pos + V(0, 0.20, 0.08), (0.14, 0.46, 0.14), 32)


def kitchen_room(m, t, fridge_open=0.0, fan_spin=True):
    # Checkerboard kitchen tiles
    for ix in range(-5, 6):
        for iz in range(-3, 5):
            col = 31 if (ix + iz) % 2 == 0 else 49
            m.box(V(ix * 1.15, -0.08, iz * 1.15), (1.12, 0.16, 1.12), col)

    # Kitchen walls & ceiling
    m.box(V(0, 2.9, -2.5), (13, 6.0, 0.25), 49)
    m.box(V(-4.9, 2.9, 0.8), (0.25, 6.0, 8.5), 49)
    m.box(V(4.9, 2.9, 0.8), (0.25, 6.0, 8.5), 49)
    m.box(V(0, 5.85, 0.8), (13, 0.25, 8.5), 31)

    # Open night window on left kitchen wall (entry point for spy)
    m.box(V(-4.72, 3.6, -0.3), (0.14, 1.85, 2.05), 35)
    m.ball(V(-4.76, 4.05, -0.75), (0.05, 0.26, 0.26), 46, n=12, m=8)

    # Kitchen counter on left & right of fridge
    for side in (-1, 1):
        cx = side * 2.85
        m.box(V(cx, 0.82, -1.75), (2.7, 1.64, 1.25), 22)
        m.box(V(cx, 1.68, -1.72), (2.82, 0.12, 1.35), 35)
        # Upper cabinets
        m.box(V(cx, 3.95, -2.0), (2.5, 1.15, 0.72), 48)
        m.box(V(cx, 3.95, -1.62), (0.05, 1.05, 0.04), 35)
    # Steel jars on right counter
    for j, col in enumerate((31, 32, 48)):
        m.shape(V(2.1 + j * 0.52, 1.92, -1.65), [0.001, 0.14, 0.15, 0.13, 0.001], [-0.18, -0.18, 0.18, 0.22, 0.22], col, n=16)

    # Overhead 3D Ceiling Fan
    fan_hub = V(0.0, 5.15, 0.25)
    m.rod(V(0.0, 5.85, 0.25), fan_hub, 0.06, 25)
    m.ball(fan_hub, (0.28, 0.12, 0.28), 48, n=14, m=8)
    ang0 = (t * 2.4) if fan_spin else 0.4
    for b in range(3):
        ba = ang0 + b * (2 * pi / 3)
        R_b = yaw(ba)
        m.box(fan_hub + R_b @ V(0.85, 0.0, 0.0), (1.35, 0.05, 0.26), 31, R=R_b)

    # Tall 3D Fridge at center-back (x = 0, z = -1.65)
    fx, fz = 0.0, -1.65
    # Back, sides, top, bottom of fridge shell (open in front so interior is visible!)
    m.box(V(fx, 1.85, fz - 0.62), (2.18, 3.7, 0.16), 31)
    m.box(V(fx - 1.02, 1.85, fz), (0.16, 3.7, 1.28), 31)
    m.box(V(fx + 1.02, 1.85, fz), (0.16, 3.7, 1.28), 31)
    m.box(V(fx, 3.64, fz), (2.18, 0.16, 1.28), 31)
    m.box(V(fx, 0.08, fz), (2.18, 0.16, 1.28), 31)
    # Glowing interior light panel + shelves
    m.box(V(fx, 3.45, fz - 0.2), (1.65, 0.10, 0.45), 46)
    for sy in (1.05, 1.95, 2.82):
        m.box(V(fx, sy, fz - 0.12), (1.88, 0.06, 0.96), 49)
    # Milk bottle & containers inside fridge
    m.shape(V(fx - 0.62, 2.24, fz - 0.15), [0.001, 0.13, 0.13, 0.06, 0.06, 0.001], [-0.26, -0.26, 0.08, 0.18, 0.28, 0.28], 31, n=14)
    m.box(V(fx + 0.58, 2.15, fz - 0.18), (0.38, 0.34, 0.34), 32)
    m.box(V(fx - 0.55, 1.25, fz - 0.15), (0.48, 0.32, 0.42), 48)

    # Hinged Fridge Door (hinge on right edge x = +1.05, z = fz + 0.64)
    d_hinge = V(fx + 1.05, 1.85, fz + 0.64)
    R_f = yaw(-fridge_open * 1.85)
    m.box(d_hinge + R_f @ V(-1.05, 0.0, 0.07), (2.16, 3.68, 0.15), 31, R=R_f)
    # Freezer seam & sleek metallic handles
    m.box(d_hinge + R_f @ V(-1.05, 0.85, 0.16), (2.16, 0.05, 0.04), 25, R=R_f)
    m.box(d_hinge + R_f @ V(-1.85, 0.15, 0.22), (0.09, 0.88, 0.12), 25, R=R_f)
    m.box(d_hinge + R_f @ V(-1.85, 1.25, 0.22), (0.09, 0.46, 0.12), 25, R=R_f)
    # Magnetic fridge sign
    m.box(d_hinge + R_f @ V(-1.05, 1.28, 0.16), (1.18, 0.38, 0.05), 51, R=R_f)

    # Warm fridge light rays pouring out as door opens
    if fridge_open > 0.12:
        for k in range(5):
            lx = -0.75 + k * 0.38
            m.rod(V(fx + lx, 3.25, fz + 0.35), V(fx + lx * 1.45, 0.65, fz + 1.95), 0.025, 46)


def gulab_jamun_bowl(m, pos, eaten=False):
    # Steel katori bowl
    m.shape(pos, [0.001, 0.17, 0.26, 0.23, 0.001], [-0.11, -0.11, 0.09, 0.11, 0.06], 31, n=20)
    # Golden syrup pool inside bowl
    m.ball(pos + V(0, 0.04, 0), (0.21, 0.02, 0.21), 48, n=16, m=8)
    # Shiny dark-brown Gulab Jamun piece
    if not eaten:
        m.ball(pos + V(0.02, 0.09, 0.02), (0.105, 0.095, 0.105), 22, n=14, m=10)
        m.ball(pos + V(-0.02, 0.13, 0.05), (0.03, 0.02, 0.03), 46, n=8, m=6)


def papa_accessories(m, head_pos, turn=0.0):
    # Classic round glasses + thick mustache tracked to Papa's head
    R_h = yaw(turn)
    for d in (-1, 1):
        m.ball(head_pos + R_h @ V(d * 0.145, 0.03, 0.34), (0.095, 0.085, 0.025), 35, R=R_h, n=14, m=8)
        m.ball(head_pos + R_h @ V(d * 0.145, 0.03, 0.35), (0.065, 0.058, 0.02), 49, R=R_h, n=12, m=8)
    m.rod(head_pos + R_h @ V(-0.06, 0.03, 0.35), head_pos + R_h @ V(0.06, 0.03, 0.35), 0.018, 35)
    # Thick curved mustache
    for d in (-1, 1):
        m.box(head_pos + R_h @ V(d * 0.095, -0.105, 0.35), (0.16, 0.055, 0.045), 35, R=R_h @ roll(-d * 0.22))


def animate(m, t):
    if m.shot == "sneak":
        hallway_room(m, t)
        u = ease(0.0, 2.72, t)
        px = -2.4 + 2.7 * u
        step_cyc = sin(t * 7.2)
        lf = V(px - 0.18 + 0.18 * step_cyc, max(0, 0.22 * step_cyc), 0.2)
        rf = V(px + 0.18 - 0.18 * step_cyc, max(0, -0.22 * step_cyc), 0.55)
        pose(
            m, t, pip, V(px, 0, 0.38),
            feet=[(lf, 1), (rf, 1)],
            hands=[V(px - 0.45, 1.35 + 0.08 * step_cyc, 0.72), V(px + 0.62, 1.48 - 0.08 * step_cyc, 0.18)],
            bob=-0.22 + 0.06 * abs(step_cyc),
            expression="smile",
            lean=0.22,
            turn=1.15,
            nod=0.08,
            id="pip_sneak",
        )
        return

    if m.shot == "creak":
        dt = max(0.0, t - 4.28)
        creak_amt = exp(-2.4 * dt) * abs(sin(dt * 28)) if t >= 4.28 else 0.0
        hallway_room(m, t, creak_amt=creak_amt)
        step_down = ease(2.72, 4.28, t)
        px = 0.3 + 0.45 * step_down
        shock = ease(4.28, 4.46, t)
        jump = 0.22 * sin(min(pi, dt * 6.5)) if t >= 4.28 else 0.0
        lf = V(px - 0.22, 0.0, 0.25)
        rf = V(px + 0.28, 0.24 * (1 - step_down) + 0.05 * creak_amt, 0.42)
        pose(
            m, t, pip, V(px, 0, 0.35),
            feet=[(lf, 1), (rf, 1)],
            hands=[
                V(px - 0.65, 1.45 + 0.85 * shock + jump, 0.65),
                V(px + 0.68, 1.50 + 0.85 * shock + jump, 0.15),
            ],
            bob=-0.16 + jump,
            expression="surprised" if t >= 4.28 else "smile",
            lean=-0.12 * shock + 0.18 * (1 - shock),
            bank=0.14 * sin(dt * 34) * exp(-2.5 * dt) if t >= 4.28 else 0.0,
            turn=0.35 if t >= 4.28 else 1.05,
            nod=-0.12 * shock,
            id="pip_creak",
        )
        return

    if m.shot == "pillows":
        hallway_room(m, t)
        u = ease(5.38, 7.60, t)
        px = 0.65 + 1.85 * u
        cyc = sin(t * 7.5)
        lf = V(px - 0.24 + 0.22 * cyc, max(0, 0.26 * cyc), 0.15)
        rf = V(px + 0.24 - 0.22 * cyc, max(0, -0.26 * cyc), 0.58)
        draw_pillow_foot(m, lf)
        draw_pillow_foot(m, rf)
        pose(
            m, t, pip, V(px, 0.14, 0.36),
            feet=[(lf + V(0, 0.22, 0), 1), (rf + V(0, 0.22, 0), 1)],
            hands=[V(px - 0.52, 1.58 + 0.12 * cyc, 0.72), V(px + 0.56, 1.58 - 0.12 * cyc, 0.05)],
            bob=-0.06 + 0.10 * abs(cyc),
            expression="smile",
            lean=0.06,
            bank=0.11 * cyc,
            turn=0.95,
            id="pip_pillows",
        )
        return

    if m.shot == "door":
        open_u = ease(8.76, 9.85, t)
        screech_dt = max(0.0, t - 9.14)
        hallway_room(m, t, door_ang=open_u * 1.15)
        px = 2.45
        lf = V(px - 0.22, 0.0, -0.42)
        rf = V(px + 0.22, 0.0, -0.18)
        draw_pillow_foot(m, lf)
        draw_pillow_foot(m, rf)
        wince = ease(9.14, 9.36, t)
        shk = 0.14 * sin(screech_dt * 38) * exp(-1.8 * screech_dt) if t >= 9.14 else 0.0
        pose(
            m, t, pip, V(px, 0.14, -0.30),
            feet=[(lf + V(0, 0.22, 0), 1), (rf + V(0, 0.22, 0), 1)],
            hands=[
                V(px - 0.45 * wince - 0.35 * (1 - wince), 1.65 + 0.68 * wince, -0.52),
                V(px + 0.45 * wince + 0.55 * (1 - wince), 1.68 + 0.65 * wince, -1.25 * (1 - wince) - 0.45 * wince),
            ],
            bob=-0.12 - 0.14 * wince,
            expression="surprised" if t >= 9.14 else "smile",
            lean=-0.18 * wince + 0.14 * (1 - wince),
            bank=shk,
            turn=-0.25 if t >= 9.14 else 0.55,
            id="pip_door",
        )
        return

    if m.shot == "spy":
        kitchen_room(m, t, fridge_open=0.0, fan_spin=True)
        # Swing in from left window (10.38–12.4) then Mission-Impossible rappel down (12.4–16.22)
        swing_u = ease(10.38, 12.45, t)
        drop_u = ease(12.45, 16.05, t)
        px = -3.4 * (1 - swing_u) + 0.18 * sin(t * 2.8) * (1 - 0.7 * drop_u)
        py = 3.25 * (1 - drop_u) + 0.78 * drop_u + 0.22 * sin(swing_u * pi)
        pz = 0.25 + 0.15 * cos(t * 2.4)

        # Black spy rope from ceiling fan hub straight to Pip's waist harness
        fan_hub = V(0.0, 5.08, 0.25)
        waist = V(px, py + 0.82, pz)
        m.rod(fan_hub, waist, 0.042, 35)
        m.box(waist, (0.58, 0.14, 0.48), 35)

        lf = V(px - 0.48, py + 0.22 + 0.08 * sin(t * 5), pz + 0.25)
        rf = V(px + 0.48, py + 0.22 - 0.08 * sin(t * 5), pz - 0.15)
        pose(
            m, t, pip, V(px, py, pz),
            feet=[(lf, 0), (rf, 0)],
            hands=[
                V(px - 0.78, py + 0.95 + 0.12 * sin(t * 4), pz + 0.28),
                V(px + 0.78, py + 0.95 - 0.12 * sin(t * 4), pz + 0.22),
            ],
            bob=0.0,
            expression="smile",
            lean=0.32 * (1 - drop_u) + 0.14 * drop_u,
            bank=0.18 * sin(t * 3.1),
            turn=0.15 * sin(t * 2.2),
            nod=0.12,
            id="pip_spy",
        )
        return

    if m.shot == "step":
        kitchen_room(m, t, fridge_open=0.0, fan_spin=False)
        u = ease(16.22, 18.98, t)
        pz = 0.65 - 0.42 * u
        lf = V(-0.24, 0.0, pz + 0.12)
        rf = V(0.24, 0.0, pz - 0.15)
        pose(
            m, t, pip, V(0.0, 0.0, pz),
            feet=[(lf, 1), (rf, 1)],
            hands=[
                V(-0.52, 1.38, pz - 0.1),
                V(-0.68 * u + 0.42 * (1 - u), 1.48 + 0.36 * u, pz - 0.62 * u),
            ],
            bob=-0.12 + 0.03 * sin(t * 4),
            expression="smile",
            lean=0.16 * u,
            turn=pi * 0.85,
            nod=-0.06,
            id="pip_step",
        )
        return

    if m.shot == "open":
        open_u = ease(19.25, 21.15, t)
        kitchen_room(m, t, fridge_open=open_u, fan_spin=False)
        px = -0.82 - 0.28 * open_u
        pz = 0.42 + 0.15 * open_u
        lf = V(px - 0.2, 0.0, pz + 0.15)
        rf = V(px + 0.22, 0.0, pz - 0.15)
        pose(
            m, t, pip, V(px, 0.0, pz),
            feet=[(lf, 1), (rf, 1)],
            hands=[
                V(px - 0.32, 1.45, pz + 0.1),
                V(px + 0.55, 1.72, pz - 0.55),
            ],
            bob=-0.08,
            expression="surprised" if open_u > 0.65 else "smile",
            lean=0.14 - 0.24 * open_u,
            turn=0.72,
            id="pip_open",
        )
        # Hint of Papa already standing inside the opening fridge!
        if open_u > 0.25:
            papa_pos = V(0.05, 0.0, -1.25)
            bowl_p = V(-0.32, 1.55, -0.62)
            gulab_jamun_bowl(m, bowl_p)
            pose(
                m, t, ren, papa_pos,
                feet=[(V(-0.2, 0, -1.2), 1), (V(0.28, 0, -1.15), 1)],
                hands=[bowl_p + V(-0.18, 0, 0.05), V(0.32, 1.65, -0.68)],
                bob=-0.05,
                expression="smile",
                turn=-0.12,
                id="papa_peek",
            )
            papa_accessories(m, papa_pos + V(0, 2.28, 0.02), turn=-0.12)
        return

    if m.shot == "papa":
        kitchen_room(m, t, fridge_open=1.0, fan_spin=False)
        # Papa casually chewing the last Gulab Jamun inside the glowing fridge, holding "shhh" finger up!
        papa_pos = V(0.05, 0.0, -1.12)
        chew = 0.045 * sin(t * 14.0) if t < 24.0 else 0.0
        shhh = ease(23.85, 24.35, t)
        bowl_p = V(-0.42, 1.58 + 0.03 * sin(t * 3), -0.45)
        gulab_jamun_bowl(m, bowl_p)
        # Right hand moves from chewing/holding up to lips ("Aawaz mat karna, Mummy jaag jayengi")
        r_hand = V(0.38 * (1 - shhh) + 0.05 * shhh, 1.72 * (1 - shhh) + 2.08 * shhh, -0.48 * (1 - shhh) - 0.56 * shhh)
        face = "blink" if (22.6 < t < 22.9 or 25.4 < t < 25.7) else "smile"
        pose(
            m, t, ren, papa_pos,
            feet=[(V(-0.22, 0.0, -1.1), 1), (V(0.32, 0.0, -1.05), 1)],
            hands=[bowl_p + V(-0.20, 0.0, 0.06), r_hand],
            bob=-0.04 + chew * 0.4,
            expression=face,
            lean=-0.04,
            turn=-0.08 + 0.06 * sin(t * 2.5),
            nod=chew * 1.4,
            id="papa_reveal",
        )
        papa_accessories(m, papa_pos + V(0, 2.29 + chew * 0.4, 0.04), turn=-0.08 + 0.06 * sin(t * 2.5))

        # Pip frozen in total shock on the left foreground
        px, pz = -1.35, 0.65
        pose(
            m, t, pip, V(px, 0.0, pz),
            feet=[(V(px - 0.22, 0, pz + 0.1), 1), (V(px + 0.22, 0, pz - 0.1), 1)],
            hands=[V(px - 0.48, 1.55, pz + 0.25), V(px + 0.45, 1.62, pz - 0.25)],
            bob=-0.05,
            expression="surprised",
            lean=-0.12,
            turn=0.95,
            id="pip_shock",
        )


shots = [
    Shot(
        "sneak",
        0.0,
        [
            (0.0, (-3.6, 2.75, 4.9), (-1.4, 2.05, -0.5), 54, -2),
            (1.35, (-1.6, 2.35, 4.5), (-0.4, 2.15, -0.8), 52, 0),
            (2.72, (0.2, 2.05, 4.2), (0.3, 1.75, 0.2), 51, 1),
        ],
        light="noon",
    ),
    Shot(
        "creak",
        2.72,
        [
            (2.72, (1.8, 1.35, 3.6), (0.65, 0.85, 0.3), 52, 0),
            (4.28, (1.45, 1.12, 3.15), (0.72, 0.65, 0.35), 50, -3),
            (4.42, (1.2, 2.15, 3.45), (0.75, 1.85, 0.35), 56, 8),
            (5.38, (1.1, 2.25, 3.75), (0.75, 1.85, 0.35), 54, 0),
        ],
        light="noon",
        sd=0.14,
    ),
    Shot(
        "pillows",
        5.38,
        [
            (5.38, (1.2, 1.15, 4.1), (0.85, 0.85, 0.35), 52, -2),
            (6.5, (2.1, 1.45, 4.25), (1.7, 1.15, 0.35), 53, 2),
            (7.60, (2.95, 1.75, 4.15), (2.45, 1.45, 0.2), 52, 0),
        ],
        light="noon",
    ),
    Shot(
        "door",
        7.60,
        [
            (7.60, (2.1, 2.1, 3.3), (3.15, 1.9, -1.4), 52, 0),
            (9.14, (2.35, 2.2, 2.95), (3.05, 2.0, -1.45), 50, 2),
            (9.32, (2.1, 2.35, 3.35), (2.75, 2.05, -0.9), 58, -10),
            (9.55, (2.55, 2.15, 3.4), (2.75, 2.05, -0.9), 57, 7),
            (10.38, (2.3, 2.2, 3.5), (2.65, 2.0, -0.8), 54, 0),
        ],
        light="noon",
        sd=0.14,
    ),
    Shot(
        "spy",
        10.38,
        [
            (10.38, (-1.8, 3.65, 5.4), (-2.6, 3.35, 0.1), 58, -4),
            (12.3, (1.2, 4.35, 5.8), (0.0, 3.85, 0.1), 60, 3),
            (14.2, (1.45, 2.85, 5.35), (0.0, 2.35, -0.3), 56, -2),
            (16.22, (0.95, 2.05, 4.85), (0.0, 1.75, -0.7), 54, 0),
        ],
        light="noon",
    ),
    Shot(
        "step",
        16.22,
        [
            (16.22, (1.85, 1.75, 3.95), (0.0, 1.75, -0.8), 52, 0),
            (17.6, (1.35, 1.95, 3.25), (0.0, 1.85, -1.0), 50, -2),
            (18.98, (1.05, 2.05, 2.75), (-0.1, 1.9, -1.1), 49, 0),
        ],
        light="noon",
    ),
    Shot(
        "open",
        18.98,
        [
            (18.98, (-1.45, 2.15, 3.85), (-0.25, 1.85, -1.0), 52, 0),
            (20.2, (-0.75, 2.2, 3.55), (-0.05, 1.95, -1.1), 51, 1),
            (21.32, (-0.25, 2.25, 3.25), (0.05, 2.05, -1.15), 50, 0),
        ],
        light="noon",
    ),
    Shot(
        "papa",
        21.32,
        [
            (21.32, (-0.85, 2.15, 3.65), (-0.25, 1.95, -0.95), 54, 0),
            (22.6, (0.35, 2.22, 2.95), (0.0, 2.0, -1.05), 50, 1),
            (24.1, (0.18, 2.25, 2.35), (0.02, 2.05, -1.08), 47, 0),
            (25.6, (0.08, 2.26, 1.92), (0.02, 2.08, -1.08), 44, -1),
            (27.0, (0.04, 2.26, 1.78), (0.02, 2.08, -1.08), 43, 0),
        ],
        light="noon",
    ),
]

scene = Scene(
    length=27.0,
    fps=30,
    shots=shots,
    world=world,
    animate=animate,
    cast=(pip, ren),
    signs=("HEIST", "2:00 AM", "FRIDGE"),
    music=0,
    cues=[
        (0.4, "step"),
        (1.2, "step"),
        (2.0, "step"),
        (4.28, "crack"),
        (4.36, "thump"),
        (5.9, "thump"),
        (6.7, "thump"),
        (7.4, "thump"),
        (8.8, "click"),
        (9.14, "crack"),
        (9.35, "crack"),
        (10.6, "wind"),
        (11.8, "pass"),
        (13.5, "wind"),
        (15.2, "pass"),
        (16.1, "thump"),
        (17.5, "click"),
        (19.3, "click"),
        (20.4, "chime"),
        (21.6, "thump"),
        (24.06, "chime"),
    ],
)
