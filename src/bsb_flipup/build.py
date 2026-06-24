"""Export flip-up mechanism coupon STLs.

Run:

    uv run bsb-flipup
    uv run bsb-flipup --part ball_detent_fixed
"""

from __future__ import annotations

import argparse
from pathlib import Path

from .coupons import PARTS
from .mesh import bbox_size, export_part

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "out"


def build_part(name: str, out_dir: Path = OUT) -> Path:
    """Build and export one named part."""

    part = PARTS[name]()
    path = out_dir / f"{name}.stl"
    export_part(part, path)
    x, y, z = bbox_size(part)
    print(f"{name:24s} -> {path.relative_to(ROOT)} ({x:6.1f} x {y:6.1f} x {z:5.1f} mm)")
    return path


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", choices=sorted(PARTS), help="export only one named part")
    parser.add_argument("--out", type=Path, default=OUT, help="output directory")
    args = parser.parse_args(argv)

    names = [args.part] if args.part else sorted(PARTS)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in names:
        build_part(name, args.out)


if __name__ == "__main__":
    main()
