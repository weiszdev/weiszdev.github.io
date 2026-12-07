// Rabbit litter box grate -- two-half hex grid with snap-in standoffs
// Sized for the clear Costco storage bin; outline measured from photo
// (Post-it = 76.2 mm reference). MEASURE YOUR CARDBOARD and adjust L / W.
//
// Render one part at a time:
//   openscad -D 'part="left"'  -o grate_left.stl  litter_grate.scad
//   openscad -D 'part="right"' -o grate_right.stl litter_grate.scad
//   openscad -D 'part="leg"'   -o standoff.stl    litter_grate.scad
//   openscad -D 'part="pin"'   -o seam_pin_x2.stl litter_grate.scad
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
chamfer  = 1;            // top & bottom edge chamfer (rim + hex openings)
notch_d  = 24;           // finger notch: diameter of the bite out of the corner
notch_corners = [[-1,1], [1,1]];  // one outer corner per half (same long side)
seam_w   = 23;           // solid strip down the middle (must exceed jw + ~10)

/* ---------- tilt-and-fold hook joint ----------
   The left half has a flap on top with hooks underneath. The right half has a
   matching ledge with pockets. To assemble, tilt the left half about 45 deg
   (outer end up), drop the hooks into the pockets, and fold it down flat.
   The hook faces are arcs about the top seam edge, so they only come out by
   tilting back the same way. They can't slide apart in X or Y.          */
jw       = 12;           // joint width (overlap of flap over ledge)
ja       = 3.6;          // ledge thickness under the flap (flap = T - ja)
jk       = 1.8;          // hook depth below the flap
jc       = 4;            // hook width at its tip
hook_n   = 6;            // number of hooks along the seam
hook_len = 16;           // length of each hook along the seam
j_cl     = 0.2;          // horizontal / radial clearance
j_cv     = 0.15;         // vertical clearance

/* ---------- quarter-turn fasteners at both ends of the seam ----------
   A pin drops through the left flap and the right ledge. Turn it 90 deg and
   its bottom tab locks under the ledge, so the left half can't lift off.  */
pin_y    = 104;          // distance from centre to each pin, along the seam
pin_d    = 6;            // shaft diameter
pin_cl   = 0.2;          // radial clearance in the hole
head_d   = 9;            // countersunk head diameter (flush with the top)
key_len  = 10.6;         // bottom tab length (rotates under the ledge)
key_w    = 2.8;          // bottom tab width
key_t    = 1.6;          // bottom tab thickness (hangs below the grate)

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

// finger notch centres sit on the middle of each rounded corner
function notch_c(c) = [c[0]*(L/2 - corner_r + corner_r*cos(45)),
                       c[1]*(W/2 - corner_r + corner_r*sin(45))];

/* ---------- derived lattice (flat-top hexes, vertices on +/-X) ---------- */
R    = hex_vv/2;                 // hole circumradius
F    = hex_vv*cos(30);           // hole flat-to-flat
P    = F + wall;                 // centre spacing across flats (Y)
DX   = P*sqrt(3)/2;              // column spacing (X)
function cy(i, j) = j*P + ((abs(i)%2==1) ? P/2 : 0);
function lattice_ok(x, y) =
    abs(x) + R <= L/2 - rim && abs(y) + F/2 <= W/2 - rim &&
    abs(x) - R >= seam_w/2 &&
    // keep solid material around the finger notches
    min([for (c=notch_corners) norm([x,y] - notch_c(c))]) >= notch_d/2 + rim + R &&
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

js  = jw/2;                       // x of the top seam edge (fold pivot)
jH  = T - ja + jk;                // pivot -> hook bottom
jr  = sqrt(jc*jc + jH*jH);        // hook arc radius about pivot
hook_y = [for (k=[0:hook_n-1])
          -W/2 + rim + 18 + hook_len/2 + k*(W - 2*rim - 36 - hook_len)/(hook_n-1)];

// cross-sections live in the X-Z plane; ext() extrudes them along Y
module ext(len, y0=0) translate([0, y0, 0]) rotate([90,0,0])
    linear_extrude(height=len, center=true) children();
module hook2d(r, cl=0)
    intersection() {
        translate([js, T]) circle(r=r, $fn=180);
        translate([js - r - 1, ja - jk - cl]) square([r + 1 + cl, jk + cl + 0.01]);
    }
module outline3d() linear_extrude(T) outline2d();

module left_raw() {
    linear_extrude(T) intersection() {
        plate2d(); translate([-L, -W]) square([L + js - jw, 2*W]); }
    intersection() {
        outline3d();
        union() {
            ext(2*W) translate([js - jw - 0.01, ja]) square([jw + 0.01, T - ja]);
            for (y=hook_y) ext(hook_len, y) hook2d(jr);
        }
    }
}
module right_raw() {
    linear_extrude(T) intersection() {
        plate2d(); translate([js + j_cl, -W]) square([L, 2*W]); }
    intersection() {
        outline3d();
        difference() {
            ext(2*W) translate([js - jw + j_cl, 0])
                square([jw + 0.01, ja - j_cv]);
            for (y=hook_y) ext(hook_len + 2*j_cl, y) hook2d(jr + j_cl, j_cv);
        }
    }
}

