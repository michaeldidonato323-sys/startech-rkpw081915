"""
StarTech.com 8-Outlet 1U Horizontal Rackmount PDU (RKPW081915)
120V / 15A (12A UL), 1800J Surge Protection, 6ft Integrated Cord, TAA

Parametric 3D CAD & Multi-Body STEP AP214 Assembly (ISO 10303-214)

Outputs release STEP AP214 assembly under ./cad/:
  - StarTech_RKPW081915_1U_PDU_AP214.step

Coordinate System & Direct 19-Inch EIA-310-D Rack Mating (Creo Parametric):
  - X = 0.00 : Chassis & 19-inch rack centerline (-X front-left, +X front-right)
  - Y = 0.00 : Rear mating face of the integral 1U 19-inch rackmount ears
               (mate directly to rack FRONT_RAIL_FACE_Y or REAR_RAIL_FACE_Y)
  - Z = 0.00 : Underside of the 1U steel chassis (42.70 mm height; +0.875 mm
               centered vertical offset aligns ear slots to exact EIA-310-D
               1U Hole 1 = 6.350 mm & Hole 3 = 38.100 mm within 44.45 mm 1U bay)

Controlled Dimensions (StarTech.com RKPW081915 Official Datasheet + EIA-310-D):
  - Overall Width (w/ 19" Ears)    : 482.60 mm (19.00 in) [X: -241.30 to +241.30]
  - Chassis Body Width (behind)    : 438.00 mm (17.24 in) [X: -219.00 to +219.00]
  - Overall Height (1U)            :  42.70 mm ( 1.68 in) [Z:    0.00 to  +42.70]
  - Chassis Metal Depth            :  95.50 mm ( 3.76 in) [Y:   -1.50 to  +94.00]
  - Depth w/ Rear Outlets          :  97.90 mm ( 3.85 in) [Y:   -1.50 to  +96.40]
  - Depth w/ Strain-Relief Bushing : 117.50 mm ( 4.63 in) [Y:   -1.50 to +116.00]
  - Front Breaker Switch Projection:   5.30 mm forward of front face (Y = -6.80)
  - EIA-310-D Slot Horizontal Pitch: 465.125 mm (18.312 in) [X = +/-232.5625]
  - EIA-310-D Slot Vertical Pitch  :  31.750 mm ( 1.250 in) [Z = 5.475 & 37.225]
  - Rear Outlets                   : 8x NEMA 5-15R (4 duplex pairs, 40.0 mm pitch)
"""

from __future__ import annotations

import math
from pathlib import Path
import cadquery as cq


# ---------------------------------------------------------------------------
# Controlled Mechanical Dimensions (mm) — StarTech.com RKPW081915 Datasheet
# ---------------------------------------------------------------------------
# Overall 19-inch EIA-310-D front face & rackmount ears
RACK_TOTAL_W = 482.60            # 19.000 in official overall width (X: +/-241.30)
CHASSIS_H = 42.70                # 1.681 in (42.7 mm) official datasheet height (Z: 0..42.70)
CHASSIS_TOTAL_D = 95.50          # 3.760 in (95.5 mm) official datasheet metal depth
WALL_T = 1.50                    # 16-gauge heavy-duty black powder-coated steel

# Y datum: Y = 0.00 is rear mating face of the integral front rackmount ears
FRONT_FACE_Y = -WALL_T           # -1.50 mm (front surface of integral 19" plate)
BODY_REAR_Y = CHASSIS_TOTAL_D - WALL_T  # +94.00 mm (rear exterior steel face)
BODY_DEPTH = BODY_REAR_Y         # 94.00 mm chassis depth behind rack-rail plane

# Chassis body width (clears 450.85 mm 19-inch rail opening by 6.425 mm per side)
BODY_W = 438.00                  # X: -219.00 to +219.00 mm
BODY_HALF_W = BODY_W / 2.0       # 219.00 mm
EAR_CORNER_R = 2.50              # Outer rack ear corner fillet radius

# EIA-310-D 1U Rackmount Ear Slots (4x closed horizontal obround slots)
EIA_PITCH_X = 465.125            # 18.312 in exact EIA-310-D horizontal pitch
EIA_SLOT_X = EIA_PITCH_X / 2.0   # +/-232.5625 mm
EIA_PITCH_Z = 31.750             # 1.250 in exact EIA-310-D 1U Hole 1 -> Hole 3 pitch
EIA_SLOT_Z_BOT = (CHASSIS_H - EIA_PITCH_Z) / 2.0   # 5.475 mm (symmetric in 42.70 mm)
EIA_SLOT_Z_TOP = EIA_SLOT_Z_BOT + EIA_PITCH_Z      # 37.225 mm
EIA_SLOT_W = 10.50               # Clears M5, M6, and #10-32 rack screws
EIA_SLOT_H = 6.80                # Obround slot height

# Top cover fastener pattern (6x M3 Phillips pan-head black screws)
TOP_SCREW_XS = (-195.00, 0.00, +195.00)
TOP_SCREW_YS = (8.00, BODY_REAR_Y - 8.00)  # +8.00 and +86.00 mm
TOP_FLANGE_W = 12.00             # Internal bent screw-mounting flange width

