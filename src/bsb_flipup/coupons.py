"""Parametric mechanism coupons for the flip-up hinge.

Coordinate convention:

* XY is the hinge rotation plane.
* +Z is print-up / pivot axis.
* The pivot is at the origin.
* The moving lever points along +X in the down position.

The fixed parts provide a bottom plate, elevated stop posts, and a follower
tower. The moving parts sit above the fixed plate on washers/spacers in the real
assembly, so the CAD keeps the pivot, stop, and retention features broad and
easy to inspect.
"""

from __future__ import annotations

from collections.abc import Callable
from math import cos, radians, sin

from build123d import Align, Box, Cylinder, Part, Pos, Rot, Wedge

from .params import BALL_DETENT, COUPON, FACE_CAM, HARDWARE, PAWL

Factory = Callable[[], Part]


def _polar(radius: float, angle_deg: float) -> tuple[float, float]:
    a = radians(angle_deg)
    return (radius * cos(a), radius * sin(a))


def _cyl_x(radius: float, length: float, center: tuple[float, float, float]) -> Part:
    """Cylinder with its axis along X."""

    return Pos(*center) * Rot(0, 90, 0) * Cylinder(radius, length)


def _hole_z(diameter: float, height: float, xy: tuple[float, float] = (0.0, 0.0)) -> Part:
    """Vertical through-hole cutter for parts whose lower face is near ``z=0``."""

    return Pos(xy[0], xy[1], height / 2 - 1.0) * Cylinder(diameter / 2, height)


def _washer_relief(thickness: float) -> Part:
    """Shallow relief for a metal washer around the pivot."""

    h = HARDWARE.washer_relief_depth
    return Pos(0, 0, thickness - h / 2) * Cylinder(HARDWARE.washer_od / 2, h + 0.05)


def _rounded_box(
    x: float,
    y: float,
    z: float,
    center: tuple[float, float, float],
) -> Part:
    """Box wrapper for later filleting; currently intentionally square/simple."""

    return Pos(*center) * Box(x, y, z)


def _fixed_base(include_stop_posts: bool = True) -> Part:
    """Common fixed plate with pivot hole, washer relief, and hard-stop posts."""

    c = COUPON
    h = HARDWARE
    base = _rounded_box(72, 78, c.base_thickness, (8, 0, c.base_thickness / 2))
    boss = Pos(0, 0, c.base_thickness / 2) * Cylinder(h.pivot_boss_d / 2, c.base_thickness)
    part = base + boss

    if include_stop_posts:
        for angle in (-14.0, c.stop_angle + 14.0):
            x, y = _polar(c.stop_r, angle)
            post = Pos(x, y, c.stop_post_h / 2) * Cylinder(c.stop_post_d / 2, c.stop_post_h)
            post -= Pos(x, y, c.stop_post_h / 2) * Cylinder(
                HARDWARE.m3_clearance_d / 2, c.stop_post_h + 0.2
            )
            part += post

    pivot_cut = _hole_z(h.pivot_hole_d, c.stop_post_h + 4)
    part -= pivot_cut
    part -= _washer_relief(c.base_thickness)
    return part


def _lever_blank() -> Part:
    """Moving lever with pivot disk, test-weight holes, and a broad stop tab."""

    c = COUPON
    h = HARDWARE
    t = c.moving_thickness
    disk = Pos(0, 0, t / 2) * Cylinder(c.disk_r, t)
    arm = Pos(c.lever_len / 2, 0, t / 2) * Box(c.lever_len, c.lever_width, t)
    stop_tab = Pos(*_polar(c.stop_r - 7.0, 0.0), t / 2) * Box(12.0, 18.0, t)
    part = disk + arm + stop_tab

    part -= _hole_z(h.pivot_hole_d, t + 2)
    part -= _washer_relief(t)
    for x in c.lever_holes:
        part -= _hole_z(c.lever_hole_d, t + 2, (x, 0.0))
    return part


