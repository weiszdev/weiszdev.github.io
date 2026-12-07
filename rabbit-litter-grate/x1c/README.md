# Bambu Lab X1 Carbon plates

Open all three files in Bambu Studio and choose **Bambu Lab X1 Carbon, 0.4 mm nozzle**. Each file is already centred on the 256 × 256 mm bed, oriented for printing with no supports.

| File | Contents | Suggested settings |
|---|---|---|
| `plate1_grate_left.3mf` | Left grate half, top face down | 0.20 mm layers, 4 walls, 5 top/bottom layers, 25 % gyroid infill |
| `plate2_grate_right.3mf` | Right grate half | same as plate 1 |
| `plate3_standoffs_and_pins.3mf` | 8 standoffs + 2 seam pins | 0.20 mm layers, 4 walls, 25 % infill. Set the two pins to 100 % infill (right-click → per-object settings) |

**Filament:** PETG (PETG HF or Basic) on the Textured PEI plate. PETG stands up to urine and cleaning better than PLA, and the snap barbs and pins are less likely to crack.

**Supports:** off. **Brim:** not needed for the halves. Add a 5 mm brim to the standoffs if they wobble, since they're 71 mm tall and only 20 mm wide.

**Test first:** Print one standoff and one pin by themselves to check how they fit in the grate's openings. If the fit is off, change `plug_clear` or `pin_cl` in `litter_grate.scad`.
