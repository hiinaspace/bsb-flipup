"""Central dimensions for the flip-up mechanism coupons.

All dimensions are millimetres or degrees. The first pass is intentionally
bench-coupon sized: large contact features, common hardware, and room for hand
assembly/debugging before any headset-specific geometry is integrated.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Print:
    """Printer and fit assumptions."""

    bed: tuple[float, float] = (220.0, 220.0)
    clearance: float = 0.35
    loose_clearance: float = 0.5
    petg_corner_radius: float = 1.0


@dataclass(frozen=True)
class Hardware:
    """Common metal parts for first coupons."""

    pivot_d: float = 4.0
    pivot_clearance: float = 0.45
    pivot_boss_d: float = 18.0
    m3_clearance_d: float = 3.4
    m3_head_d: float = 6.2
    m3_insert_d: float = 4.6
    m3_insert_len: float = 5.0
    ball_d: float = 4.0
    spring_bore_d: float = 3.4
    ball_bore_clearance: float = 0.45
    washer_od: float = 12.0
    washer_relief_depth: float = 0.7

    @property
    def pivot_hole_d(self) -> float:
        return self.pivot_d + self.pivot_clearance

    @property
    def ball_bore_d(self) -> float:
        return self.ball_d + self.ball_bore_clearance


@dataclass(frozen=True)
class Coupon:
    """Shared coupon layout."""

    base_thickness: float = 4.0
    moving_thickness: float = 5.0
    lever_len: float = 112.0
    lever_width: float = 15.0
    lever_holes: tuple[float, ...] = (50.0, 75.0, 100.0)
    lever_hole_d: float = 4.2
    disk_r: float = 31.0
    detent_r: float = 31.0
    stop_r: float = 45.0
    stop_angle: float = 100.0
    stop_post_d: float = 8.0
    stop_post_h: float = 10.0
    stop_clearance: float = 0.7


@dataclass(frozen=True)
class BallDetent:
    """Radial force-to-overcome ball-detent geometry."""

    follower_angle: float = -60.0
    soft_depth: float = 1.2
    firm_depth: float = 1.8
    pocket_width_d: float = 5.4
    tower_len: float = 18.0
    tower_width: float = 15.0
    ball_mouth_depth: float = 3.2
    spring_bore_extra: float = 2.0


@dataclass(frozen=True)
class Pawl:
    """Sliding pawl and rectangular lock-pocket geometry."""

    follower_angle: float = -60.0
    tower_len: float = 30.0
    tower_width: float = 18.0
    slot_w: float = 8.0
    slot_h: float = 4.2
    slot_clearance: float = 0.35
    spring_wall: float = 3.0
    pocket_depth: float = 3.2
    pocket_width: float = 10.0
    nose_depth: float = 4.5
    pawl_len: float = 18.0
    pawl_w: float = 7.2
    pawl_h: float = 3.6
    release_tab_w: float = 14.0
    release_tab_h: float = 8.0


@dataclass(frozen=True)
class FaceCam:
    """Axial face-detent coupon geometry."""

    cam_r: float = 25.0
    cam_track_r: float = 18.0
    follower_angles: tuple[float, float] = (90.0, 270.0)
    dimple_extra_r: float = 1.2
    low_rise: float = 0.7
    high_rise: float = 1.2
    follower_d: float = 5.0


PRINT = Print()
HARDWARE = Hardware()
COUPON = Coupon()
BALL_DETENT = BallDetent()
PAWL = Pawl()
FACE_CAM = FaceCam()
