# Rabbit litter box grate

![preview](preview.png)

A two-piece hex-grid floor that sits 2.5" (63.5 mm) above the floor of the clear Costco storage bin, so rabbit droppings fall through.

| File | Print | Notes |
|---|---|---|
| `grate_left.stl` | 1× | 184.5 × 234 × 6.35 mm, has the flap with hooks. It is exported **upside down** (top face on the bed) so it prints without supports |
| `grate_right.stl` | 1× | 184.3 × 234 × 6.35 mm, has the ledge with pockets. Print it right side up |
| `standoff_x8.stl` | 8× | 71 mm tall. Print it upright, with the chamfered end on the bed |
| `seam_pin_x2.stl` | 2× | Quarter-turn fastener, one at each end of the seam. Print it tab-down, with no supports |
| `litter_grate.scad` | — | Parametric source for all the parts |

**Dimensions:** The 357 × 234 mm outline with an 18 mm corner radius was measured from a photo, using a 3" Post-it note for scale. Measure your cardboard template, set `L` and `W` in the `.scad` file and re-export.

**Grid:** The hexagon openings are 14 mm from point to point (12.1 mm across the flats). The walls between them are 2.4 mm and there is a 6 mm solid rim. A solid strip down the centre holds the seam joint.

**Chamfers:** All top and bottom edges have a 1 mm chamfer: the outer rim and every hex opening. Two places are left square: the seam lock edges, and the 8 openings the standoffs snap into, so the barbs have a square edge to catch.

**Finger notches:** Each half has a 24 mm notch in one outer corner. The points where it meets the edge are rounded to 3 mm and chamfered, both on the same long side. Hook a finger in to lift the grate out, or to tilt the left half up and unhook it.

**Seam joint (tilt and fold):** The left half has a 12 mm flap on top with 6 hooks underneath. The right half has a matching ledge with 6 pockets. To assemble, tilt the left half up about 45°, drop its hooks into the pockets, and fold it down flat. The hook faces are arcs centred on the top seam edge. Flat, the halves can't pull apart, push together or slide along the seam. They come apart only by tilting the left half back up.

**Seam fasteners:** After folding the halves together, drop a pin into the slot at each end of the seam. Its tab goes through the flap and the ledge, and the head sits flush. Turn it 90° with a coin. The tab then locks under the right half's ledge, so the left half can't lift off. Turn the pins back to take the grate apart for cleaning.

![joint](joint_section.png)

**Standoffs:** There are 8 in total, 4 under each half, so each half stands on its own. Four go near the corners and four sit beside the seam. Each one sits in the hex cell closest to the point 30 mm in from the wall. The plug on top has a slot that lets it flex. Push it up through a hex hole from underside until the barbs click over the top surface. The 20 mm column carries the load.

**Re-export:**
```
openscad -D 'part="left"'  -o grate_left.stl  litter_grate.scad
openscad -D 'part="right"' -o grate_right.stl litter_grate.scad
openscad -D 'part="leg"'   -o standoff_x8.stl litter_grate.scad
```
