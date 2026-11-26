"""Design views (drawing sheets) for the GUNWEISZ .22 LR box, generated from
the same model as make_holder.py.  Writes drawings/sheet1_assembly.png and
drawings/sheet2_parts.png (+ a combined PDF).  Third-angle projection, mm."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_holder as mh
import manifold3d as m3d
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, PathPatch
from matplotlib.path import Path
from matplotlib.backends.backend_pdf import PdfPages

M = mh.M
INK, BODY, LOGO, SL, RND, CUT = "#111", "#2b2b2e", "#9a9a9a", "#d08a2c", "#c9a24a", "#e6e6e6"
OUT = os.path.join(mh.HERE, "drawings")


# ------------------------------------------------------------------ geometry
def parts():
    P = mh.build()
    s = mh.slider_assembled(True, 0)
    sliders = s + s.rotate([0, 0, 180])
    rounds = M.batch_boolean([(M.cylinder(mh.OAL - 1.1, 2.87, 2.87, 24) +
                               M.cylinder(1.1, mh.RIM_D / 2, mh.RIM_D / 2, 24).translate([0, 0, mh.OAL - 1.1]))
                              .translate([x, y, mh.FLOOR]) for x, y in mh.C], m3d.OpType.Add)
    return P, sliders, rounds


def polys(cs):
    return [np.array(p) for p in cs.to_polygons()]


def front(m):   # look along +y: (x, z)
    return m.rotate([-90, 0, 0])


def side(m):    # look along -x (from the left end): (y, z) -> plotted as (-y, z) so +y is to the left
    return m.rotate([0, 90, 0]).rotate([0, 0, 90])


def region(ax, rings, fc, ec=INK, lw=0.6, z=1, hatch=None, alpha=1):
    """Fill a set of rings as ONE path (nonzero rule) so holes stay open."""
    verts, codes = [], []
    for q in rings:
        if len(q) < 3:
            continue
        verts += list(q) + [q[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(q) - 1) + [Path.CLOSEPOLY]
    if verts:
        ax.add_patch(PathPatch(Path(np.array(verts), codes), fc=fc, ec=ec, lw=lw, zorder=z, hatch=hatch, alpha=alpha))


def fill(ax, cs, ox, oy, fc, ec=INK, lw=0.6, z=1, flip_x=False, hatch=None, alpha=1):
    rings = []
    for p in polys(cs):
        q = p.copy()
        if flip_x:
            q[:, 0] = -q[:, 0]
            q = q[::-1]                     # keep winding after mirroring
        rings.append(q + [ox, oy])
    region(ax, rings, fc, ec, lw, z, hatch, alpha)


def outline(ax, cs, ox, oy, lw=0.9, z=3, color=INK, flip_x=False):
    for p in polys(cs):
        q = np.vstack([p, p[:1]])
        if flip_x:
            q[:, 0] = -q[:, 0]
        ax.plot(q[:, 0] + ox, q[:, 1] + oy, color=color, lw=lw, zorder=z)


# ------------------------------------------------------------------ dimensions
def dim(ax, p0, p1, off, text=None, fs=7.5, ext=True, color="#1a4f9c"):
    """Linear dimension between p0 and p1, offset perpendicular by `off`."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0
    L = np.linalg.norm(d)
    n = np.array([-d[1], d[0]]) / L
    a, b = p0 + n * off, p1 + n * off
    if ext:
        for p, q in ((p0, a), (p1, b)):
            ax.plot([p[0], q[0] + n[0] * 1.2 * np.sign(off)], [p[1], q[1] + n[1] * 1.2 * np.sign(off)],
                    color=color, lw=0.35, zorder=6)
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="<|-|>", lw=0.6, color=color,
                                                    shrinkA=0, shrinkB=0, mutation_scale=6), zorder=6)
    mid = (a + b) / 2 + n * (1.6 if off >= 0 else -1.6)
    ang = np.degrees(np.arctan2(d[1], d[0]))
    if ang > 90 or ang < -90:
        ang += 180
    ax.text(mid[0], mid[1], text or f"{L:.1f}", ha="center", va="center", rotation=ang, fontsize=fs,
            color=color, zorder=7, bbox=dict(fc="white", ec="none", pad=0.4))


def note(ax, xy, txt, xytext, fs=7):
    ax.annotate(txt, xy=xy, xytext=xytext, fontsize=fs, color="#333",
                arrowprops=dict(arrowstyle="-", lw=0.5, color="#555"), zorder=8)


