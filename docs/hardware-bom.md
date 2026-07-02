# Hardware BOM and Buying Guide

This is the hardware target for the first mechanism coupons. The printed parts
are still experimental, so buy assortments where practical and exact one-offs
only for the esoteric parts.

## Minimum Cart for the Current Coupons

| Item | Suggested buy | Used by | Notes |
| --- | --- | --- | --- |
| M4 socket-head cap screws | M4 x 16, 20, 25 mm assortment | all hinge pivots | A fully threaded screw is fine for coupons. For a final mount, prefer a 4 mm shoulder screw or smooth pin. |
| M4 nuts | regular + nyloc assortment | all hinge pivots | Nyloc helps keep pivot preload from drifting. |
| M4 washers | flat washers, preferably stainless | all hinge pivots, face detent | Use washers between printed moving/fixed faces so PETG is not the thrust bearing. |
| M3 socket-head cap screws | M3 x 8, 10, 12, 16 mm assortment | stop posts, pawl experiments | Useful everywhere in printed-mechanism work. |
| M3 nuts | regular + nyloc assortment | stop posts, general assembly | Also useful if a printed hole strips during experiments. |
| M3 washers | flat washers | stop posts, springs, odd clamping | Small washers prevent screw heads chewing PETG. |
| M3 cup-point set screws | M3 x 6 and 8 mm | ball-detent preload | Screws into the M3 heat-set insert behind the spring. |
| M3 heat-set inserts | short brass inserts, about 4-5 mm long, 4.5-5 mm OD | ball-detent preload | CAD pocket default is 4.6 mm dia x 5.0 mm deep. Tune `Hardware.m3_insert_d` for your insert brand. |
| Steel balls | 4 mm chrome or stainless balls | ball detent | Current CAD assumes 4 mm balls. Buy 20-100; they disappear easily. |
| Compression springs | small spring assortment, OD <= 3.2 mm first | ball detent and pawl | For the current ball tower, target about 3 mm OD and 8-14 mm free length. |
| Wave washer or Belleville washer | M4-compatible small assortment | face-detent coupon | Used to preload the face detent without just cranking pivot friction. |
| Light grease or dry PTFE lube | small tube | all moving tests | PETG/steel contact will feel and wear better with a little lubrication. |

## Nice-to-Have for the Next Iteration

| Item | Why |
| --- | --- |
| M5 hardware assortment | Useful if the M4 pivot feels too small or sloppy after load tests. |
| 4 mm shoulder screws or dowel pins | Better pivot bearing surface than threaded M4 screws. |
| M5/M6 ball-nose spring plungers | Clean off-the-shelf replacement for loose ball + spring + set screw. |
| Thin stainless shim/strip stock | Wear surface for a steel ball riding on printed PETG. |
| Metric tap set: M3, M4, M5 | Useful for chasing printed holes or tapping prototypes directly. |
| Metric drill bits around 2.5-5.0 mm | Lets you tune holes instead of reprinting everything. |

## Where to Buy

For a first home-lab stock, do this:

1. Buy broad M3/M4/M5 screw/nut/washer assortments from Amazon, eBay, AliExpress,
   or a robotics/3D-printer vendor. These are cheap and good enough for printed
   coupons, even if the alloy/plating is not premium.
2. Buy the weird/mechanical-quality parts from McMaster-Carr, Digi-Key, Grainger,
   Misumi, SDP/SI, or a 3D-printer-specific vendor:
   - spring plungers / ball plungers;
   - known-rate compression springs;
   - Belleville or wave washers;
   - steel balls;
   - heat-set inserts if you want consistent dimensions.
3. Use Bolt Depot, BelMetric, Albany County Fasteners, or Micro Fasteners when you
   want specific metric fasteners without paying hardware-store blister-pack
   prices.

McMaster is the fastest way to get exactly the odd thing you need. Their catalog
has metric filtering for spring plungers, ball-nose plungers, compression spring
assortments, disc springs, and bearing balls:

- <https://www.mcmaster.com/products/spring-plungers/>
- <https://www.mcmaster.com/products/compression-springs/>
- <https://www.mcmaster.com/products/bearing-balls/>

Amazon/AliExpress kits are better for building a junk drawer. McMaster/Misumi are
better when a dimension actually matters.

## Practical Defaults

- Standard coarse metric is what you want: M3 x 0.5, M4 x 0.7, M5 x 0.8.
- For socket-head cap screws, driver sizes are normally 2.5 mm for M3, 3 mm for
  M4, and 4 mm for M5.
- Prefer stainless for corrosion resistance and handling, but alloy steel socket
  screws are fine for coupons.
- For PETG, use washers and nyloc nuts rather than relying on torque in plastic.
- Heat-set inserts vary a lot by vendor. Measure OD and length, then change
  `Hardware.m3_insert_d` / `m3_insert_len` before printing the ball-detent fixed
  part if your inserts differ.

## Coupon-Specific Assembly Notes

### Baseline Pivot

- `pivot_baseline_fixed.stl`
- `pivot_baseline_lever.stl`
- M4 x 20 or 25 screw, two M4 washers, M4 nyloc nut.
- Optional M3 screws through the stop posts if you want metal contact faces.

### Ball Detent

- `ball_detent_fixed.stl`
- `ball_detent_lever_soft.stl` or `ball_detent_lever_firm.stl`
- M4 pivot stack as above.
- 4 mm steel ball, small compression spring, M3 heat-set insert, M3 set screw.
- Start with light preload; increase only until the lever indexes repeatably.
- The follower is offset from the lever path, so the down-position lever should
  no longer run through the spring tower.

### Locking Pawl

- `locking_pawl_fixed.stl`
- `locking_pawl_lever.stl`
- `locking_pawl_slider.stl`
- M4 pivot stack as above.
- Small compression spring behind the slider. M3 screws/nuts may be useful as
  improvised spring anchors while the pawl geometry is still changing.
- The fixed guide is an open-top U-channel so it can print flat without a roof
  bridge; drop the slider in from above during assembly.
- The outer end of the U-channel is closed: the spring sits behind the rectangular
  pawl slider and pushes against that printed end wall.

### Face Detent

- `face_cam_fixed_low.stl` or `face_cam_fixed_high.stl`
- `face_cam_lever.stl`
- M4 pivot stack, flat washers, and a wave/Belleville washer.
- The fixed plate has four conical dimples: two for the down position and two for
  the up position. The moving lever has two underside nubs that seat in those
  dimples under axial spring preload.
- Do not overtighten the pivot to fake retention; the goal is dimple/nub preload,
  not plastic-on-plastic friction.