/* ---------- 1 mm chamfers on top & bottom edges ----------
   Applied to the outer rim and every hex opening. Not applied to the seam
   lock edges or to the 8 openings the standoffs snap into (the barbs need a
   square edge to catch).                                                  */
module chamfer_body() hull()
    for (sx=[-1,1], sy=[-1,1])
        translate([sx*(L/2-corner_r), sy*(W/2-corner_r), 0]) {
            cylinder(r1=corner_r-chamfer, r2=corner_r, h=chamfer);
            translate([0,0,chamfer]) cylinder(r=corner_r, h=T-2*chamfer);
            translate([0,0,T-chamfer]) cylinder(r1=corner_r, r2=corner_r-chamfer, h=chamfer);
        }
function is_leg(h) = len([for (g=legs) if (norm(g-h) < 0.01) 1]) > 0;
module hole_chamfers(side) {
    k = chamfer/cos(30);                       // 1 mm normal chamfer on a hex
    for (h=holes) if (sign(h[0]) == side && !is_leg(h)) translate(h) {
        translate([0,0,-0.01]) cylinder(r1=R+k+0.01, r2=R, h=chamfer+0.01, $fn=6);
        translate([0,0,T-chamfer]) cylinder(r1=R, r2=R+k+0.01, h=chamfer+0.01, $fn=6);
    }
}
module pin_holes(countersink) for (sy=[-1,1]) translate([0, sy*pin_y, 0]) {
    translate([0,0,-1]) cylinder(d=pin_d + 2*pin_cl, h=T+2);
    translate([0,0,-1]) linear_extrude(T+2)                     // keyway along Y
        square([key_w + 2*pin_cl, key_len + 2*pin_cl], center=true);
    if (countersink) translate([0,0,T - (head_d-pin_d)/2])
        cylinder(d1=pin_d + 2*pin_cl, d2=head_d + 2*pin_cl, h=(head_d-pin_d)/2 + 0.01);
}
notch_fillet = 3;        // rounds the two points where the notch meets the edge
// material near one notch, with the notch cut and its two points rounded
module notched2d(c) offset(r=notch_fillet) offset(delta=-notch_fillet)
    difference() { outline2d(); translate(notch_c(c)) circle(d=notch_d, $fn=96); }
// what gets removed around one notch (local window only)
module notch_cut2d(c) intersection() {
    translate(notch_c(c)) square(2*notch_d, center=true);
    difference() { offset(delta=5) outline2d(); notched2d(c); }
}
module finger_notches(side) {
    n = 5;                                          // chamfer steps (0.2 mm each)
    for (c=notch_corners) if (c[0] == side) {
        translate([0,0,-1]) linear_extrude(T+2) notch_cut2d(c);
        for (k=[0:n-1]) {
            g = chamfer*(n-k)/n;                     // 1.0 -> 0.2 mm
            translate([0,0, k*chamfer/n - (k==0?0.01:0)])
                linear_extrude(chamfer/n + 0.01) offset(delta=g) notch_cut2d(c);
            translate([0,0, T - (k+1)*chamfer/n])
                linear_extrude(chamfer/n + (k==0?0.01:0) + 0.001) offset(delta=g) notch_cut2d(c);
        }
    }
}
module left_half()  difference() { intersection() { left_raw();  chamfer_body(); }
                                   hole_chamfers(-1); pin_holes(true);  finger_notches(-1); }
module right_half() difference() { intersection() { right_raw(); chamfer_body(); }
                                   hole_chamfers(1);  pin_holes(false); finger_notches(1); }

// fastener, modelled in place: z=0 is the grate underside, head flush at z=T
module pin() difference() {
    union() {
        translate([0,0,-key_t-0.1]) linear_extrude(key_t)          // locking tab
            hull() for (sx=[-1,1]) translate([sx*(key_len-key_w)/2, 0]) circle(d=key_w);
        translate([0,0,-0.2]) cylinder(d=pin_d, h=T + 0.2);          // shaft
        translate([0,0,T - (head_d-pin_d)/2]) cylinder(d1=pin_d, d2=head_d, h=(head_d-pin_d)/2);
    }
    translate([0,0,T-1]) cube([head_d+1, 1.4, 2.01], center=true);  // coin / screwdriver slot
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
// left half is exported upside down (flap on the bed) so it prints without supports
if (part == "left")  translate([0,0,T]) rotate([0,180,0]) left_half();
if (part == "right") right_half();
if (part == "section") projection(cut=true) rotate([-90,0,0])
    translate([0, -hook_y[0], 0]) { left_half(); right_half(); }
if (part == "leg")   leg();
// printed tab-down: tab flat on the bed, head flares out at 45 deg (no supports)
if (part == "pin")   translate([0,0,key_t+0.1]) pin();
if (part == "preview") {
    translate([0,0,leg_h]) {
        color("SandyBrown") left_half();
        color("Peru") right_half();
    }
    for (p=legs) translate([p[0],p[1],0]) color("SlateGray") leg();
    for (sy=[-1,1]) translate([0, sy*pin_y, leg_h]) rotate(90) color("SteelBlue") pin();
}
