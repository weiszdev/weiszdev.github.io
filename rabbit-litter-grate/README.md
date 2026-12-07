# Rabbit litter box grate

![preview](preview.png)

A two-piece hex-grid floor that sits 2.5" (63.5 mm) above the floor of the clear Costco storage bin, so rabbit droppings fall through.

| File | Print | Notes |
|---|---|---|
| `grate_left.stl` | 1× | 186.5 × 234 × 6.35 mm, has the dovetail tabs |
| `grate_right.stl` | 1× | 178.5 × 234 × 6.35 mm, has the dovetail sockets |
| `standoff_x8.stl` | 8× | 71 mm tall. Print it upright, with the chamfered end on the bed |
| `litter_grate.scad` | — | Parametric source for all the parts |

**Dimensions:** The 357 × 234 mm outline with an 18 mm corner radius was measured from a photo, using a 3" Post-it note for scale. Measure your cardboard template, set `L` and `W` in the `.scad` file and re-export.

**Grid:** The hexagon openings are 14 mm from point to point (12.1 mm across the flats). The walls between them are 2.4 mm and there is a 6 mm solid rim. A solid strip about 24 mm wide down the centre holds 5 dovetails.

**Standoffs:** There are 8 in total, 4 under each half, so each half stands on its own. Four go near the corners and four sit beside the seam. Each one sits in the hex cell closest to the point 30 mm in from the wall. The plug on top has a slot that lets it flex. Push it up through a hex hole from underside until the barbs click over the top surface. The 20 mm column carries the load.

**Re-export:**
```
openscad -D 'part="left"'  -o grate_left.stl  litter_grate.scad
openscad -D 'part="right"' -o grate_right.stl litter_grate.scad
openscad -D 'part="leg"'   -o standoff_x8.stl litter_grate.scad
```
