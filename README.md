# BSB Flip-Up

Parametric CAD experiments for a mostly 3D-printed flip-up halo mount for the
Bigscreen Beyond 2 VR headset.

This repo is intentionally starting with bench-test coupons, not a full headset
mount. The goal of the first pass is to compare retention mechanisms around the
same load-bearing pivot:

- a ball/spring/set-screw force-to-overcome detent;
- a spring-loaded locking pawl with explicit release;
- an axial face-detent washer-style hinge.

The local `reference/*.stl` files are geometry references from an existing fixed
halo mount. They are not regenerated here.

## Quick Start

```sh
uv sync
uv run bsb-flipup
uv run bsb-flipup-preview
uv run pytest
uv run ruff format --check
uv run ruff check
uv run ty check
```

Generated STLs go in `out/`. The preview command renders shaded orthographic
checks from those STLs:

- `out/coupon_preview.png`: isometric overview of every exported part.
- `out/coupon_orthos.png`: top/front/right views of every exported part.
- `out/coupon_assemblies.png`: mechanism assemblies with hardware ghosts.

Export one part:

```sh
uv run bsb-flipup --part ball_detent_fixed
```

For interactive inspection, start the OCP browser viewer and push a scene:

```sh
uv sync --extra view
uv run --extra view python -m ocp_vscode
uv run --extra view bsb-flipup-scene       # all coupon assemblies
uv run --extra view bsb-flipup-scene ball  # also: ball_down, ball_up, pawl_down, pawl_up
```

Hardware and buying guidance lives in [`docs/hardware-bom.md`](docs/hardware-bom.md).

## Hardware Defaults

- M4 pivot screw or shoulder bolt, washers, and nut.
- 4 mm steel ball for the ball-detent coupon.
- M3 set screw, small compression spring, and optional heat-set insert for preload.
- Wave washer or Belleville washer for the face-detent coupon.
- PETG for first prints.

The pivot carries structural load. Printed hard stops define the down/up travel.
The detent or pawl only provides retention and feel.

## First Physical Test

Use the lever holes at 50, 75, and 100 mm from the pivot to measure hold/release
torque. A simple table is enough:

| coupon | lever hole | mass | holds? | release feel | cycles | wear notes |
| --- | ---: | ---: | --- | --- | ---: | --- |
| ball detent soft | 100 mm | | | | | |
| ball detent firm | 100 mm | | | | | |
| locking pawl | 100 mm | | | | | |
| face detent low | 100 mm | | | | | |

Useful pass criteria for the first print:

- the hinge moves freely without relying on pivot friction;
- down and up positions have positive retention;
- hard stops carry end-travel loads;
- release is hand-operable;
- no obvious pocket deformation after 50 cycles.