# Front panel controls & indicators (Z centered at mid-height)
MID_Z = CHASSIS_H / 2.0          # 21.35 mm
LED_SURGE_X = -152.00            # Left indicator: SURGE (Amber/Red-Orange)
LED_GROUND_X = -132.00           # Right indicator: GROUND (Green)
LED_HOLE_DIA = 6.20
LED_BEZEL_OD = 7.80
LED_LENS_DIA = 5.00

SWITCH_X = +194.00               # Front-right illuminated 15A breaker / RESET-OFF rocker
SWITCH_CUTOUT_W = 14.40
SWITCH_CUTOUT_H = 29.00
SWITCH_BEZEL_W = 18.40
SWITCH_BEZEL_H = 33.40
SWITCH_BEZEL_PROJ = 3.00         # Protrudes forward to Y = -4.50 mm
SWITCH_ROCKER_PROJ = 5.30        # Rocker tip at Y = -6.80 mm (clears VEVOR glass door)
SWITCH_BODY_DEPTH = 26.00        # Internal breaker housing Y: 0.00 to +26.00 mm

# Rear panel 8x NEMA 5-15R outlets (4 duplex pairs, uniform 40.00 mm pitch)
OUTLET_PITCH_X = 40.00
OUTLET_XS = tuple(162.0 - i * OUTLET_PITCH_X for i in range(8))
# -> (+162, +122, +82, +42, +2, -38, -78, -118) mm
DUPLEX_SCREW_XS = (142.0, 62.0, -18.0, -98.0)  # Center M3 screw per duplex pair
OUTLET_FACE_W = 25.60
OUTLET_FACE_H = 26.60
OUTLET_PROJ_Y = 2.40             # Protrudes rear to Y = +96.40 mm
OUTLET_BACK_DEPTH = 20.00        # Internal receptacle block Y: +72.50 to +92.50 mm

# Rear power cord entry & Heyco-style strain-relief bushing (+X behind breaker switch)
CORD_X = +198.00                 # 21.0 mm from +X side wall, 12.2 mm clear of Outlet 1
CORD_HOLE_DIA = 16.00
STRAIN_RELIEF_LEN = 22.00        # Extends from Y = +94.00 to Y = +116.00 mm
CORD_OD = 9.60                   # Heavy-duty 14 AWG / 3C SJT black jacket


def _union_all(solids: list[cq.Workplane]) -> cq.Workplane:
    """Combine a list of Workplanes into a single multi-solid Compound Workplane."""
    shapes = []
    for wp in solids:
        shapes.extend(wp.solids().vals())
    return cq.Workplane(obj=cq.Compound.makeCompound(shapes))


