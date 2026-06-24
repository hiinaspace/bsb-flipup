"""Small export and measurement helpers for build123d parts."""

from pathlib import Path

from build123d import Part, export_stl


def bbox_size(part: Part) -> tuple[float, float, float]:
    """Return the part bounding-box extent as ``(x, y, z)``."""

    size = part.bounding_box().size
    return (float(size.X), float(size.Y), float(size.Z))


def export_part(part: Part, path: Path) -> None:
    """Export a build123d part as STL, creating its parent directory."""

    path.parent.mkdir(parents=True, exist_ok=True)
    export_stl(part, str(path))
