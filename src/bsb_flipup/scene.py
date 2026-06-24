"""Live OCP viewer scenes for the flip-up mechanism coupons."""

from __future__ import annotations

import argparse
import importlib
import sys
from collections.abc import Callable

from build123d import Cylinder, Part, Pos, Rot

from .coupons import (
    ball_detent_fixed,
    ball_detent_lever_firm,
    face_cam_fixed_high,
    face_cam_lever,
    locking_pawl_fixed,
    locking_pawl_lever,
    locking_pawl_slider,
    pivot_baseline_fixed,
    pivot_baseline_lever,
)
from .params import COUPON, HARDWARE

ShowPart = tuple[str, Part, str, float]
SceneFactory = Callable[[], list[ShowPart]]


def _assembled_lever(part: Part, angle: float = 0.0) -> Part:
    """Place a moving lever in the assembly plane above the fixed base."""

    return Pos(0, 0, COUPON.base_thickness) * Rot(0, 0, angle) * part


def _pivot_pin(height: float = 14.0) -> Part:
    """Simple hardware ghost for visual scale."""

    return Pos(0, 0, height / 2 - 1.0) * Cylinder(HARDWARE.pivot_d / 2, height)


def _row(parts: list[ShowPart], offset_y: float, label: str) -> list[ShowPart]:
    shifted: list[ShowPart] = []
    for name, part, color, alpha in parts:
        shifted.append((f"{label}_{name}", Pos(0, offset_y, 0) * part, color, alpha))
    return shifted


def _assembly(
    fixed: Part,
    lever: Part,
    *,
    label: str,
    angle: float = 0.0,
    include_slider: bool = False,
) -> list[ShowPart]:
    parts: list[ShowPart] = [
        ("fixed", fixed, "#1f77b4", 0.55),
        ("lever", _assembled_lever(lever, angle), "#ff7f0e", 0.55),
        ("pivot", _pivot_pin(), "#777777", 0.9),
    ]
    if include_slider:
        parts.append(
            (
                "slider",
                Pos(COUPON.disk_r + 3.5, 0, COUPON.base_thickness + 0.7) * locking_pawl_slider(),
                "#2ca02c",
                0.8,
            )
        )
    return [(f"{label}_{name}", part, color, alpha) for name, part, color, alpha in parts]


def baseline_scene() -> list[ShowPart]:
    return _assembly(pivot_baseline_fixed(), pivot_baseline_lever(), label="baseline")


def ball_scene() -> list[ShowPart]:
    down = _assembly(ball_detent_fixed(), ball_detent_lever_firm(), label="ball_down")
    up = _assembly(
        ball_detent_fixed(),
        ball_detent_lever_firm(),
        label="ball_up",
        angle=COUPON.stop_angle,
    )
    return _row(down, 0.0, "down") + _row(up, 105.0, "up")


def pawl_scene() -> list[ShowPart]:
    down = _assembly(
        locking_pawl_fixed(),
        locking_pawl_lever(),
        label="pawl_down",
        include_slider=True,
    )
    up = _assembly(
        locking_pawl_fixed(),
        locking_pawl_lever(),
        label="pawl_up",
        angle=COUPON.stop_angle,
        include_slider=True,
    )
    return _row(down, 0.0, "down") + _row(up, 105.0, "up")


def face_scene() -> list[ShowPart]:
    return _assembly(face_cam_fixed_high(), face_cam_lever(), label="face_cam")


def all_scene() -> list[ShowPart]:
    scenes = [
        _row(baseline_scene(), 0.0, "baseline"),
        _row(ball_scene(), 120.0, "ball"),
        _row(pawl_scene(), 360.0, "pawl"),
        _row(face_scene(), 600.0, "face"),
    ]
    return [item for scene in scenes for item in scene]


SCENES: dict[str, SceneFactory] = {
    "all": all_scene,
    "baseline": baseline_scene,
    "ball": ball_scene,
    "pawl": pawl_scene,
    "face": face_scene,
}


def show_scene(which: str = "all") -> None:
    """Push a named scene to ocp_vscode."""

    try:
        show = importlib.import_module("ocp_vscode").show
    except ImportError:
        sys.exit("ocp_vscode not installed - run: uv sync --extra view")

    parts = SCENES[which]()
    try:
        show(
            *(part for _, part, _, _ in parts),
            names=[name for name, _, _, _ in parts],
            colors=[color for _, _, color, _ in parts],
            alphas=[alpha for _, _, _, alpha in parts],
        )
    except Exception as exc:
        sys.exit(
            f"Could not reach the OCP viewer ({exc}).\n"
            "Start it first: uv run --extra view python -m ocp_vscode"
        )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", nargs="?", choices=sorted(SCENES), default="all")
    args = parser.parse_args(argv)
    show_scene(args.scene)


if __name__ == "__main__":
    main()