def _box(
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
) -> cq.Workplane:
    """Create an axis-aligned solid box spanning [x0, x1] x [y0, y1] x [z0, z1]."""
    dx = x1 - x0
    dy = y1 - y0
    dz = z1 - z0
    return (
        cq.Workplane("XY")
        .box(dx, dy, dz, centered=(True, True, True))
        .translate(((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0))
    )


def _cyl_y(
    cx: float,
    cz: float,
    y0: float,
    y1: float,
    radius: float,
) -> cq.Workplane:
    """Create a cylinder aligned along the Y axis from y0 to y1 centered at (cx, cz)."""
    length = abs(y1 - y0)
    yc = (y0 + y1) / 2.0
    return (
        cq.Workplane("XZ")
        .circle(radius)
        .extrude(length / 2.0, both=True)
        .translate((cx, yc, cz))
    )


def _stadium_cutout_y(
    cx: float,
    cz: float,
    y0: float,
    y1: float,
    slot_w: float,
    slot_h: float,
) -> cq.Workplane:
    """Create a horizontal obround/stadium cutter along Y (slot_w >= slot_h)."""
    r = slot_h / 2.0
    straight = max(0.0, slot_w - slot_h)
    mid = _box(cx - straight / 2.0, cx + straight / 2.0, y0, y1, cz - r, cz + r)
    left = _cyl_y(cx - straight / 2.0, cz, y0, y1, r)
    right = _cyl_y(cx + straight / 2.0, cz, y0, y1, r)
    return mid.union(left).union(right)


def _pan_screw_z(cx: float, cy: float, z_seat: float, head_r: float = 2.8, head_h: float = 1.6) -> cq.Workplane:
    """M3 Phillips pan-head screw seated on top of Z = z_seat."""
    head = (
        cq.Workplane("XY")
        .circle(head_r)
        .extrude(head_h)
        .edges(">Z")
        .fillet(0.55)
        .translate((cx, cy, z_seat))
    )
    # Cross drive recess
    slot_w = 0.75
    slot_l = head_r * 1.15
    slot_d = 0.70
    c1 = _box(cx - slot_l / 2.0, cx + slot_l / 2.0, cy - slot_w / 2.0, cy + slot_w / 2.0, z_seat + head_h - slot_d, z_seat + head_h + 0.5)
    c2 = _box(cx - slot_w / 2.0, cx + slot_w / 2.0, cy - slot_l / 2.0, cy + slot_l / 2.0, z_seat + head_h - slot_d, z_seat + head_h + 0.5)
    return head.cut(c1).cut(c2)


def _pan_screw_y(cx: float, cz: float, y_seat: float, head_r: float = 2.6, head_h: float = 1.5) -> cq.Workplane:
    """M3 Phillips pan-head screw seated on rear face Y = y_seat (protruding +Y)."""
    head = (
        cq.Workplane("XZ")
        .circle(head_r)
        .extrude(-head_h)  # XZ normal is -Y, so -head_h extrudes in +Y
        .edges(">Y")
        .fillet(0.5)
        .translate((cx, y_seat, cz))
    )
    slot_w = 0.70
    slot_l = head_r * 1.15
    slot_d = 0.65
    c1 = _box(cx - slot_l / 2.0, cx + slot_l / 2.0, y_seat + head_h - slot_d, y_seat + head_h + 0.5, cz - slot_w / 2.0, cz + slot_w / 2.0)
    c2 = _box(cx - slot_w / 2.0, cx + slot_w / 2.0, y_seat + head_h - slot_d, y_seat + head_h + 0.5, cz - slot_l / 2.0, cz + slot_l / 2.0)
    return head.cut(c1).cut(c2)


# ---------------------------------------------------------------------------
# 1. Steel Chassis Enclosure (Front Face + Integral 19" Ears, Lower Body, Lid)
# ---------------------------------------------------------------------------
def build_front_face_and_ears() -> cq.Workplane:
    """Integral 1.50 mm black steel front faceplate with 19" EIA-310-D rack ears."""
    plate = (
        _box(-RACK_TOTAL_W / 2.0, RACK_TOTAL_W / 2.0, FRONT_FACE_Y, 0.0, 0.0, CHASSIS_H)
        .edges("|Y")
        .fillet(EAR_CORNER_R)
    )

    # 4x EIA-310-D 1U rackmount ear slots
    for sx in (-EIA_SLOT_X, +EIA_SLOT_X):
        for sz in (EIA_SLOT_Z_BOT, EIA_SLOT_Z_TOP):
            plate = plate.cut(_stadium_cutout_y(sx, sz, FRONT_FACE_Y - 1.0, 1.0, EIA_SLOT_W, EIA_SLOT_H))

    # 2x Front status LED holes (SURGE & GROUND)
    for lx in (LED_SURGE_X, LED_GROUND_X):
        plate = plate.cut(_cyl_y(lx, MID_Z, FRONT_FACE_Y - 1.0, 1.0, LED_HOLE_DIA / 2.0))

    # Front-right circuit breaker / power rocker switch cutout
    plate = plate.cut(
        _box(
            SWITCH_X - SWITCH_CUTOUT_W / 2.0,
            SWITCH_X + SWITCH_CUTOUT_W / 2.0,
            FRONT_FACE_Y - 1.0,
            1.0,
            MID_Z - SWITCH_CUTOUT_H / 2.0,
            MID_Z + SWITCH_CUTOUT_H / 2.0,
        )
    )
    return plate


def build_lower_chassis_body() -> cq.Workplane:
    """1.50 mm folded steel U-channel body, rear wall w/ 8x NEMA 5-15R cutouts, and top flanges."""
    body_top_z = CHASSIS_H - WALL_T  # 41.20 mm (top lid sits flush 41.20..42.70)

    # Start with solid outer prism, hollow out the interior cavity
    outer = _box(-BODY_HALF_W, BODY_HALF_W, 0.0, BODY_REAR_Y, 0.0, body_top_z)
    cavity = _box(
        -BODY_HALF_W + WALL_T,
        BODY_HALF_W - WALL_T,
        -1.0,                       # Open toward front faceplate (closed by front plate)
        BODY_REAR_Y - WALL_T,
        WALL_T,
        body_top_z + 1.0,           # Open on top (closed by removable top lid)
    )
    shell = outer.cut(cavity)

    # Internal inward-bent top mounting flanges (front & rear) for the 6x M3 lid screws
    front_flange = _box(
        -BODY_HALF_W + WALL_T,
        BODY_HALF_W - WALL_T,
        0.0,
        TOP_FLANGE_W,
        body_top_z - WALL_T,
        body_top_z,
    )
    rear_flange = _box(
        -BODY_HALF_W + WALL_T,
        BODY_HALF_W - WALL_T,
        BODY_REAR_Y - WALL_T - TOP_FLANGE_W,
        BODY_REAR_Y - WALL_T,
        body_top_z - WALL_T,
        body_top_z,
    )
    shell = shell.union(front_flange).union(rear_flange)

    # Clearance holes in top flanges for the 6x M3 lid screws
    for sx in TOP_SCREW_XS:
        for sy in TOP_SCREW_YS:
            hole = (
                cq.Workplane("XY")
                .circle(1.60)
                .extrude(WALL_T + 2.0)
                .translate((sx, sy, body_top_z - WALL_T - 1.0))
            )
            shell = shell.cut(hole)

    # 8x NEMA 5-15R rear panel cutouts
    for ox in OUTLET_XS:
        shell = shell.cut(
            _box(
                ox - OUTLET_FACE_W / 2.0,
                ox + OUTLET_FACE_W / 2.0,
                BODY_REAR_Y - WALL_T - 1.0,
                BODY_REAR_Y + 1.0,
                MID_Z - OUTLET_FACE_H / 2.0,
                MID_Z + OUTLET_FACE_H / 2.0,
            )
        )

    # 4x M3 duplex receptacle mounting holes
    for dx in DUPLEX_SCREW_XS:
        shell = shell.cut(_cyl_y(dx, MID_Z, BODY_REAR_Y - WALL_T - 1.0, BODY_REAR_Y + 1.0, 1.70))

    # Rear power cord strain-relief bushing hole (+X side behind breaker switch)
    shell = shell.cut(_cyl_y(CORD_X, MID_Z, BODY_REAR_Y - WALL_T - 1.0, BODY_REAR_Y + 1.0, CORD_HOLE_DIA / 2.0))

    return shell


def build_top_cover() -> cq.Workplane:
    """Removable 1.50 mm black powder-coated steel top cover with 6x M3 clearance holes."""
    lid = _box(-BODY_HALF_W, BODY_HALF_W, 0.0, BODY_REAR_Y, CHASSIS_H - WALL_T, CHASSIS_H)
    for sx in TOP_SCREW_XS:
        for sy in TOP_SCREW_YS:
            hole = (
                cq.Workplane("XY")
                .circle(1.70)
                .extrude(WALL_T + 2.0)
                .translate((sx, sy, CHASSIS_H - WALL_T - 1.0))
            )
            lid = lid.cut(hole)
    return lid


def build_chassis_fasteners() -> cq.Workplane:
    """6x top-cover M3 Phillips screws + 4x rear duplex-outlet M3 Phillips screws."""
    screws = []
    for sx in TOP_SCREW_XS:
        for sy in TOP_SCREW_YS:
            screws.append(_pan_screw_z(sx, sy, CHASSIS_H))
    for dx in DUPLEX_SCREW_XS:
        screws.append(_pan_screw_y(dx, MID_Z, BODY_REAR_Y))
    return _union_all(screws)


# ---------------------------------------------------------------------------
# 2. Front Controls & Status Indicators (Breaker Switch, Red Rocker, LEDs)
# ---------------------------------------------------------------------------
def build_breaker_switch_assembly() -> tuple[cq.Workplane, cq.Workplane]:
    """
    Front-right 15A illuminated circuit breaker / power-reset rocker switch.
    Returns (black_bezel_and_housing, translucent_red_rocker).
    """
    # Outer snap-in bezel sitting flush on front face (Y: -4.50 to -1.50)
    bezel_outer = (
        _box(
            SWITCH_X - SWITCH_BEZEL_W / 2.0,
            SWITCH_X + SWITCH_BEZEL_W / 2.0,
            FRONT_FACE_Y - SWITCH_BEZEL_PROJ,
            FRONT_FACE_Y,
            MID_Z - SWITCH_BEZEL_H / 2.0,
            MID_Z + SWITCH_BEZEL_H / 2.0,
        )
        .edges("|Y")
        .fillet(1.0)
    )
    # Recessed switch pocket in bezel (frames the rocker & guards against bumps)
    pocket = _box(
        SWITCH_X - 6.0,
        SWITCH_X + 6.0,
        FRONT_FACE_Y - SWITCH_BEZEL_PROJ - 1.0,
        FRONT_FACE_Y + 0.1,
        MID_Z - 11.8,
        MID_Z + 11.8,
    )
    bezel = bezel_outer.cut(pocket)

    # Neck passing through the 1.50 mm front steel cutout (clear of steel by 0.05 mm)
    neck = _box(
        SWITCH_X - (SWITCH_CUTOUT_W / 2.0 - 0.05),
        SWITCH_X + (SWITCH_CUTOUT_W / 2.0 - 0.05),
        FRONT_FACE_Y,
        0.0,
        MID_Z - (SWITCH_CUTOUT_H / 2.0 - 0.05),
        MID_Z + (SWITCH_CUTOUT_H / 2.0 - 0.05),
    )
    # Internal thermal-magnetic 15A breaker housing behind front plate (Y: 0..26 mm)
    housing = _box(
        SWITCH_X - 7.1,
        SWITCH_X + 7.1,
        0.0,
        SWITCH_BODY_DEPTH,
        MID_Z - 14.2,
        MID_Z + 14.2,
    )
    # Two brass quick-connect spade terminals on rear of breaker (Y: 26..34 mm)
    term_top = _box(SWITCH_X - 3.2, SWITCH_X + 3.2, SWITCH_BODY_DEPTH, SWITCH_BODY_DEPTH + 8.0, MID_Z + 5.5, MID_Z + 6.5)
    term_bot = _box(SWITCH_X - 3.2, SWITCH_X + 3.2, SWITCH_BODY_DEPTH, SWITCH_BODY_DEPTH + 8.0, MID_Z - 6.5, MID_Z - 5.5)

    bezel_housing = bezel.union(neck).union(housing).union(term_top).union(term_bot)

    # Illuminated translucent ruby-red angled rocker actuator (RESET top / OFF bottom)
    # Built as a clean 2D profile on YZ plane extruded along X
    rocker_w = 10.80
    rocker_profile = (
        cq.Workplane("YZ")
        .moveTo(FRONT_FACE_Y - 0.2, MID_Z - 10.6)
        .lineTo(FRONT_FACE_Y - SWITCH_ROCKER_PROJ, MID_Z - 9.8)   # Bottom OFF edge projects out
        .lineTo(FRONT_FACE_Y - 3.6, MID_Z)                        # Center pivot crease
        .lineTo(FRONT_FACE_Y - 2.2, MID_Z + 10.2)                 # Top RESET pressed in (ON)
        .lineTo(FRONT_FACE_Y - 0.2, MID_Z + 10.6)
        .close()
        .extrude(rocker_w / 2.0, both=True)
        .translate((SWITCH_X, 0.0, 0.0))
        .edges("|X")
        .fillet(0.6)
    )
    return bezel_housing, rocker_profile


def build_front_leds() -> tuple[cq.Workplane, cq.Workplane, cq.Workplane]:
    """
    2x panel-mount front status LEDs: SURGE (amber, left) & GROUND (green, right).
    Returns (black_bezels, surge_amber_lens, ground_green_lens).
    """
    bezels = []
    for lx in (LED_SURGE_X, LED_GROUND_X):
        flange = _cyl_y(lx, MID_Z, FRONT_FACE_Y - 1.8, FRONT_FACE_Y, LED_BEZEL_OD / 2.0)
        barrel = _cyl_y(lx, MID_Z, FRONT_FACE_Y, 8.5, (LED_HOLE_DIA - 0.15) / 2.0)
        bore = _cyl_y(lx, MID_Z, FRONT_FACE_Y - 2.5, 9.0, LED_LENS_DIA / 2.0 + 0.05)
        bezels.append(flange.union(barrel).cut(bore))

    def _domed_led(cx: float) -> cq.Workplane:
        r = LED_LENS_DIA / 2.0
        shank = _cyl_y(cx, MID_Z, FRONT_FACE_Y - 1.5, 7.0, r)
        dome = (
            cq.Workplane("XY")
            .sphere(r)
            .translate((cx, FRONT_FACE_Y - 1.5, MID_Z))
        )
        return shank.union(dome)

    return _union_all(bezels), _domed_led(LED_SURGE_X), _domed_led(LED_GROUND_X)


# ---------------------------------------------------------------------------
# 3. Rear 8x NEMA 5-15R Outlets, Internal Busbars & Surge PCB
# ---------------------------------------------------------------------------
def _build_single_nema_5_15r(cx: float) -> cq.Workplane:
    """
    Single authentic NEMA 5-15R receptacle module at X = cx, Z = MID_Z.
    Orientation matches StarTech RKPW081915 rear panel:
      - Two horizontal blade slots stacked vertically (top = Neutral 8.2 mm, bottom = Hot 6.6 mm)
      - D-shaped Ground pin hole to the +X side (left when viewing rear face)
    """
    fw = OUTLET_FACE_W - 0.10  # 25.50 mm (0.05 mm clearance inside steel cutout)
    fh = OUTLET_FACE_H - 0.10  # 26.50 mm

    # Front-protruding socket face (Y: 92.50 to +96.40 mm)
    face_block = (
        _box(cx - fw / 2.0, cx + fw / 2.0, BODY_REAR_Y - WALL_T, BODY_REAR_Y + OUTLET_PROJ_Y, MID_Z - fh / 2.0, MID_Z + fh / 2.0)
        .edges("|Y")
        .fillet(0.8)
    )
    # Rear retention shoulder + internal molded receptacle housing (Y: 72.50 to 92.50 mm)
    rear_housing = _box(
        cx - (fw / 2.0 + 1.8),
        cx + (fw / 2.0 + 1.8),
        BODY_REAR_Y - WALL_T - OUTLET_BACK_DEPTH,
        BODY_REAR_Y - WALL_T,
        MID_Z - (fh / 2.0 + 1.5),
        MID_Z + (fh / 2.0 + 1.5),
    )
    mod = face_block.union(rear_housing)

    # Authentic NEMA 5-15R contact cutouts recessed 14 mm deep from Y = +96.40 mm
    y_cut_end = BODY_REAR_Y + OUTLET_PROJ_Y + 0.5
    y_cut_start = BODY_REAR_Y + OUTLET_PROJ_Y - 14.0

    # Neutral slot (longer horizontal blade, upper position, offset slightly toward -X)
    neutral_slot = _box(cx - 7.8, cx + 0.6, y_cut_start, y_cut_end, MID_Z + 5.2, MID_Z + 7.2)
    # Hot slot (shorter horizontal blade, lower position, aligned on right edge)
    hot_slot = _box(cx - 6.2, cx + 0.6, y_cut_start, y_cut_end, MID_Z - 7.2, MID_Z - 5.2)
    # Ground pin D-hole (on +X side, centered vertically at MID_Z)
    gnd_x = cx + 7.2
    gnd_cyl = _cyl_y(gnd_x, MID_Z, y_cut_start, y_cut_end, 2.4)
    gnd_flat = _box(gnd_x - 2.4, gnd_x, y_cut_start, y_cut_end, MID_Z - 2.4, MID_Z + 2.4)

    return mod.cut(neutral_slot).cut(hot_slot).cut(gnd_cyl).cut(gnd_flat)


def build_nema_outlets_and_internals() -> tuple[cq.Workplane, cq.Workplane, cq.Workplane, cq.Workplane]:
    """
    Returns (outlets_8x_black, copper_busbars, surge_pcb_green, mov_components_blue).
    """
    outlets = [_build_single_nema_5_15r(ox) for ox in OUTLET_XS]

    # 3x internal solid brass/copper power distribution busbars behind the 8 sockets
    # Spanning X = -126..+170 mm, Y = 64.0..66.5 mm (clear of outlet backs at Y = 72.5 mm!)
    bus_x0 = OUTLET_XS[-1] - 8.0   # -126.0
    bus_x1 = OUTLET_XS[0] + 8.0    # +170.0
    bus_bars = [
        _box(bus_x0, bus_x1, 63.0, 65.0, MID_Z + 8.0, MID_Z + 11.0),   # Neutral rail
        _box(bus_x0, bus_x1, 63.0, 65.0, MID_Z - 1.5, MID_Z + 1.5),    # Ground rail
        _box(bus_x0, bus_x1, 63.0, 65.0, MID_Z - 11.0, MID_Z - 8.0),   # Hot rail
    ]
    # Short vertical copper tap tabs from busbars into each outlet rear (Y: 65.0..72.5)
    for ox in OUTLET_XS:
        for bz in (MID_Z + 9.5, MID_Z, MID_Z - 9.5):
            bus_bars.append(_box(ox - 1.5, ox + 1.5, 65.0, 72.5, bz - 1.2, bz + 1.2))

    # Internal 1800J Surge Protection & LED Driver PCB (mounted on -X side behind LEDs)
    # X: -206 to -128 mm (completely clear of outlet #8 rear housing which ends at X = -132.6!)
    # Let's keep X in [-208.0, -138.0] (70 mm x 56 mm FR4 PCB) -> >5 mm clearance to outlet #8!
    pcb_x0, pcb_x1 = -208.0, -138.0
    pcb_y0, pcb_y1 = 14.0, 70.0
    pcb_z0, pcb_z1 = 7.5, 9.1
    pcb = _box(pcb_x0, pcb_x1, pcb_y0, pcb_y1, pcb_z0, pcb_z1)
    # 4x nylon PCB standoffs sitting cleanly on chassis bottom interior Z = 1.50..7.50 mm
    for sx in (pcb_x0 + 5.0, pcb_x1 - 5.0):
        for sy in (pcb_y0 + 5.0, pcb_y1 - 5.0):
            standoff = (
                cq.Workplane("XY")
                .circle(3.0)
                .extrude(pcb_z0 - WALL_T)
                .translate((sx, sy, WALL_T))
            )
            pcb = pcb.union(standoff)

    # 3x 20 mm Blue MOV Varistor Discs (1800J L-N / L-G / N-G surge clamping) + X2 EMI cap
    movs = []
    for mx in (-194.0, -174.0, -154.0):
        disc = (
            cq.Workplane("XZ")
            .circle(9.5)
            .extrude(2.2, both=True)
            .translate((mx, 42.0, pcb_z1 + 11.5))
        )
        lead1 = cq.Workplane("XY").circle(0.55).extrude(4.0).translate((mx - 4.0, 42.0, pcb_z1))
        lead2 = cq.Workplane("XY").circle(0.55).extrude(4.0).translate((mx + 4.0, 42.0, pcb_z1))
        movs.append(disc.union(lead1).union(lead2))
    # X2 film EMI suppression capacitor box
    x2_cap = _box(-198.0, -172.0, 20.0, 30.0, pcb_z1, pcb_z1 + 14.0)
    movs.append(x2_cap)

    return _union_all(outlets), _union_all(bus_bars), pcb, _union_all(movs)


# ---------------------------------------------------------------------------
# 4. Rear Power Cord Strain-Relief Bushing & Suppressible 14AWG Cord + Plug
# ---------------------------------------------------------------------------
def build_strain_relief_bushing() -> cq.Workplane:
    """
    Fixed Heyco-style ribbed black nylon strain-relief bushing on rear face (+X).
    Defines fixed chassis + strain-relief rear clearance envelope (Y = +116.0 mm).
    """
    # Hex mounting collar seated on Y = BODY_REAR_Y (94.0..99.0 mm)
    hex_nut = (
        cq.Workplane("XZ")
        .polygon(6, 22.0)
        .extrude(-5.0)  # extrudes +Y
        .translate((CORD_X, BODY_REAR_Y, MID_Z))
    )
    # Internal panel lock barrel (Y: 88.0..94.0 mm, fits Ø16 mm panel hole)
    inner_barrel = _cyl_y(CORD_X, MID_Z, BODY_REAR_Y - 6.0, BODY_REAR_Y, CORD_HOLE_DIA / 2.0 - 0.1)
    # Tapered/stepped flex strain-relief boot (Y: 99.0..116.0 mm)
    boot_base = _cyl_y(CORD_X, MID_Z, BODY_REAR_Y + 5.0, BODY_REAR_Y + 13.0, 7.6)
    boot_tip = _cyl_y(CORD_X, MID_Z, BODY_REAR_Y + 13.0, BODY_REAR_Y + STRAIN_RELIEF_LEN, 6.4)
    # Outer relief ribs
    ribs = [
        _cyl_y(CORD_X, MID_Z, BODY_REAR_Y + 7.5, BODY_REAR_Y + 9.2, 8.4),
        _cyl_y(CORD_X, MID_Z, BODY_REAR_Y + 11.0, BODY_REAR_Y + 12.6, 8.0),
        _cyl_y(CORD_X, MID_Z, BODY_REAR_Y + 15.0, BODY_REAR_Y + 16.5, 7.2),
    ]
    bushing = hex_nut.union(inner_barrel).union(boot_base).union(boot_tip)
    for r in ribs:
        bushing = bushing.union(r)
    return bushing


def build_cord_stub_and_plug() -> tuple[cq.Workplane, cq.Workplane]:
    """
    Suppressible heavy-duty 14 AWG SJT power cord routing stub + molded NEMA 5-15P plug.
    Exits Y = +116.0 mm and curves gracefully inward (-X) using pure analytic cylinder +
    90-deg toroidal elbow (R = 38 mm) + cylinder so STEP AP214 export stays 100% analytic.
    Returns (black_jacket_and_plug_body, brass_plug_prongs).
    """
    y_start = BODY_REAR_Y + STRAIN_RELIEF_LEN  # +116.0 mm
    y_bend = y_start + 12.0                    # +128.0 mm
    bend_r = 38.0
    r_cord = CORD_OD / 2.0

    # 1. Straight exit section from strain relief (Y: 116.0 -> 128.0)
    seg1 = _cyl_y(CORD_X, MID_Z, y_start, y_bend, r_cord)

    # 2. Exact analytic 90-deg toroidal elbow around pivot (CORD_X - bend_r, y_bend)
    # Build in local XZ plane with circle at X = +bend_r, revolve +90 deg around Z axis,
    # then translate pivot to (CORD_X - bend_r, y_bend, MID_Z).
    elbow = (
        cq.Workplane("XZ")
        .moveTo(bend_r, 0.0)
        .circle(r_cord)
        .revolve(90.0, (0.0, 0.0), (0.0, 1.0))
        .translate((CORD_X - bend_r, y_bend, MID_Z))
    )

    # 3. Straight horizontal run toward -X (X: 160.0 -> 128.0 at Y = 166.0)
    x_elbow_end = CORD_X - bend_r              # +160.0 mm
    px = x_elbow_end - 32.0                    # +128.0 mm
    py = y_bend + bend_r                       # +166.0 mm
    seg2 = (
        cq.Workplane("YZ")
        .circle(r_cord)
        .extrude(-(x_elbow_end - px))
        .translate((x_elbow_end, py, MID_Z))
    )

    # 4. Molded NEMA 5-15P plug body attached at (px, py) pointing toward -X
    plug_neck = (
        cq.Workplane("YZ")
        .circle(7.8)
        .extrude(-14.0)
        .translate((px, py, MID_Z))
    )
    plug_body = (
        _box(px - 42.0, px - 14.0, py - 14.0, py + 14.0, MID_Z - 14.0, MID_Z + 14.0)
        .edges("|X")
        .fillet(4.0)
    )
    cord_and_plug = seg1.union(elbow).union(seg2).union(plug_neck).union(plug_body)

    # 5. Brass NEMA 5-15P prongs extending from X = px - 42.0 toward -X
    x_face = px - 42.0
    # Neutral blade (7.9 mm tall, 1.5 mm thick, 17.5 mm long)
    blade_n = _box(x_face - 17.5, x_face, py - 7.1, py - 5.6, MID_Z - 3.95, MID_Z + 3.95)
    # Hot blade (6.35 mm tall, 1.5 mm thick, 17.5 mm long)
    blade_h = _box(x_face - 17.5, x_face, py + 5.6, py + 7.1, MID_Z - 3.18, MID_Z + 3.18)
    # Ground pin (Ø4.8 mm round pin, 20.5 mm long, offset in Z)
    pin_g = (
        cq.Workplane("YZ")
        .circle(2.4)
        .extrude(-20.5)
        .translate((x_face, py, MID_Z - 8.5))
    )
    prongs = blade_n.union(blade_h).union(pin_g)

    return cord_and_plug, prongs


# ---------------------------------------------------------------------------
# Master Assembly Builder & STEP AP214 Exporter
# ---------------------------------------------------------------------------
def build_pdu_assembly() -> tuple[cq.Assembly, dict[str, cq.Workplane]]:
    """Build complete multi-body colored CadQuery Assembly + parts dictionary."""
    front_face = build_front_face_and_ears()
    lower_body = build_lower_chassis_body()
    top_cover = build_top_cover()
    fasteners = build_chassis_fasteners()

    sw_bezel, sw_rocker = build_breaker_switch_assembly()
    led_bezels, led_surge, led_ground = build_front_leds()

    outlets, busbars, surge_pcb, movs = build_nema_outlets_and_internals()
    bushing = build_strain_relief_bushing()
    cord_plug, plug_prongs = build_cord_stub_and_plug()

    # Colors (AP214 RGB 0..1)
    c_steel_blk = cq.Color(0.11, 0.12, 0.13, 1.0)
    c_cover_blk = cq.Color(0.14, 0.15, 0.17, 1.0)
    c_screw_blk = cq.Color(0.24, 0.25, 0.27, 1.0)
    c_plastic_blk = cq.Color(0.08, 0.08, 0.09, 1.0)
    c_red_rocker = cq.Color(0.84, 0.11, 0.13, 1.0)
    c_led_amber = cq.Color(0.95, 0.48, 0.08, 1.0)
    c_led_green = cq.Color(0.10, 0.80, 0.24, 1.0)
    c_copper = cq.Color(0.80, 0.50, 0.22, 1.0)
    c_pcb_green = cq.Color(0.10, 0.42, 0.18, 1.0)
    c_mov_blue = cq.Color(0.14, 0.36, 0.78, 1.0)
    c_cord_blk = cq.Color(0.07, 0.07, 0.08, 1.0)
    c_brass = cq.Color(0.82, 0.72, 0.36, 1.0)

    assy = cq.Assembly(name="STARTECH_RKPW081915_1U_PDU_ASSY")

    # 1. Steel Chassis Enclosure
    sub_chassis = cq.Assembly(name="CHASSIS_ENCLOSURE_1U")
    sub_chassis.add(front_face, name="FRONT_PANEL_AND_19IN_EARS", color=c_steel_blk)
    sub_chassis.add(lower_body, name="LOWER_STEEL_HOUSING", color=c_steel_blk)
    sub_chassis.add(top_cover, name="TOP_STEEL_COVER", color=c_cover_blk)
    sub_chassis.add(fasteners, name="CHASSIS_M3_FASTENERS_10X", color=c_screw_blk)
    assy.add(sub_chassis)

    # 2. Front Controls & Status Indicators
    sub_front = cq.Assembly(name="FRONT_CONTROLS_AND_LEDS")
    sub_front.add(sw_bezel, name="BREAKER_SWITCH_BEZEL_15A", color=c_plastic_blk)
    sub_front.add(sw_rocker, name="BREAKER_ROCKER_RED", color=c_red_rocker)
    sub_front.add(led_bezels, name="LED_BEZELS_2X", color=c_plastic_blk)
    sub_front.add(led_surge, name="LED_SURGE_AMBER", color=c_led_amber)
    sub_front.add(led_ground, name="LED_GROUND_GREEN", color=c_led_green)
    assy.add(sub_front)

    # 3. Rear 8x NEMA 5-15R Outlets & Fixed Strain-Relief Bushing
    sub_rear = cq.Assembly(name="REAR_OUTLETS_AND_STRAIN_RELIEF")
    sub_rear.add(outlets, name="NEMA_5_15R_OUTLETS_8X", color=c_plastic_blk)
    sub_rear.add(bushing, name="CORD_STRAIN_RELIEF_BUSHING", color=c_plastic_blk)
    assy.add(sub_rear)

    # 4. Internal Electrical & 1800J Surge Protection Assembly
    sub_int = cq.Assembly(name="INTERNAL_BUSBARS_AND_SURGE_PCB")
    sub_int.add(busbars, name="POWER_DISTRIBUTION_BUSBARS_3X", color=c_copper)
    sub_int.add(surge_pcb, name="SURGE_PROTECTION_PCB_1800J", color=c_pcb_green)
    sub_int.add(movs, name="MOV_VARISTORS_AND_EMI_CAP", color=c_mov_blue)
    assy.add(sub_int)

    # 5. Suppressible 6ft Input Cord Routing Stub & NEMA 5-15P Plug
    sub_cord = cq.Assembly(name="POWER_CORD_STUB_SUPPRESSIBLE")
    sub_cord.add(cord_plug, name="SJT_14AWG_CORD_STUB_AND_PLUG", color=c_cord_blk)
    sub_cord.add(plug_prongs, name="NEMA_5_15P_BRASS_PRONGS", color=c_brass)
    assy.add(sub_cord)

    parts = {
        "front_face": front_face,
        "lower_body": lower_body,
        "top_cover": top_cover,
        "fasteners": fasteners,
        "sw_bezel": sw_bezel,
        "sw_rocker": sw_rocker,
        "led_bezels": led_bezels,
        "led_surge": led_surge,
        "led_ground": led_ground,
        "outlets": outlets,
        "bushing": bushing,
        "busbars": busbars,
        "surge_pcb": surge_pcb,
        "movs": movs,
        "cord_plug": cord_plug,
        "plug_prongs": plug_prongs,
    }
    return assy, parts


def main() -> None:
    root = Path(__file__).resolve().parent
    cad_dir = root / "cad"
    cad_dir.mkdir(parents=True, exist_ok=True)

    step_path = cad_dir / "StarTech_RKPW081915_1U_PDU_AP214.step"
    print("Building StarTech.com RKPW081915 8-Outlet 1U PDU parametric CAD model...")
    assy, _ = build_pdu_assembly()
    assy.save(str(step_path), exportType="STEP")
    print(f"Exported STEP AP214: {step_path} ({step_path.stat().st_size / 1024.0:.1f} KB)")


if __name__ == "__main__":
    main()