def _edge_round_pocket(angle_deg: float, depth: float) -> Part:
    """Cutter for a broad circular bite into the rotating detent disk edge."""

    r = BALL_DETENT.pocket_width_d / 2
    cx, cy = _polar(COUPON.detent_r + r - depth, angle_deg)
    return Pos(cx, cy, COUPON.moving_thickness / 2) * Cylinder(r, COUPON.moving_thickness + 2)


def _rect_lock_pocket(angle_deg: float) -> Part:
    """Cutter for a rectangular pawl lock pocket at the disk edge."""

    p = PAWL
    center_r = COUPON.disk_r - p.pocket_depth / 2
    x, y = _polar(center_r, angle_deg)
    # Local X is radial depth, local Y is tangential width.
    return (
        Pos(x, y, COUPON.moving_thickness / 2)
        * Rot(0, 0, angle_deg)
        * Box(p.pocket_depth + 1.0, p.pocket_width, COUPON.moving_thickness + 2)
    )


def _ball_tower() -> Part:
    """Fixed stepped bore for ball + spring + M3 preload screw."""

    c = COUPON
    b = BALL_DETENT
    h = HARDWARE
    zc = c.base_thickness + c.moving_thickness / 2
    x_inner = c.detent_r + h.ball_d / 2 - 0.4
    center_x = x_inner + b.tower_len / 2
    tower = Pos(center_x, 0, zc) * Box(b.tower_len, b.tower_width, c.moving_thickness + 2)

    spring_center_x = center_x + b.spring_bore_extra / 2
    spring_len = b.tower_len + b.spring_bore_extra + 1.0
    spring = _cyl_x(h.spring_bore_d / 2, spring_len, (spring_center_x, 0, zc))
    mouth_center_x = x_inner + b.ball_mouth_depth / 2
    mouth = _cyl_x(h.ball_bore_d / 2, b.ball_mouth_depth + 0.2, (mouth_center_x, 0, zc))
    outer_x = center_x + b.tower_len / 2
    insert_len = h.m3_insert_len + 0.2
    insert = _cyl_x(h.m3_insert_d / 2, insert_len, (outer_x - insert_len / 2 + 0.05, 0, zc))
    tower -= spring + mouth + insert
    return tower


def _pawl_tower() -> Part:
    """Fixed guide for a printed sliding pawl."""

    c = COUPON
    p = PAWL
    zc = c.base_thickness + c.moving_thickness / 2
    x_inner = c.disk_r - 0.5
    center_x = x_inner + p.tower_len / 2
    tower = Pos(center_x, 0, zc) * Box(p.tower_len, p.tower_width, c.moving_thickness + 3)

    slot = Pos(center_x, 0, zc) * Box(
        p.tower_len + 2,
        p.slot_w + p.slot_clearance,
        p.slot_h + p.slot_clearance,
    )
    spring_bore = _cyl_x(HARDWARE.m3_clearance_d / 2, p.tower_len + 4, (center_x, 0, zc))
    release_window = Pos(center_x + 3.0, 0, zc + p.release_tab_h / 2) * Box(
        10.0, p.tower_width + 2, p.release_tab_h
    )
    tower -= slot + spring_bore + release_window
    return tower


def pivot_baseline_fixed() -> Part:
    """Fixed side of a plain M4 hinge coupon with hard stops."""

    return _fixed_base()


def pivot_baseline_lever() -> Part:
    """Moving lever for the plain hinge coupon."""

    return _lever_blank()


def ball_detent_fixed() -> Part:
    """Fixed plate with radial ball/spring follower tower."""

    return _fixed_base() + _ball_tower()


def ball_detent_lever_soft() -> Part:
    """Moving lever with two shallow force-to-overcome pockets."""

    part = _lever_blank()
    part -= _edge_round_pocket(0.0, BALL_DETENT.soft_depth)
    part -= _edge_round_pocket(-COUPON.stop_angle, BALL_DETENT.soft_depth)
    return part


