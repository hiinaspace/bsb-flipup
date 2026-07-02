"""Geometry sanity checks for the first mechanism coupons."""

from bsb_flipup.coupons import PARTS
from bsb_flipup.mesh import bbox_size
from bsb_flipup.params import BALL_DETENT, COUPON, FACE_CAM, HARDWARE, PAWL, PRINT
from bsb_flipup.preview import _stl_vertices


def _fits_bed(part) -> bool:
    x, y, _ = bbox_size(part)
    bx, by = PRINT.bed
    return x <= bx and y <= by


def test_all_parts_are_valid_and_fit_bed():
    for name, factory in PARTS.items():
        part = factory()
        assert part.is_valid, name
        assert len(part.solids()) == 1, name
        assert _fits_bed(part), name


def test_common_hardware_clearances_are_sane():
    assert HARDWARE.pivot_hole_d > HARDWARE.pivot_d
    assert HARDWARE.ball_bore_d > HARDWARE.ball_d
    assert HARDWARE.spring_bore_d < HARDWARE.ball_bore_d
    assert HARDWARE.m3_clearance_d < HARDWARE.ball_bore_d


def test_coupon_has_measurable_lever_arm():
    assert COUPON.lever_holes == (50.0, 75.0, 100.0)
    assert max(COUPON.lever_holes) < COUPON.lever_len
    assert COUPON.stop_angle >= 90.0


def test_detent_variants_have_distinct_pocket_depths():
    assert 0.5 <= BALL_DETENT.soft_depth < BALL_DETENT.firm_depth <= HARDWARE.ball_d / 2
    assert abs(BALL_DETENT.follower_angle) > 30.0
    assert abs(BALL_DETENT.follower_angle - COUPON.stop_angle) > 30.0
    soft = PARTS["ball_detent_lever_soft"]()
    firm = PARTS["ball_detent_lever_firm"]()
    assert firm.volume < soft.volume


def test_pawl_is_a_positive_lock_not_a_tiny_tooth():
    assert abs(PAWL.follower_angle) > 30.0
    assert PAWL.follower_angle == BALL_DETENT.follower_angle
    assert PAWL.pocket_depth >= 3.0
    assert PAWL.pocket_width >= HARDWARE.ball_d * 2
    assert PAWL.pawl_w + PAWL.slot_clearance < PAWL.slot_w


def test_face_cam_rise_is_small_relative_to_diameter():
    assert 25.0 <= FACE_CAM.cam_r <= 40.0
    assert 0.5 <= FACE_CAM.low_rise < FACE_CAM.high_rise <= 1.5
    assert len(FACE_CAM.follower_angles) == 2
    low = PARTS["face_cam_fixed_low"]()
    high = PARTS["face_cam_fixed_high"]()
    assert high.volume < low.volume


def test_fixed_and_moving_parts_do_not_start_intersecting():
    from build123d import Pos, Rot

    pairs = [
        ("baseline", PARTS["pivot_baseline_fixed"](), PARTS["pivot_baseline_lever"]()),
        ("ball", PARTS["ball_detent_fixed"](), PARTS["ball_detent_lever_firm"]()),
        ("pawl", PARTS["locking_pawl_fixed"](), PARTS["locking_pawl_lever"]()),
        ("face_high", PARTS["face_cam_fixed_high"](), PARTS["face_cam_lever"]()),
        ("face_low", PARTS["face_cam_fixed_low"](), PARTS["face_cam_lever"]()),
    ]
    for name, fixed, lever in pairs:
        for angle in (0.0, COUPON.stop_angle):
            moved = Pos(0, 0, COUPON.base_thickness) * Rot(0, 0, angle) * lever
            overlap = fixed & moved
            assert overlap is None or overlap.volume < 0.01, (name, angle, overlap.volume)


def test_binary_stl_preview_reader(tmp_path):
    from bsb_flipup.mesh import export_part

    path = tmp_path / "lever.stl"
    export_part(PARTS["pivot_baseline_lever"](), path)
    xs, ys = _stl_vertices(path)
    assert len(xs) == len(ys)
    assert max(xs) - min(xs) > COUPON.lever_len
    assert max(ys) - min(ys) > COUPON.disk_r
