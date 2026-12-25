# Lazy susan for the Bambu Lab H2C (right nozzle), 264.6 mm

A flat, snap-fit lazy susan sized to 264.6 mm so it prints inside the right-nozzle area of a Bambu Lab H2C.

![Parts overview, assembled view and exploded assembly](renders/lazy_susan_264mm_overview.png)

## Renders

Assembled radial cross-section, with snap hub, snap socket and roller pocket details:

![264.6 mm lazy susan cross-section](renders/lazy_susan_264mm_cross_section.png)

| Center snap hub detail | Roller pocket cross-section |
|---|---|
| ![Center snap hub detail](renders/crop_hub.png) | ![Roller pocket cross-section](renders/crop_pocket.png) |

Fit-test coupons printed while tuning the snap fit and the cage pockets:

| v1 coupons | v2 socket and cage arc | v3 cage arc |
|---|---|---|
| ![v1 fit-test coupons](fit-tests/v1/fit_test_preview.png) | ![v2 coupon check](fit-tests/v2/coupon_check.png) | ![v3 cage arc](fit-tests/v3/cage_test_v3_preview.png) |

## Parts

The STL meshes are not stored in this repository.

| Part | Size |
|---|---|
| Bottom plate with center snap hub | 232 mm diameter |
| Flat top plate with snap socket (print show-face down) | 264.6 mm diameter |
| Bearing cage with 36 captured roller pockets | 217 mm diameter |
| Tapered rollers | 36 + 2 spares |

The top plate snap socket got a v2 revision with a 45 degree ramp, and the cage pockets went through v2 and v3 revisions; v3 is the final captured-pocket design.

## CAD scripts (`cad/`)

- `design265.py`: parametric design that builds the 264.6 mm bottom plate, top plate and first cage. It ends before exporting, so treat it as the design definition.
- `socket_v2.py`: adds the 45 degree ramp to the top-plate snap socket.
- `cage_v2.py`: second cage pocket revision (superseded by v3).
- `cage_v3.py`: final captured-pocket profile, first built as 3-pocket test arcs.
- `build_cage_final.py`: builds the final 36-pocket cage from `cage_v3.py`.
- `measure_final.py`, `measure_v3.py`: pocket width measurements. `fit-tests/v3/measure_v3.txt` holds the v3 measurements.
- `check_assembly.py`: assembly interference check.
- `verify_slices.py`: checks sliced files for right-nozzle filament mapping and the stock startup (AMS load, nozzle temperature).
- `render_cross_section.py`: cross-section render.
- `render_overview.py`: parts overview, assembled and exploded render shown at the top of this README.
- `stl_verification.json`: watertight, body and extent checks recorded for the final STLs.

Paths are relative to the repository: scripts read and write `stl/`, `renders/` and `sliced/` next to `cad/`. `check_assembly.py`, `render_cross_section.py` and `render_overview.py` also load the roller mesh `stl/tapered_roller_print_large-end-down.stl`.

## Slicing (Bambu Studio CLI, H2C 0.4 mm nozzle, right nozzle)

Profiles in `profiles/`:

- `machine_H2C_0.4_stock_gcode.json`: H2C machine profile with the stock start G-code, which loads filament from the AMS (M620) and heats the nozzle to the filament temperature.
- `filament_PETG_Matte_black_H2C.json`: Bambu PETG Matte, black.
- `process_lazy_susan_plates_H2C_right_manual.json`: 0.20 mm layers, 5 walls, 20% gyroid infill, supports off, 6 mm outer brim, filament mapped manually to the right nozzle (`filament_map` 2).

Example command (adjust the Bambu Studio binary path):

```bash
bambu-studio --slice 0 \
  --load-settings "profiles/machine_H2C_0.4_stock_gcode.json;profiles/process_lazy_susan_plates_H2C_right_manual.json" \
  --load-filaments "profiles/filament_PETG_Matte_black_H2C.json" \
  --export-3mf lazy_susan_265_top_plate.gcode.3mf \
  stl/top_plate_264.6mm_flat_snap_socket_print_show-face-down.stl
```

Place each part inside the right-nozzle area of the bed (x 25 to 330 mm) before slicing. Before printing, check that the startup G-code loads AMS filament and heats the nozzle to the PETG temperature.

Sliced results from the final run (0.20 mm, PETG Matte black, right nozzle). Sliced `.gcode.3mf` files are not stored in git.

| Part | Print time | Filament |
|---|---|---|
| Top plate | 7h 55m 51s | 286.96 g |
| Bottom plate | 4h 45m 42s | 189.67 g |
| Bearing cage | 2h 9m 50s | 69.26 g |
| Rollers (38) | 1h 49m 37s | 34.84 g |

## Assembly

Bottom plate down, bearing cage around the hub, one roller lying radially in each of the 36 pockets (large end outward), then the top plate snapped onto the hub.