def ball_detent_lever_firm() -> Part:
    """Moving lever with two deeper force-to-overcome pockets."""

    part = _lever_blank()
    part -= _edge_round_pocket(0.0, BALL_DETENT.firm_depth)
    part -= _edge_round_pocket(-COUPON.stop_angle, BALL_DETENT.firm_depth)
    return part


def locking_pawl_fixed() -> Part:
    """Fixed plate with a rectangular sliding-pawl guide and release window."""

    return _fixed_base() + _pawl_tower()


def locking_pawl_lever() -> Part:
    """Moving lever with two rectangular lock pockets for a positive pawl."""

    part = _lever_blank()
    part -= _rect_lock_pocket(0.0)
    part -= _rect_lock_pocket(-COUPON.stop_angle)
    return part


def locking_pawl_slider() -> Part:
    """Printed sliding pawl with rounded nose and thumb tab."""

    p = PAWL
    body = Pos(p.pawl_len / 2, 0, p.pawl_h / 2) * Box(p.pawl_len, p.pawl_w, p.pawl_h)
    nose = Pos(-0.3, 0, p.pawl_h / 2) * Rot(0, 90, 0) * Cylinder(p.pawl_w / 2, 1.8)
    tab = Pos(p.pawl_len * 0.62, 0, p.pawl_h + p.release_tab_h / 2) * Box(
        p.release_tab_w, p.pawl_w, p.release_tab_h
    )
    spring_pocket = _cyl_x(HARDWARE.m3_clearance_d / 2, 6.0, (p.pawl_len - 3.0, 0, p.pawl_h / 2))
    return (body + nose + tab) - spring_pocket


def _cam_pad(angle_deg: float, rise: float) -> Part:
    """One printable wedge ramp on the fixed face-cam disk."""

    fc = FACE_CAM
    x, y = _polar(fc.cam_track_r, angle_deg)
    # Local X is tangential, local Y is radial. The wedge rises across tangent.
    pad = Wedge(
        fc.cam_pad_tangent,
        fc.cam_pad_radial,
        rise,
        -fc.cam_pad_tangent / 2,
        0.0,
        fc.cam_pad_tangent / 2,
        rise,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    return Pos(x, y, COUPON.base_thickness) * Rot(0, 0, angle_deg + 90.0) * pad


def face_cam_fixed_low() -> Part:
    """Fixed face-cam disk with low axial ramps."""

    return _face_cam_fixed(FACE_CAM.low_rise)


def face_cam_fixed_high() -> Part:
    """Fixed face-cam disk with higher axial ramps."""

    return _face_cam_fixed(FACE_CAM.high_rise)


def _face_cam_fixed(rise: float) -> Part:
    base = _fixed_base(include_stop_posts=False)
    for angle in (0.0, 180.0):
        base += _cam_pad(angle, rise)
    return base


def face_cam_lever() -> Part:
    """Moving lever with two axial follower nubs for the face-cam coupons."""

    t = COUPON.moving_thickness
    part = _lever_blank()
    # Small protruding nubs on the underside ride over the fixed ramps.
    for angle in (0.0, 180.0):
        x, y = _polar(FACE_CAM.cam_track_r, angle)
        part += Pos(x, y, -FACE_CAM.low_rise / 2) * Cylinder(
            FACE_CAM.follower_d / 2, FACE_CAM.low_rise
        )
    part -= _hole_z(HARDWARE.pivot_hole_d, t + 4)
    return part


PARTS: dict[str, Factory] = {
    "pivot_baseline_fixed": pivot_baseline_fixed,
    "pivot_baseline_lever": pivot_baseline_lever,
    "ball_detent_fixed": ball_detent_fixed,
    "ball_detent_lever_soft": ball_detent_lever_soft,
    "ball_detent_lever_firm": ball_detent_lever_firm,
    "locking_pawl_fixed": locking_pawl_fixed,
    "locking_pawl_lever": locking_pawl_lever,
    "locking_pawl_slider": locking_pawl_slider,
    "face_cam_fixed_low": face_cam_fixed_low,
    "face_cam_fixed_high": face_cam_fixed_high,
    "face_cam_lever": face_cam_lever,
}
