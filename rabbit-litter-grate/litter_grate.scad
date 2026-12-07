// Rabbit litter box grate -- two-half hex grid with snap-in standoffs
// Sized for the clear Costco storage bin; outline measured from photo
// (Post-it = 76.2 mm reference). MEASURE YOUR CARDBOARD and adjust L / W.
//
// Render one part at a time:
//   openscad -D 'part="left"'  -o grate_left.stl  litter_grate.scad
//   openscad -D 'part="right"' -o grate_right.stl litter_grate.scad
//   openscad -D 'part="leg"'   -o standoff.stl    litter_grate.scad
//   part="preview" shows the assembled box insert.

part = "preview";        // left | right | leg | preview

/* ---------- outline (from cardboard template) ---------- */
L        = 357;          // long dimension, mm  (split across this)
W        = 234;          // short dimension, mm
corner_r = 18;           // corner radius of the template

/* ---------- grid ---------- */
T        = 6.35;         // plate thickness (1/4")
hex_vv   = 14;           // hole size, vertex-to-vertex (largest opening)
wall     = 2.4;          // web between holes (6 x 0.4 mm lines)
rim      = 6;            // solid border around the outside
seam_w   = 20;           // solid strip down the middle that holds the joint

/* ---------- dovetail joint ---------- */
dt_count = 5;            // number of dovetails along the seam
dt_root  = 9;            // width at the seam line
dt_head  = 15;           // width at the tip
dt_depth = 8;            // how far tabs reach into the other half (< seam_w/2)
dt_clear = 0.15;         // per-side clearance (tune for your printer)

/* ---------- standoffs ---------- */
leg_h     = 63.5;        // container floor -> underside of grate (2.5")
leg_inset = 30;          // from outer edge (wall) to leg centre target
seam_legs = true;        // extra pair of legs beside the seam on each half
leg_d     = 20;          // column diameter (shoulder that carries the grate)
tip_chamf = 3;           // 45-deg chamfer where the leg lands on the bin floor
plug_clear= 0.2;         // radial clearance of plug in hex hole
slot_w    = 3;           // slot that lets the snap prongs flex
slot_deep = 10;          // slot continues this far down into the column
barb      = 0.8;         // barb overhang that clicks over the top surface
barb_h    = 1.6;         // barb ramp height above the grate

$fn = 48;

/* ---------- derived lattice (flat-top hexes, vertices on +/-X) ---------- */
R    = hex_vv/2;                 // hole circumradius
F    = hex_vv*cos(30);           // hole flat-to-flat
P    = F + wall;                 // centre spacing across flats (Y)
DX   = P*sqrt(3)/2;              // column spacing (X)
function cy(i, j) = j*P + ((abs(i)%2==1) ? P/2 : 0);
function lattice_ok(x, y) =
    abs(x) + R <= L/2 - rim && abs(y) + F/2 <= W/2 - rim &&
    abs(x) - R >= seam_w/2 &&
    // keep clear of rounded corners
    norm([max(0, abs(x) - (L/2 - corner_r)), max(0, abs(y) - (W/2 - corner_r))])
        + R <= corner_r - rim;

NI = ceil(L/2/DX) + 1;  NJ = ceil(W/2/P) + 1;
holes = [ for (i=[-NI:NI]) for (j=[-NJ:NJ])
            let(x=(i+0.5)*DX, y=cy(i,j)) if (lattice_ok(x,y)) [x,y] ];

// leg = hole centre nearest to the requested inset point
function nearest(t) = let(d=[for (h=holes) norm(h-t)], m=min(d))
                      [for (k=[0:len(holes)-1]) if (d[k]==m) holes[k]][0];
leg_targets = concat(
    [for (sx=[-1,1]) for (sy=[-1,1]) [sx*(L/2-leg_inset), sy*(W/2-leg_inset)]],
    seam_legs ? [for (sx=[-1,1]) for (sy=[-1,1])
                   [sx*(seam_w/2 + R + wall), sy*(W/2-leg_inset)]] : []);
legs = [for (t=leg_targets) nearest(t)];
echo(str("holes: ", len(holes), "   leg cells: ", legs));

/* ---------- 2D geometry ---------- */
module hex2d(r) circle(r=r, $fn=6);          // vertices on +/-X
module outline2d()
    offset(r=corner_r) square([L-2*corner_r, W-2*corner_r], center=true);
module plate2d()
    difference() { outline2d(); for (h=holes) translate(h) hex2d(R); }

dt_pitch = (W - 2*rim - 2*corner_r) / dt_count;
module tabs2d(grow=0)
    for (k=[0:dt_count-1])
        translate([0, -W/2 + rim + corner_r + dt_pitch*(k+0.5)])
            offset(delta=grow)
                polygon([[-1, -dt_root/2], [dt_depth, -dt_head/2],
                         [dt_depth, dt_head/2], [-1, dt_root/2]]);

module left2d()
    intersection() {
        plate2d();
        union() { translate([-L, -W]) square([L, 2*W]); tabs2d(); }
    }
module right2d()
    difference() {
        intersection() { plate2d(); translate([0, -W]) square([L, 2*W]); }
        tabs2d(dt_clear);
    }

/* ---------- standoff ---------- */
module leg() {
    rp = R - plug_clear;
    difference() {
        union() {
            // plain column, chamfered at the bottom so it lands on the bin
            cylinder(d1=leg_d - 2*tip_chamf, d2=leg_d, h=tip_chamf);
            translate([0,0,tip_chamf]) cylinder(d=leg_d, h=leg_h - tip_chamf);
            // plug that fills the hex hole
            translate([0,0,leg_h]) cylinder(r=rp, h=T, $fn=6);
            // barbs on the two flexing (+/-X) prongs
            translate([0,0,leg_h+T]) intersection() {
                hull() {
                    cylinder(r=rp + barb, h=0.4, $fn=6);
                    translate([0,0,barb_h-0.01]) cylinder(r=rp-0.6, h=0.01, $fn=6);
                }
                difference() { cube([4*R, 4*R, 10], center=true);
                               cube([R, 4*R, 20], center=true); }
            }
        }
        // flex slot (cut along Y, so prongs move in X)
        translate([0,0,leg_h - slot_deep + (T+barb_h+slot_deep+1)/2])
            cube([slot_w, 4*R, T + barb_h + slot_deep + 1], center=true);
        // round the slot bottom to resist cracking
        translate([0,0,leg_h - slot_deep]) rotate([90,0,0])
            cylinder(d=slot_w, h=4*R, center=true);
    }
}

/* ---------- output ---------- */
if (part == "left")  linear_extrude(T) left2d();
if (part == "right") linear_extrude(T) right2d();
if (part == "leg")   leg();
if (part == "preview") {
    translate([0,0,leg_h]) {
        color("SandyBrown")  linear_extrude(T) left2d();
        color("Peru") translate([0.5,0,0]) linear_extrude(T) right2d();
    }
    for (p=legs) translate([p[0],p[1],0]) color("SlateGray") leg();
}
