"""Simplified hardware ghosts for scenes and preview renders.

These are intentionally schematic, not manufacturing models. Threads, hex
drives, and exact washer standards add visual noise and slow the viewer; the
goal is to show where each screw, washer, spring, ball, and insert belongs.
"""

from __future__ import annotations

from math import cos, radians, sin

from build123d import Cylinder, Part, Pos, Rot, Sphere, Torus

from .params import BALL_DETENT, COUPON, FACE_CAM, HARDWARE, PAWL


def _polar(radius: float, angle_deg: float) -> tuple[float, float]:
    a = radians(angle_deg)
    return (radius * cos(a), radius * sin(a))


def _cyl_radial(radius: float, length: float, center_r: float, angle_deg: float, z: float) -> Part:
    return (
        Pos(*_polar(center_r, angle_deg), z)
        * Rot(0, 0, angle_deg)
        * Rot(0, 90, 0)
        * Cylinder(radius, length)
    )


def _combine(parts: list[Part]) -> Part:
    out = parts[0]
    for part in parts[1:]:
        out += part
    return out


def pivot_stack() -> Part:
    """M4-ish pivot screw, washers, and nut."""

    h = HARDWARE
    shaft = Pos(0, 0, 5.5) * Cylinder(h.pivot_d / 2, 15.0)
    head = Pos(0, 0, 13.5) * Cylinder(3.6, 3.0)
    nut = Pos(0, 0, -1.3) * Cylinder(4.0, 2.6)
    lower_washer = Pos(0, 0, 3.85) * Cylinder(h.washer_od / 2, 0.7)
    upper_washer = Pos(0, 0, COUPON.base_thickness + COUPON.moving_thickness + 0.35) * Cylinder(
        h.washer_od / 2, 0.7
    )
    return _combine([shaft, head, nut, lower_washer, upper_washer])


def _radial_ring_spring(
    angle_deg: float,
    start_r: float,
    length: float,
    z: float,
    *,
    od: float,
    wire_d: float = 0.45,
    turns: int = 7,
) -> Part:
    """A stack of rings that reads as a compression spring in previews."""

    parts: list[Part] = []
    step = length / max(1, turns - 1)
    for i in range(turns):
        r = start_r + i * step
        parts.append(
            Pos(*_polar(r, angle_deg), z)
            * Rot(0, 0, angle_deg)
            * Rot(0, 90, 0)
            * Torus(od / 2 - wire_d / 2, wire_d / 2)
        )
    return _combine(parts)


def ball_detent_hardware() -> Part:
    """4 mm ball, small compression spring, heat-set insert, and M3 set screw."""

    h = HARDWARE
    b = BALL_DETENT
    angle = b.follower_angle
    z = COUPON.base_thickness + COUPON.moving_thickness / 2
    ball_r = COUPON.detent_r + h.ball_d / 2 - 0.25
    spring_start = ball_r + h.ball_d / 2 + 1.0
    spring_len = 8.0
    insert_center = COUPON.detent_r + h.ball_d + b.tower_len - h.m3_insert_len / 2
    set_screw_center = insert_center - 1.2
    return _combine(
        [
            Pos(*_polar(ball_r, angle), z) * Sphere(h.ball_d / 2),
            _radial_ring_spring(angle, spring_start, spring_len, z, od=3.1, turns=6),
            _cyl_radial(h.m3_insert_d / 2, h.m3_insert_len, insert_center, angle, z),
            _cyl_radial(1.5, 5.5, set_screw_center, angle, z),
        ]
    )


def pawl_hardware() -> Part:
    """Compression spring behind the pawl and an M3-ish back-stop screw."""

    p = PAWL
    angle = p.follower_angle
    z = COUPON.base_thickness + p.pawl_h / 2 + 0.25
    guide_inner = COUPON.disk_r + 1.0
    slider_tail = guide_inner + p.pawl_len
    spring_start = slider_tail + 1.2
    spring_len = max(4.0, p.tower_len - p.spring_wall - p.pawl_len - 2.0)
    screw_center = guide_inner + p.tower_len - p.spring_wall / 2
    return _combine(
        [
            _radial_ring_spring(angle, spring_start, spring_len, z, od=3.0, turns=5),
            _cyl_radial(HARDWARE.m3_clearance_d / 2, p.spring_wall + 2.0, screw_center, angle, z),
        ]
    )


def face_detent_hardware() -> Part:
    """Wave-washer/preload stack for the axial face-detent coupon."""

    z = COUPON.base_thickness + COUPON.moving_thickness + FACE_CAM.high_rise + 0.55
    wave_1 = Pos(0, 0, z) * Torus(HARDWARE.washer_od / 2 - 0.35, 0.28)
    wave_2 = Pos(0, 0, z + 0.55) * Torus(HARDWARE.washer_od / 2 - 0.35, 0.28)
    return _combine([pivot_stack(), wave_1, wave_2])