def label(ax, x, y, txt, fs=9):
    ax.text(x, y, txt, fontsize=fs, weight="bold", ha="center", color="#222")


def sheet(title, subtitle):
    fig = plt.figure(figsize=(16.54, 11.69), dpi=120)   # A3 landscape
    fig.patch.set_facecolor("white")
    ax = fig.add_axes([0.02, 0.06, 0.96, 0.86])
    ax.set_aspect("equal"); ax.axis("off")
    # border + title block
    fig.add_artist(plt.Rectangle((0.01, 0.01), 0.98, 0.98, transform=fig.transFigure, fill=False, lw=1.2))
    fig.text(0.02, 0.955, title, fontsize=17, weight="bold")
    fig.text(0.02, 0.932, subtitle, fontsize=10, color="#444")
    tb = [("PART", "GUNWEISZ 100-rd .22 LR box"), ("UNITS", "mm"), ("PROJ", "3rd angle"),
          ("SOURCE", "make_holder.py")]
    for i, (k, v) in enumerate(tb):
        fig.text(0.66 + (i % 2) * 0.165, 0.032 - (i // 2) * 0.016, f"{k}: {v}", fontsize=8, family="monospace")
    fig.add_artist(plt.Rectangle((0.655, 0.012), 0.33, 0.04, transform=fig.transFigure, fill=False, lw=0.8))
    return fig, ax


# ------------------------------------------------------------------ sheet 1
def sheet1(P, sliders, rounds):
    fig, ax = sheet("Design views 1/2: assembly",
                    "Box closed, both lock sliders locked.  Black = PLA body, gray = logo inlay (4 layers), "
                    "orange = PETG lock slider, gold = rounds (reference).")
    lid = P["lid_body"] + P["lid_logo"]
    tray = P["tray_body"] + P["tray_logo"]
    asm = lid + tray + sliders
    XO, YO = mh.XO, mh.YO
    # ---- TOP VIEW (x, y), origin at (0, 150)
    ox, oy = 0, 150
    fill(ax, asm.project(), ox, oy, BODY, z=1)
    fill(ax, P["lid_logo"].project(), ox, oy, LOGO, ec="none", z=2)
    fill(ax, sliders.project(), ox, oy, SL, z=3)
    lb = np.array(lid.bounding_box()); tb = np.array(tray.bounding_box())
    dim(ax, (lb[0] + ox, lb[4] + oy), (lb[3] + ox, lb[4] + oy), 8, f"{lb[3] - lb[0]:.1f} (over lock pads)")
    gx = XO + mh.LID_CLEAR + mh.LID_WALL
    dim(ax, (-gx + ox, -YO - 2.4 + oy), (gx + ox, -YO - 2.4 + oy), -8, f"{2 * gx:.1f}")
    dim(ax, (lb[3] + ox, lb[1] + oy), (lb[3] + ox, lb[4] + oy), -8, f"{lb[4] - lb[1]:.1f}")
    label(ax, ox, oy - lb[4] - 20, "TOP VIEW")
    note(ax, (lb[0] + 2 + ox, oy + 1), "lock slider\n(both ends)", (lb[0] - 34 + ox, oy + 18))
    # ---- FRONT VIEW (x, z), below top view
    ox, oy = 0, 40
    fa = front(asm).project()
    fill(ax, fa, ox, oy, BODY)
    fill(ax, front(sliders).project(), ox, oy, SL, z=3)
    # parting line (lid skirt bottom) for clarity
    ax.plot([-gx + ox, gx + ox], [mh.Z_SKIRT + oy] * 2, color="#888", lw=0.6, zorder=4)
    dim(ax, (lb[3] + ox, 0 + oy), (lb[3] + ox, mh.Z_TOP + oy), -10, f"{mh.Z_TOP:.1f} closed")
    dim(ax, (-XO + ox, oy), (-XO + ox, mh.TRAY_H + oy), 30, f"{mh.TRAY_H:.0f} tray")
    dim(ax, (lb[0] + ox, mh.Z_SKIRT + oy), (lb[0] + ox, mh.Z_TOP + oy), 18, f"{mh.Z_TOP - mh.Z_SKIRT:.1f} lid")
    dim(ax, (-XO + ox, oy), (XO + ox, oy), -8, f"{2 * XO:.1f} tray")
    note(ax, (0 + ox, mh.Z_SKIRT - 1.5 + oy), "finger scoop (both long sides)", (8 + ox, -14 + oy))
    label(ax, ox, oy - 26, "FRONT VIEW")
    # ---- RIGHT/END VIEW (y, z), to the right of front view
    ox, oy = 118, 40
    fill(ax, side(asm).project(), ox, oy, BODY, flip_x=True)
    fill(ax, side(sliders).project(), ox, oy, SL, z=3, flip_x=True)
    dim(ax, (-YO - 2.4 + ox, oy), (YO + 2.4 + ox, oy), -8, f"{2 * (YO + 2.4):.1f}")
    note(ax, (0 + ox, mh.LOCK_Z + oy), "lock pad + slider", (30 + ox, 40 + oy))
    label(ax, ox, oy - 26, "END VIEW (from left)")
    # ---- SECTION A-A through row 10 (holes + magnet), x-z
    yA = mh.C[:, 1].max()
    ox, oy = 0, -55
    cut = lambda m: m.rotate([90, 0, 0]).slice(yA)
    sec = lambda m: [np.c_[p[:, 0], -p[:, 1]] for p in polys(cut(m))]
    for m, fc, h in ((P["tray_body"], CUT, "////"), (P["lid_body"], CUT, "\\\\\\\\"),
                     (P["tray_logo"], LOGO, None), (P["lid_logo"], LOGO, None), (rounds, RND, None)):
        region(ax, [p[::-1] + [ox, oy] for p in sec(m)], fc, lw=0.5, z=2, hatch=h)
    rim = mh.FLOOR + mh.OAL
    note(ax, (ox + mh.C[:, 0].max(), rim + oy), f"{mh.HEADROOM:.1f} clearance over rims\n(lid on standoffs)",
         (ox + 60, rim + 14 + oy))
    mx = [p for p in mh.magnet_xy() if abs(p[1] - yA) < 0.1][0][0]
    note(ax, (ox + mx, mh.TRAY_H + 0.5 + oy), f"magnet pair, {mh.MAG_GAP:.0f} mm gap\n(6 x 2.5 mm magnets)",
         (ox + mx - 30, mh.TRAY_H + 20 + oy))
    dim(ax, (ox + XO + 4, oy), (ox + XO + 4, rim + oy), -6, f"{rim:.1f} rim height")
    dim(ax, (ox + XO + 4, mh.FLOOR + oy), (ox + XO + 4, mh.TRAY_H + oy), -16, f"{mh.HOLE_DEPTH:.0f} hole")
    label(ax, ox, oy - 12, f"SECTION A-A  (through outer hole row, y = {yA:.1f})")
    # cutting-plane line on the top view
    ax.plot([-gx - 6, gx + 6], [yA + 150] * 2, color="#c0392b", lw=0.8, ls=(0, (8, 3, 2, 3)), zorder=9)
    ax.text(-gx - 9, yA + 150, "A", color="#c0392b", fontsize=10, weight="bold", va="center")
    ax.text(gx + 7, yA + 150, "A", color="#c0392b", fontsize=10, weight="bold", va="center")
    # ---- ISO render inset
    iso = os.path.join(mh.HERE, "preview", "closed.png")
    if os.path.exists(iso):
        img = plt.imread(iso)[230:780, 300:1100]
        iax = fig.add_axes([0.735, 0.53, 0.25, 0.34]); iax.imshow(img); iax.axis("off")
        iax.set_title("ISOMETRIC (render)", fontsize=9, weight="bold")
    ex = plt.imread(os.path.join(mh.HERE, "preview", "assembly_exploded.png"))[180:820, 300:1150]
    iax = fig.add_axes([0.735, 0.12, 0.25, 0.34]); iax.imshow(ex); iax.axis("off")
    iax.set_title("EXPLODED (render)", fontsize=9, weight="bold")
    ax.set_xlim(-95, 230); ax.set_ylim(-75, 215)
    return fig


# ------------------------------------------------------------------ sheet 2
def sheet2(P):
    fig, ax = sheet("Design views 2/2: part details",
                    "Tray plan + hole detail, lid underside, lock slider (4:1).  All dimensions mm.")
    XO, YO = mh.XO, mh.YO
    # ---- TRAY PLAN (slice just under the top face), origin (0, 120)
    ox, oy = 0, 120
    top = P["tray_body"].slice(mh.TRAY_H - 0.6)
    fill(ax, top, ox, oy, BODY)
    dim(ax, (-XO + ox, YO + oy), (XO + ox, YO + oy), 7, f"{2 * XO:.2f}")
    dim(ax, (XO + ox, -YO + oy), (XO + ox, YO + oy), -7, f"{2 * YO:.2f}")
    c0, c1 = mh.C[0], mh.C[1]
    dim(ax, (c0[0] + ox, c0[1] + oy), (c1[0] + ox, c1[1] + oy), -6, f"{mh.PITCH} pitch")
    r1 = mh.C[mh.COLS]
    dim(ax, (c0[0] + ox, c0[1] + oy), (c0[0] + ox, r1[1] + oy), 8, f"{mh.ROW_DY:.2f}")
    note(ax, (c0[0] + ox, c0[1] + oy), f"100x  Ø{mh.HOLE_D} x {mh.HOLE_DEPTH:.0f} deep\n"
                                     f"csk {mh.FUNNEL_D} x {mh.FUNNEL_H} deep", (-XO - 40 + ox, -YO - 18 + oy))
    for x, y in mh.magnet_xy()[:1]:
        note(ax, (x + ox, y + oy), f"4x magnet pocket\n{mh.MAG_POCKET_D} x {mh.MAG_POCKET_H} deep",
             (-XO - 45 + ox, y + 10 + oy))
    note(ax, (-XO + 1.5 + ox, 0 + oy), "lock groove\n(both ends)", (-XO - 42 + ox, -8 + oy))
    note(ax, (0 + ox, YO - 1 + oy), "finger scoop", (20 + ox, YO + 16 + oy))
    label(ax, ox, oy + YO + 24, "TRAY: PLAN (top)")
    # ---- HOLE DETAIL (4:1) - section through one hole
    S = 4.0
    ox, oy = 105, 170
    h = M.cylinder(1, 1, 1)  # placeholder
    cx, cy = mh.C[0]
    blk = (P["tray_body"] ^ M.cube([12, 2, mh.TRAY_H + 1]).translate([cx - 6, cy - 1, -0.5]))
    region(ax, [np.c_[(p[:, 0] - cx) * S, -p[:, 1] * S][::-1] + [ox, oy - 40]
                for p in polys(blk.rotate([90, 0, 0]).slice(cy))], CUT, hatch="////")
    by = oy - 40
    dim(ax, (ox - mh.HOLE_D / 2 * S, by + mh.FLOOR * S), (ox + mh.HOLE_D / 2 * S, by + mh.FLOOR * S), -5, f"Ø{mh.HOLE_D}")
    dim(ax, (ox - mh.FUNNEL_D / 2 * S, by + mh.TRAY_H * S), (ox + mh.FUNNEL_D / 2 * S, by + mh.TRAY_H * S), 6, f"Ø{mh.FUNNEL_D}")
    dim(ax, (ox + 6 * S, by), (ox + 6 * S, by + mh.FLOOR * S), -5, f"{mh.FLOOR:.0f}")
    dim(ax, (ox + 6 * S, by + mh.FLOOR * S), (ox + 6 * S, by + mh.TRAY_H * S), -5, f"{mh.HOLE_DEPTH:.0f}")
    label(ax, ox, by + mh.TRAY_H * S + 18, "DETAIL B: HOLE (4:1)")
    # ---- LID UNDERSIDE (slice just below the ceiling, mirrored = seen from below)
    ox, oy = 0, 10
    un = P["lid_body"].slice(mh.Z_CEIL - 1.5)
    fill(ax, un, ox, oy, BODY, flip_x=True)
    outline(ax, P["lid_body"].project(), ox, oy, lw=0.5, color="#666", flip_x=True)
    for (x, y) in mh.standoff_xy()[:1]:
        note(ax, (-x + ox, y + oy), f"4x standoff Ø{mh.STANDOFF_D}\n(rests on tray top)", (60 + ox, -60 + oy))
    for (x, y) in mh.magnet_xy()[:1]:
        note(ax, (-x + ox, y + oy), f"4x magnet boss Ø{mh.MAG_BOSS_D}\npocket {mh.MAG_POCKET_D} x {mh.MAG_POCKET_H}",
             (60 + ox, 50 + oy))
    gx = XO + mh.LID_CLEAR + mh.LID_WALL
    dim(ax, (-XO - mh.LID_CLEAR + ox, -YO - mh.LID_CLEAR + oy - 3), (XO + mh.LID_CLEAR + ox, -YO - mh.LID_CLEAR + oy - 3),
        -6, f"{2 * (XO + mh.LID_CLEAR):.1f} inside ({mh.LID_CLEAR} clearance/side)")
    label(ax, ox, oy - YO - 22, "LID: UNDERSIDE (seen from below)")
    # ---- SLIDER, 4:1: front (x-z at mid y), top (x-y), side
    S = 4.0
    sl = mh.slider()
    bb = np.array(sl.bounding_box())
    ox, oy = 182, 40
    # top view (looking down -z): x horizontal, y vertical
    for p in polys(sl.project()):
        ax.add_patch(Polygon(np.c_[p[:, 0] * S, p[:, 1] * S] + [ox, oy], closed=True, fc=SL, ec=INK, lw=0.6))
    dim(ax, (ox + bb[0] * S, oy + bb[4] * S), (ox + bb[3] * S, oy + bb[4] * S), 6, f"{bb[3] - bb[0]:.1f}")
    dim(ax, (ox + bb[3] * S, oy), (ox + bb[3] * S, oy + bb[4] * S), -6, f"{bb[4]:.1f}")
    dim(ax, (ox + bb[3] * S - mh.BAR_W * 0, oy), (ox + bb[3] * S, oy + mh.BAR_W * S), -18, f"bar {mh.BAR_W:.0f}")
    label(ax, ox + 15, oy - 12, "SLIDER: TOP (4:1)")
    # side view (x-z through the free end, shows the catches)
    oy2 = oy + bb[4] * S + 22
    yc = mh.SLIDER_L - 1.0
    for p in polys(sl.rotate([90, 0, 0]).slice(yc)):
        q = np.c_[p[:, 0] * S, -p[:, 1] * S]
        ax.add_patch(Polygon(q + [ox, oy2], closed=True, fc=SL, ec=INK, lw=0.6))
    yb = mh.BAR_W / 2
    for p in polys(sl.rotate([90, 0, 0]).slice(yb)):
        q = np.c_[p[:, 0] * S, -p[:, 1] * S]
        ax.plot(*np.vstack([q, q[:1]]).T + np.array([[ox], [oy2]]), color="#7a4d12", lw=0.6, ls="--")
    dim(ax, (ox + bb[3] * S + 4, oy2 + bb[2] * S), (ox + bb[3] * S + 4, oy2 + bb[5] * S), -4, f"{bb[5] - bb[2]:.1f}")
    dim(ax, (ox + mh.LIP_T * S, oy2 + (mh.OPEN_H - 0.2) * S), (ox + mh.LIP_T * S, oy2 + (mh.OPEN_H + mh.CATCH) * S),
        -14, f"catch {mh.CATCH}")
    note(ax, (ox + (mh.LIP_T + 1) * S, oy2 + (mh.OPEN_H - 0.9) * S), f"spring arm {mh.ARM_T} thick,\n"
         f"flex gap {mh.SLIT}", (ox + 50, oy2 + 26))
    note(ax, (ox + 5 * S, oy2), f"bar {mh.BAR_W:.0f} x {mh.BAR_H:.0f}\n(dashed: section at bar)", (ox + 50, oy2 - 22))
    label(ax, ox + 15, oy2 + bb[5] * S + 10, "SLIDER: SECTION AT CATCHES (4:1)")
    ax.text(ox - 10, oy - 30, f"Print: PETG, standing on end, 0.12 mm layers, 100% infill.\n"
            f"Travel {mh.LOCK_TRAVEL:.0f} mm, detent at mid-travel. Lid may lift {mh.LOCK_FLOAT + mh.LOCK_CLEAR:.2f} when locked.",
            fontsize=8, color="#333")
    ax.set_xlim(-110, 255); ax.set_ylim(-60, 215)
    return fig


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    P, sliders, rounds = parts()
    f1, f2 = sheet1(P, sliders, rounds), sheet2(P)
    f1.savefig(os.path.join(OUT, "sheet1_assembly.png"))
    f2.savefig(os.path.join(OUT, "sheet2_parts.png"))
    with PdfPages(os.path.join(OUT, "gunweisz_22lr_box_design_views.pdf")) as pdf:
        pdf.savefig(f1); pdf.savefig(f2)
    print(sorted(os.listdir(OUT)))
