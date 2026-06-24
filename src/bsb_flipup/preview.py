"""Render generated coupon STLs to shaded orthographic PNGs.

Run after exporting STLs:

    uv run bsb-flipup
    uv run bsb-flipup-preview
"""

from __future__ import annotations

import argparse
import math
import struct
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import to_rgb  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

from .build import OUT
from .coupons import PARTS

Point3 = tuple[float, float, float]
Triangle = tuple[Point3, Point3, Point3]


@dataclass(frozen=True)
class StlMesh:
    """A lightweight binary-STL mesh for preview rendering."""

    triangles: list[Triangle]
    bounds: tuple[Point3, Point3]


def _cross(a: Point3, b: Point3) -> Point3:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _sub(a: Point3, b: Point3) -> Point3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _unit(v: Point3) -> Point3:
    length = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
    if length <= 0:
        return (0.0, 0.0, 1.0)
    return (v[0] / length, v[1] / length, v[2] / length)


def _read_binary_stl(path: Path) -> StlMesh:
    """Read triangles and bounds from a binary STL."""

    data = path.read_bytes()
    if len(data) < 84:
        raise ValueError(f"{path} is too small to be a binary STL")
    tri_count = int.from_bytes(data[80:84], "little")
    expected = 84 + tri_count * 50
    if len(data) < expected:
        raise ValueError(f"{path} is not a complete binary STL")

    triangles: list[Triangle] = []
    min_x = min_y = min_z = float("inf")
    max_x = max_y = max_z = float("-inf")

    for i in range(tri_count):
        off = 84 + i * 50 + 12
        vals = struct.unpack_from("<9f", data, off)
        tri: Triangle = (
            (vals[0], vals[1], vals[2]),
            (vals[3], vals[4], vals[5]),
            (vals[6], vals[7], vals[8]),
        )
        triangles.append(tri)
        for x, y, z in tri:
            min_x = min(min_x, x)
            max_x = max(max_x, x)
            min_y = min(min_y, y)
            max_y = max(max_y, y)
            min_z = min(min_z, z)
            max_z = max(max_z, z)

    return StlMesh(triangles, ((min_x, min_y, min_z), (max_x, max_y, max_z)))


def _stl_vertices(path: Path) -> tuple[list[float], list[float]]:
    """Read XY vertices from a binary STL; used by tests."""

    mesh = _read_binary_stl(path)
    xs: list[float] = []
    ys: list[float] = []
    for tri in mesh.triangles:
        for x, y, _ in tri:
            xs.append(x)
            ys.append(y)
    return xs, ys


def _triangle_colors(mesh: StlMesh, base_color: str) -> list[tuple[float, float, float, float]]:
    """Simple normal-based shading so flat parts read as solids."""

    base = to_rgb(base_color)
    light = _unit((0.25, -0.45, 0.86))
    colors: list[tuple[float, float, float, float]] = []
    for tri in mesh.triangles:
        normal = _unit(_cross(_sub(tri[1], tri[0]), _sub(tri[2], tri[0])))
        brightness = 0.45 + 0.55 * max(
            0.0, normal[0] * light[0] + normal[1] * light[1] + normal[2] * light[2]
        )
        colors.append((base[0] * brightness, base[1] * brightness, base[2] * brightness, 1.0))
    return colors


def _set_equal_limits(ax, bounds: tuple[Point3, Point3]) -> None:
    lo, hi = bounds
    spans = (hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])
    max_span = max(spans) or 1.0
    margin = max_span * 0.08
    centers = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2)
    half = max_span / 2 + margin
    ax.set_xlim(centers[0] - half, centers[0] + half)
    ax.set_ylim(centers[1] - half, centers[1] + half)
    ax.set_zlim(centers[2] - half, centers[2] + half)
    ax.set_box_aspect((1, 1, 1))


def _draw_mesh(
    ax,
    mesh: StlMesh,
    *,
    title: str,
    view: tuple[float, float],
    color: str = "#1f77b4",
) -> None:
    poly = Poly3DCollection(
        mesh.triangles,
        facecolors=_triangle_colors(mesh, color),
        edgecolors=(0.08, 0.12, 0.16, 0.11),
        linewidths=0.04,
    )
    ax.add_collection3d(poly)
    _set_equal_limits(ax, mesh.bounds)
    ax.view_init(elev=view[0], azim=view[1])
    ax.set_proj_type("ortho")
    ax.set_title(title, fontsize=8, pad=0)
    ax.set_axis_off()


def _known_stl_paths(stl_dir: Path) -> list[Path]:
    paths = [stl_dir / f"{name}.stl" for name in sorted(PARTS)]
    missing = [path.name for path in paths if not path.exists()]
    if missing:
        raise FileNotFoundError(f"missing STLs in {stl_dir}: {', '.join(missing)}")
    return paths


def render_iso_preview(stl_dir: Path = OUT, output: Path | None = None) -> Path:
    """Render all known coupon STLs to a shaded isometric grid."""

    paths = _known_stl_paths(stl_dir)
    meshes = [(path, _read_binary_stl(path)) for path in paths]
    out = output or (stl_dir / "coupon_preview.png")
    cols = 4
    rows = (len(meshes) + cols - 1) // cols
    fig = plt.figure(figsize=(4.0 * cols, 3.5 * rows))

    for i, (path, mesh) in enumerate(meshes, start=1):
        ax = fig.add_subplot(rows, cols, i, projection="3d")
        _draw_mesh(ax, mesh, title=path.stem, view=(28, -52))

    fig.savefig(out, dpi=170, bbox_inches="tight")
    plt.close(fig)
    print(f"preview -> {out}")
    return out


def render_ortho_preview(stl_dir: Path = OUT, output: Path | None = None) -> Path:
    """Render top/front/right orthographic views for every known STL."""

    paths = _known_stl_paths(stl_dir)
    meshes = [(path, _read_binary_stl(path)) for path in paths]
    out = output or (stl_dir / "coupon_orthos.png")
    views = [("top", (90, -90)), ("front", (0, -90)), ("right", (0, 0))]
    fig = plt.figure(figsize=(10.5, 2.35 * len(meshes)))

    for row, (path, mesh) in enumerate(meshes):
        for col, (label, view) in enumerate(views):
            ax = fig.add_subplot(
                len(meshes), len(views), row * len(views) + col + 1, projection="3d"
            )
            title = f"{path.stem} - {label}" if col == 0 else label
            _draw_mesh(ax, mesh, title=title, view=view)

    fig.savefig(out, dpi=145, bbox_inches="tight")
    plt.close(fig)
    print(f"orthos -> {out}")
    return out


def render_preview(stl_dir: Path = OUT, output: Path | None = None) -> tuple[Path, Path]:
    """Render the default preview image pair."""

    iso_out = output or (stl_dir / "coupon_preview.png")
    ortho_out = iso_out.with_name("coupon_orthos.png")
    return render_iso_preview(stl_dir, iso_out), render_ortho_preview(stl_dir, ortho_out)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--stl-dir", type=Path, default=OUT, help="directory containing exported STLs"
    )
    parser.add_argument("--out", type=Path, help="isometric preview PNG path")
    parser.add_argument(
        "--only",
        choices=["iso", "orthos", "all"],
        default="all",
        help="which preview image(s) to render",
    )
    args = parser.parse_args(argv)

    if args.only == "iso":
        render_iso_preview(args.stl_dir, args.out)
    elif args.only == "orthos":
        render_ortho_preview(args.stl_dir, args.out)
    else:
        render_preview(args.stl_dir, args.out)


if __name__ == "__main__":
    main()
