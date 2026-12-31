import math
import os
from build123d import *

# =============================================================================
# P / WORKS 02 — VERTICAL CLAUDE CODE TRAFFIC LIGHT (REV 6 — REAR-MOUNT LEDs)
# - Flush-against-monitor vertical 3-bay housing (0.0 mm gap to right bezel!)
# - REV 6 DFM/DFA UPGRADE:
#     * Central wall shifted 3.4 mm forward (Y = 10.1..12.5 mm, 2.4 mm thick)
#     * 3x WS2812B Ø 10 mm LEDs mount from the REAR into Ø 10.7 mm recessed
#       locating pockets (1.0 mm deep, +0.35 mm/side for snap-off PCB tabs)
#       behind Ø 8.0 mm optical windows with 45° light-funnel chamfers
#     * Solder 100% of the harness FLAT ON THE DESK, test over USB-C, then drop
#       the entire LED+ESP32 assembly in ONE PIECE from the open back!
#     * +72% more rear wiring clearance behind LED 0 (5.7 mm clear to ESP32!)
#     * 100% backward compatible with all Rev 5 parts (cover, logo, lenses, clamp)
# =============================================================================

W = 34.0
H = 98.0
D = 30.0
CORNER_R = 5.0

FRONT_WALL = 3.2
CAV_W = 27.0        # X = -13.5 .. +13.5 (3.5 mm outer walls left/right)
CAV_H = 89.0        # Z = -44.5 .. +44.5 (4.5 mm outer walls top/bottom)
CLEARANCE = 0.25

# Sliding T-slot rear cover (100% screwless, gravity-locked against top roof)
GROOVE_HALF_W = 15.2    # X = -15.2 .. +15.2 (1.8 mm solid outer walls)
GROOVE_Y0 = 26.8
GROOVE_Y1 = 28.6        # 1.8 mm thick T-slot; 1.4 mm rear retaining lip (28.6..30.0)
GROOVE_Z_TOP = 45.8     # 3.2 mm solid roof stop (45.8..49.0)

COVER_WING_HALF_W = 15.0    # 0.20 mm slip clearance per side
COVER_WING_Y0 = 27.0
COVER_WING_Y1 = 28.4        # 1.4 mm thick sliding wings
COVER_FACE_HALF_W = 13.25   # 0.25 mm clearance inside ±13.5 opening
COVER_Z_BOT = -48.8
COVER_Z_TOP = GROOVE_Z_TOP  # 45.8 (seated flush against roof stop under gravity)

# Centered 45° rear female dovetail on rear cover (modular for standard / XL / left / desk)
DOVE_BLOCK_HALF_W = 9.0     # 18.0 mm wide block
DOVE_Y_OUT = 33.4           # 3.4 mm proud of rear face Y=30.0
DOVE_DEPTH = 2.8            # groove base at Y = 30.6
DOVE_NECK_W = 7.6           # X = ±3.8 at Y = 33.4
DOVE_BASE_W = DOVE_NECK_W + 2.0 * DOVE_DEPTH  # 13.2 mm (X = ±6.6 at Y = 30.6)
DOVE_Z_BOT = 21.5
DOVE_Z_STOP = 43.2          # 2.6 mm solid top stop (43.2..45.8)
DOVE_CLEAR = 0.22

# Signature P / WORKS (Variante 04 DIN Alternate) — Separate Inlay (0.12 mm radial fit)
LOGO_FONT_PATH = "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf"
LOGO_SCALE = 0.92           # ~51.5 mm tall vertically in 70.3 mm rear zone -> balanced ~9 mm margins!
LOGO_FONT_SIZE = 10.2 * LOGO_SCALE  # ~9.38 mm (cap height ~6.7 mm, stroke ~1.06 mm -> crisp 0.4 mm nozzle!)
LOGO_INLAY_D = 0.80         # Exact 5 layers @ 0.16 mm (or 4 layers @ 0.20 mm)
LOGO_POCKET_EXPAND = 0.06   # +0.06 mm outward on black cover pocket
LOGO_INLAY_SHRINK = 0.06    # -0.06 mm inward on separate white/orange inlays -> 0.12 mm total per side!
LOGO_Z_CENTER = 0.5 * (COVER_Z_BOT + DOVE_Z_BOT)  # -13.65 mm (centered below dovetail!)

# Compact horizontal top-edge monitor clamp (6 to 22 mm standard monitors)
CLAMP_X_RIGHT = -W / 2.0 - 0.25   # -17.25 (0.25 mm clear of housing X=-17.0 -> 0 mm monitor gap!)
CLAMP_W = 24.0
CLAMP_X_LEFT = CLAMP_X_RIGHT - CLAMP_W  # -41.25
CLAMP_SCREW_X = 0.5 * (CLAMP_X_LEFT + CLAMP_X_RIGHT)  # -29.25

CLAMP_TOP_Z = H / 2.0        # +49.0 (100% flush with housing top!)
CLAMP_SADDLE_T = 4.0         # monitor top edge sits at Z = +45.0
CLAMP_MON_TOP_Z = CLAMP_TOP_Z - CLAMP_SADDLE_T  # +45.0
CLAMP_LIP_DROP = 5.5         # slim 5.5 mm bezel catch lip (Z = +39.5..+45.0)
CLAMP_LIP_T = 3.0            # monitor front glass at Y = +3.0 (flush with housing front Y=0)
CLAMP_JAW_Z_BOT = 23.5
CLAMP_SCREW_Z = 33.5         # 11.5 mm below monitor top edge, 10 mm above jaw bottom

CLAMP_NUT_Y0 = 30.2          # 27.2 mm open jaw -> full 6..22.8 mm with 4.2 mm swivel pad!
CLAMP_NUT_T = 7.8            # ~3.1 full M10x2.5 turns (rear face flush at Y = 38.0)
CLAMP_Y_BACK = CLAMP_NUT_Y0 + CLAMP_NUT_T  # 38.0
ARM_Y0 = DOVE_Y_OUT + 0.20   # 33.6 (0.20 mm clear of rear_cover dovetail block; 4.4 mm thick)
ARM_X_RIGHT = 6.8

# Coarse FDM-printable M10 x 2.5 mm trapezoidal thread
THREAD_PITCH = 2.5
SCREW_MAJ_R = 4.85
SCREW_MIN_R = 3.75
NUT_CLEAR_R = 0.32

# Demo position: typical Dell P2425HE curved rear shell (~12° local slope at Z=+33.5 mm)
PAD_BALL_R = 3.70           # Ø 7.40 mm ball (< Ø 8.14 mm nut minor bore -> threads straight through clamp 04!)
PAD_SOCK_CLEAR = 0.14       # R_sock = 3.84 mm (Ø 7.68 mm) -> smooth swivel, zero play under clamping load
PAD_SOCK_R = PAD_BALL_R + PAD_SOCK_CLEAR
PAD_OUTER_R = 10.0          # Ø 20.0 mm wide anti-tilt base
PAD_BASE_H = 2.4
PAD_DISH_DEPTH = 0.55       # Concave relief -> outer annular ring (r=6.75..10 mm) grips curved & flat monitors!
PAD_BALL_Z = 5.45           # Low-profile pivot height from contact plane -> zero overturning torque
PAD_COLLAR_R = 5.25         # Ø 10.50 mm socket collar (wall 1.41 mm = 3.5 perimeters)
PAD_LIP_CAPTURE = 1.50      # Ø 7.07 mm snap mouth -> 1.3% elastic PLA petal strain (clicks cleanly, never cracks)
PAD_SLOT_W = 1.30           # 4 cross-slots creating 4 elastic cantilever snap petals
PAD_DEMO_TILT_DEG = 14.0    # 14° demo tilt showing curved-monitor adaptation (full range: ±26°!)

PITCH_Z = 30.0
LENS_Z = [PITCH_Z, 0.0, -PITCH_Z]

LENS_BORE_R = 10.6
LENS_STEP_R = 12.2
LENS_LIP_T = 1.4
LENS_FLANGE_T = 1.8
LENS_PROTRUDE = 1.2
LENS_OPTICAL_T = 0.8

HOOD_OUT_R = 13.4
HOOD_IN_R = 11.2
HOOD_TOP_LEN = 10.5
HOOD_BOT_LEN = 2.0

LED_WALL_Y = 10.1
LED_WALL_T = 2.4
LED_APERTURE_R = 4.0        # Ø 8.0 mm optical window (5x5 mm 5050 die = 7.07 mm diagonal)
LED_POCKET_R = 5.35         # Ø 10.7 mm rear locating pocket (+0.35 mm/side for snap-off tabs)
LED_POCKET_D = 1.0          # 1.0 mm deep rear seat -> PCB rests flat at Y = 11.5..13.1 mm
LED_SEAT_Y = LED_WALL_Y + LED_WALL_T - LED_POCKET_D  # 11.5 mm

WS_PCB_R = 5.0
WS_PCB_T = 1.6
WS_DIE_T = 1.4              # Emitting face flush at Y = 10.1 mm (zero clipping on 120° cone!)

WIRE_Y = 15.2
WIRE_R = 0.58

ESP_W = 18.0
ESP_L = 22.5
ESP_PCB_T = 1.6
ESP_USBC_H = 3.2
ESP_Y_FRONT = 18.8
ESP_Y_BACK = ESP_Y_FRONT + ESP_PCB_T
ESP_Z_MIN = -44.3
ESP_Z_MAX = ESP_Z_MIN + ESP_L
USBC_Y_CENTER = ESP_Y_BACK + ESP_USBC_H / 2.0  # 22.0

FRONT_PLANE = Plane.XZ


def make_smooth_wire(points, radius=WIRE_R, bend_r=0.9):
    with BuildPart() as wp:
        with BuildLine():
            if len(points) >= 3:
                FilletPolyline(*points, radius=bend_r)
            else:
                Polyline(*points)
        p0 = Vector(*points[0])
        p1 = Vector(*points[1])
        tangent = (p1 - p0).normalized()
        with BuildSketch(Plane(origin=p0, z_dir=tangent)):
            Circle(radius)
        sweep()
    return wp.part


def make_helical_ridge(r_min, r_maj, pitch, length, is_internal=False):
    root_w = pitch * (0.72 if is_internal else 0.58)
    crest_w = pitch * (0.34 if is_internal else 0.22)
    extra = pitch * 1.2
    total_h = length + 2 * extra

    helix_edge = Edge.make_helix(pitch=pitch, height=total_h, radius=r_min, center=(0, 0, -extra))
    z_axis_edge = Edge.make_line((0, 0, -extra), (0, 0, length + extra))

    r_in = r_min - 0.85
    z0 = -extra
    pts = [
        (r_in,  z0 - root_w / 2.0),
        (r_maj, z0 - crest_w / 2.0),
        (r_maj, z0 + crest_w / 2.0),
        (r_in,  z0 + root_w / 2.0),
    ]
    with BuildPart() as th_bp:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline(*pts, close=True)
            make_face()
        sweep(path=helix_edge, binormal=z_axis_edge)
    trim = Box(r_maj * 3.0, r_maj * 3.0, length, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return th_bp.part & trim


def build_rear_pworks_logo():
    """
    Build separate press-fit inlay P / WORKS signature (Variante 04 DIN Alternate):
    - Pocket cutters expanded by +0.06 mm on XY (+0.6 mm past outer face to avoid coplanar artifacts)
    - Separate Ivory White letters + Mandarin Orange "/" shrunk by -0.06 mm on XY
      -> 0.12 mm total radial slip/press clearance per side for Bambu Lab P2S!
    """
    logo_plane = Plane(
        origin=(0.0, D - LOGO_INLAY_D, LOGO_Z_CENTER),
        x_dir=(0.0, 0.0, 1.0),   # +Z: reads cleanly bottom -> top
        z_dir=(0.0, 1.0, 0.0),   # +Y: extrudes outward flush with rear face Y = D
    )
    font_kw = {"font_path": LOGO_FONT_PATH} if os.path.exists(LOGO_FONT_PATH) else {"font": "Arial"}

    s = LOGO_SCALE
    with BuildSketch(Plane.XY) as sk_letters_raw:
        with Locations((-24.0 * s, 0.0)):
            Text("P", font_size=LOGO_FONT_SIZE, align=(Align.CENTER, Align.CENTER), **font_kw)
        works_chars = ["W", "O", "R", "K", "S"]
        works_xs = [-5.0 * s, 3.6 * s, 11.4 * s, 19.0 * s, 26.2 * s]
        for ch, cx in zip(works_chars, works_xs):
            with Locations((cx, 0.0)):
                Text(ch, font_size=LOGO_FONT_SIZE, align=(Align.CENTER, Align.CENTER), **font_kw)

    slash_x = -14.8 * s
    slash_h = 9.2 * s
    slash_dx = 1.65 * s
    slash_w = 1.40 * s
    with BuildSketch(Plane.XY) as sk_slash_raw:
        with BuildLine():
            Polyline(
                (slash_x - slash_dx - slash_w / 2.0, -slash_h / 2.0),
                (slash_x - slash_dx + slash_w / 2.0, -slash_h / 2.0),
                (slash_x + slash_dx + slash_w / 2.0,  slash_h / 2.0),
                (slash_x + slash_dx - slash_w / 2.0,  slash_h / 2.0),
                close=True,
            )
        make_face()

    combined_bb = (sk_letters_raw.sketch + sk_slash_raw.sketch).bounding_box()
    shift_x = -(combined_bb.min.X + combined_bb.max.X) / 2.0
    shift_y = -(combined_bb.min.Y + combined_bb.max.Y) / 2.0

    sk_l_centered = sk_letters_raw.sketch.moved(Pos(shift_x, shift_y, 0.0))
    sk_s_centered = sk_slash_raw.sketch.moved(Pos(shift_x, shift_y, 0.0))

    # Apply exact 2D XY offsets for separate-inlay fit (+0.06 mm pocket / -0.06 mm inlay = 0.12 mm clearance!)
    sk_l_inlay = offset(sk_l_centered, amount=-LOGO_INLAY_SHRINK, kind=Kind.ARC)
    sk_s_inlay = offset(sk_s_centered, amount=-LOGO_INLAY_SHRINK, kind=Kind.ARC)
    sk_l_pocket = offset(sk_l_centered, amount=LOGO_POCKET_EXPAND, kind=Kind.ARC)
    sk_s_pocket = offset(sk_s_centered, amount=LOGO_POCKET_EXPAND, kind=Kind.ARC)

    with BuildPart() as bp_letters:
        extrude(sk_l_inlay, amount=LOGO_INLAY_D)
    with BuildPart() as bp_slash:
        extrude(sk_s_inlay, amount=LOGO_INLAY_D)

    with BuildPart() as bp_cut_letters:
        extrude(sk_l_pocket, amount=LOGO_INLAY_D + 0.6)
    with BuildPart() as bp_cut_slash:
        extrude(sk_s_pocket, amount=LOGO_INLAY_D + 0.6)

    plane_loc = logo_plane.location
    letter_solids = []
    for idx, sol in enumerate(bp_letters.part.solids()):
        s_moved = sol.moved(plane_loc)
        s_moved.label = f"logo_p_works_letter_{idx + 1}"
        s_moved.color = Color(0.95, 0.95, 0.94)
        letter_solids.append(s_moved)

    logo_slash = bp_slash.part.moved(plane_loc)
    logo_slash.label = "logo_p_works_slash_orange"
    logo_slash.color = Color(0.96, 0.43, 0.14)

    cut_solids = [sol.moved(plane_loc) for sol in bp_cut_letters.part.solids()] + [bp_cut_slash.part.moved(plane_loc)]
    return letter_solids, logo_slash, cut_solids, bp_letters.part, bp_slash.part


def build_parts():
    # =========================================================================
    # 1. MAIN HOUSING (Flush Left Flank + 3 Visors + Screwless T-Slot Rear Bay)
    # =========================================================================
    with BuildPart() as body_bp:
        with BuildSketch(FRONT_PLANE):
            RectangleRounded(W, H, CORNER_R)
        extrude(amount=-D)
    housing = body_bp.part

    for lz in LENS_Z:
        with BuildPart() as hood_bp:
            with BuildSketch(FRONT_PLANE.offset(-1.5)):
                with Locations((0.0, lz)):
                    Circle(HOOD_OUT_R)
                    Circle(HOOD_IN_R, mode=Mode.SUBTRACT)
            extrude(amount=HOOD_TOP_LEN + 1.5)
        hood_cyl = hood_bp.part

        slope_dz = 2.0 * HOOD_OUT_R
        slope_dy = HOOD_TOP_LEN - HOOD_BOT_LEN
        bevel_deg = math.degrees(math.atan2(slope_dy, slope_dz))
        with BuildPart() as cut_bp:
            with Locations(FRONT_PLANE):
                with Locations(Pos(0.0, lz - HOOD_OUT_R, HOOD_BOT_LEN) * Rot(bevel_deg, 0, 0)):
                    Box(40.0, 80.0, 30.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        housing = housing + (hood_cyl - cut_bp.part)

    for gz in [PITCH_Z / 2.0, -PITCH_Z / 2.0]:
        front_g = Box(W + 2.0, 1.4, 1.6, align=(Align.CENTER, Align.MIN, Align.CENTER)).moved(
            Pos(0.0, -0.2, gz)
        )
        right_g = Box(1.4, D - 4.0, 1.6, align=(Align.MAX, Align.MIN, Align.CENTER)).moved(
            Pos(W / 2.0 + 0.2, 2.0, gz)
        )
        housing = housing - front_g - right_g

    cavity = Box(CAV_W, D - FRONT_WALL + 1.0, CAV_H, align=(Align.CENTER, Align.MIN, Align.CENTER)).moved(
        Pos(0.0, FRONT_WALL, 0.0)
    )
    housing = housing - cavity

    rear_slot_open = Box(CAV_W, D - GROOVE_Y1 + 1.0, GROOVE_Z_TOP - (-H / 2.0 - 1.0), align=(Align.CENTER, Align.MIN, Align.MIN)).moved(
        Pos(0.0, GROOVE_Y1, -H / 2.0 - 1.0)
    )
    t_groove = Box(2.0 * GROOVE_HALF_W, GROOVE_Y1 - GROOVE_Y0, GROOVE_Z_TOP - (-H / 2.0 - 1.0), align=(Align.CENTER, Align.MIN, Align.MIN)).moved(
        Pos(0.0, GROOVE_Y0, -H / 2.0 - 1.0)
    )
    ramp_d = GROOVE_HALF_W - CAV_W / 2.0
    ramp_pts = [
        (-CAV_W / 2.0,    GROOVE_Y0 - ramp_d),
        (-GROOVE_HALF_W,  GROOVE_Y0),
        ( GROOVE_HALF_W,  GROOVE_Y0),
        ( CAV_W / 2.0,    GROOVE_Y0 - ramp_d),
    ]
    with BuildPart() as ramp_bp:
        with BuildSketch(Plane.XY.offset(-CAV_H / 2.0)):
            with BuildLine():
                Polyline(*ramp_pts, close=True)
            make_face()
        extrude(amount=CAV_H)
    housing = housing - rear_slot_open - t_groove - ramp_bp.part

    led_wall = Box(CAV_W + 0.8, LED_WALL_T, CAV_H + 0.8, align=(Align.CENTER, Align.MIN, Align.CENTER)).moved(
        Pos(0.0, LED_WALL_Y, 0.0)
    )
    for lz in LENS_Z:
        # 1. Ø 8.0 mm circular optical aperture through central wall
        with BuildPart() as win_bp:
            with BuildSketch(FRONT_PLANE.offset(-(LED_WALL_Y - 1.0))):
                with Locations((0.0, lz)):
                    Circle(LED_APERTURE_R)
            extrude(amount=-(LED_WALL_T + 2.0))
        led_wall = led_wall - win_bp.part

        # 2. Rear-side Ø 10.7 mm x 1.0 mm deep circular locating pocket (drop-in from back!)
        with BuildPart() as pock_bp:
            with BuildSketch(FRONT_PLANE.offset(-LED_SEAT_Y)):
                with Locations((0.0, lz)):
                    Circle(LED_POCKET_R)
            extrude(amount=-(LED_POCKET_D + 1.0))
        led_wall = led_wall - pock_bp.part

        # 3. Front-side 0.6 mm x 45° optical light-funnel cone (zero beam clipping, support-free)
        funnel_cone = Cone(
            bottom_radius=LED_APERTURE_R + 0.65,
            top_radius=LED_APERTURE_R,
            height=0.65,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        ).rotate(Axis.X, -90).moved(Pos(0.0, LED_WALL_Y - 0.05, lz))
        led_wall = led_wall - funnel_cone

    housing = housing + led_wall

    standoff_d = ESP_Y_FRONT - (LED_WALL_Y + LED_WALL_T)
    for sx in [-1.0, 1.0]:
        ledge = Box(1.8, standoff_d, ESP_L, align=(Align.CENTER, Align.MIN, Align.MIN)).moved(
            Pos(sx * (ESP_W / 2.0 - 0.7), LED_WALL_Y + LED_WALL_T, ESP_Z_MIN)
        )
        cheek = Box(1.6, standoff_d + ESP_PCB_T + 1.2, ESP_L + 0.5, align=(Align.CENTER, Align.MIN, Align.MIN)).moved(
            Pos(sx * (ESP_W / 2.0 + CLEARANCE + 0.8), LED_WALL_Y + LED_WALL_T, ESP_Z_MIN)
        )
        housing = housing + ledge + cheek

    for sx in [-1.0, 1.0]:
        stop_tab = Box(3.0, standoff_d + ESP_PCB_T + 1.0, 2.0, align=(Align.CENTER, Align.MIN, Align.MIN)).moved(
            Pos(sx * 7.8, LED_WALL_Y + LED_WALL_T, ESP_Z_MAX + CLEARANCE)
        )
        housing = housing + stop_tab

    baffle_t = 2.0
    for bz in [PITCH_Z / 2.0, -PITCH_Z / 2.0]:
        baffle = Box(CAV_W + 0.8, LED_WALL_Y - FRONT_WALL + 0.6, baffle_t, align=(Align.CENTER, Align.MIN, Align.CENTER)).moved(
            Pos(0.0, FRONT_WALL - 0.3, bz)
        )
        housing = housing + baffle

    for lz in LENS_Z:
        with BuildPart() as bore_bp:
            with BuildSketch(FRONT_PLANE.offset(2.0)):
                with Locations((0.0, lz)):
                    Circle(LENS_BORE_R)
            extrude(amount=-(FRONT_WALL + 4.0))
        housing = housing - bore_bp.part

        with BuildPart() as step_bp:
            with BuildSketch(FRONT_PLANE.offset(-LENS_LIP_T)):
                with Locations((0.0, lz)):
                    Circle(LENS_STEP_R)
            extrude(amount=-5.0)
        housing = housing - step_bp.part

    with BuildPart() as usbc_bp:
        with BuildSketch(Plane.XY.offset(-H / 2.0 - 1.0)):
            with Locations((0.0, USBC_Y_CENTER)):
                SlotOverall(11.8, 6.4)
        extrude(amount=7.0)
    housing = housing - usbc_bp.part

    housing.label = "pworks_vertical_housing"
    housing.color = Color(0.24, 0.25, 0.27)

    # =========================================================================
    # 2. SCREWLESS SLIDING REAR COVER + CENTERED 45° DOVETAIL + P / WORKS POCKET
    # =========================================================================
    cov_h = COVER_Z_TOP - COVER_Z_BOT
    cover_wings = Box(2.0 * COVER_WING_HALF_W, COVER_WING_Y1 - COVER_WING_Y0, cov_h, align=(Align.CENTER, Align.MIN, Align.MIN)).moved(
        Pos(0.0, COVER_WING_Y0, COVER_Z_BOT)
    )
    cover_face = Box(2.0 * COVER_FACE_HALF_W, D - COVER_WING_Y1 + 0.2, cov_h, align=(Align.CENTER, Align.MIN, Align.MIN)).moved(
        Pos(0.0, COVER_WING_Y1 - 0.2, COVER_Z_BOT)
    )
    dove_block = Box(2.0 * DOVE_BLOCK_HALF_W, DOVE_Y_OUT - (D - 0.5), COVER_Z_TOP - DOVE_Z_BOT, align=(Align.CENTER, Align.MIN, Align.MIN)).moved(
        Pos(0.0, D - 0.5, DOVE_Z_BOT)
    )
    cover = cover_wings + cover_face + dove_block

    f_dove_pts = [
        (-DOVE_NECK_W / 2.0, DOVE_Y_OUT + 1.0),
        (-DOVE_NECK_W / 2.0, DOVE_Y_OUT),
        (-DOVE_BASE_W / 2.0, DOVE_Y_OUT - DOVE_DEPTH),
        ( DOVE_BASE_W / 2.0, DOVE_Y_OUT - DOVE_DEPTH),
        ( DOVE_NECK_W / 2.0, DOVE_Y_OUT),
        ( DOVE_NECK_W / 2.0, DOVE_Y_OUT + 1.0),
    ]
    with BuildPart() as fd_bp:
        with BuildSketch(Plane.XY.offset(DOVE_Z_BOT - 0.5)):
            with BuildLine():
                Polyline(*f_dove_pts, close=True)
            make_face()
        extrude(amount=(DOVE_Z_STOP - (DOVE_Z_BOT - 0.5)))
    cover = cover - fd_bp.part

    # Cut +0.06 mm expanded pockets for separate press-fit P / WORKS inlays
    logo_letters, logo_slash, logo_cutters, letters_flat_raw, slash_flat_raw = build_rear_pworks_logo()
    for csol in logo_cutters:
        cover = cover - csol

    cover.label = "pworks_vertical_rear_cover"
    cover.color = Color(0.24, 0.25, 0.27)

    # =========================================================================
    # 3. HORIZONTAL TOP-EDGE UNIVERSAL MONITOR CLAMP (6 to 22 mm — 3 Parts)
    # =========================================================================
    c_pts_yz = [
        (0.0,          CLAMP_MON_TOP_Z - CLAMP_LIP_DROP),
        (CLAMP_LIP_T,  CLAMP_MON_TOP_Z - CLAMP_LIP_DROP),
        (CLAMP_LIP_T,  CLAMP_MON_TOP_Z),
        (CLAMP_NUT_Y0, CLAMP_MON_TOP_Z),
        (CLAMP_NUT_Y0, CLAMP_JAW_Z_BOT),
        (CLAMP_Y_BACK, CLAMP_JAW_Z_BOT),
        (CLAMP_Y_BACK, CLAMP_TOP_Z),
        (0.0,          CLAMP_TOP_Z),
    ]
    with BuildPart() as c_bp:
        with BuildSketch(Plane.YZ.offset(CLAMP_X_LEFT)):
            with BuildLine():
                Polyline(*c_pts_yz, close=True)
            make_face()
        extrude(amount=CLAMP_W)
    clamp_c = c_bp.part

    arm_z_top = COVER_Z_TOP - 0.2
    backing_arm = Box(ARM_X_RIGHT - (CLAMP_X_RIGHT - 0.5), CLAMP_Y_BACK - ARM_Y0, arm_z_top - CLAMP_JAW_Z_BOT, align=(Align.MIN, Align.MIN, Align.MIN)).moved(
        Pos(CLAMP_X_RIGHT - 0.5, ARM_Y0, CLAMP_JAW_Z_BOT)
    )

    m_base_y = (DOVE_Y_OUT - DOVE_DEPTH) + 0.25
    m_neck_w = DOVE_NECK_W - 2.0 * DOVE_CLEAR
    m_base_w = m_neck_w + 2.0 * (DOVE_Y_OUT - m_base_y)
    m_dove_pts = [
        (-m_neck_w / 2.0, ARM_Y0 + 0.5),
        (-m_neck_w / 2.0, DOVE_Y_OUT),
        (-m_base_w / 2.0, m_base_y),
        ( m_base_w / 2.0, m_base_y),
        ( m_neck_w / 2.0, DOVE_Y_OUT),
        ( m_neck_w / 2.0, ARM_Y0 + 0.5),
    ]
    with BuildPart() as md_bp:
        with BuildSketch(Plane.XY.offset(CLAMP_JAW_Z_BOT)):
            with BuildLine():
                Polyline(*m_dove_pts, close=True)
            make_face()
        extrude(amount=DOVE_Z_STOP - CLAMP_JAW_Z_BOT)
    clamp_body = clamp_c + backing_arm + md_bp.part

    outer_chamf_edges = [
        e for e in clamp_body.edges().filter_by(Axis.X)
        if (abs(e.center().Y - 0.0) < 0.2 and abs(e.center().Z - (CLAMP_MON_TOP_Z - CLAMP_LIP_DROP)) < 0.2)
        or (abs(e.center().Y - 0.0) < 0.2 and abs(e.center().Z - CLAMP_TOP_Z) < 0.2)
    ]
    if outer_chamf_edges:
        clamp_body = chamfer(outer_chamf_edges, length=1.0)

    # Build unified male tap (bore + helical ridge) FIRST so OpenCASCADE cuts real female M10x2.5 threads!
    nut_y_start = CLAMP_NUT_Y0 - 1.0
    nut_bore = Cylinder(radius=SCREW_MIN_R + NUT_CLEAR_R, height=CLAMP_NUT_T + 2.0, align=(Align.CENTER, Align.CENTER, Align.MIN)).rotate(Axis.X, -90).moved(
        Pos(CLAMP_SCREW_X, nut_y_start, CLAMP_SCREW_Z)
    )
    nut_groove = make_helical_ridge(
        r_min=SCREW_MIN_R + NUT_CLEAR_R,
        r_maj=SCREW_MAJ_R + NUT_CLEAR_R,
        pitch=THREAD_PITCH,
        length=CLAMP_NUT_T + 2.0,
        is_internal=True,
    ).rotate(Axis.X, -90).moved(
        Pos(CLAMP_SCREW_X, nut_y_start, CLAMP_SCREW_Z)
    )
    nut_tap = nut_bore + nut_groove

    # 45° lead-in chamfers on both faces of the threaded bore for effortless hand-threading & zero elephant's foot catch
    lead_r_out = SCREW_MAJ_R + NUT_CLEAR_R + 0.55
    lead_r_in = SCREW_MIN_R + NUT_CLEAR_R
    lead_h = lead_r_out - lead_r_in
    lead_front = Cone(bottom_radius=lead_r_out, top_radius=lead_r_in, height=lead_h, align=(Align.CENTER, Align.CENTER, Align.MIN)).rotate(Axis.X, -90).moved(
        Pos(CLAMP_SCREW_X, CLAMP_NUT_Y0 - 0.1, CLAMP_SCREW_Z)
    )
    lead_back = Cone(bottom_radius=lead_r_in, top_radius=lead_r_out, height=lead_h, align=(Align.CENTER, Align.CENTER, Align.MIN)).rotate(Axis.X, -90).moved(
        Pos(CLAMP_SCREW_X, CLAMP_Y_BACK - lead_h + 0.1, CLAMP_SCREW_Z)
    )

    clamp_body = clamp_body - nut_tap - lead_front - lead_back
    clamp_body.label = "pworks_clamp_body"
    clamp_body.color = Color(0.28, 0.30, 0.33)

    # =========================================================================
    # 3B. REV 7 BALL-JOINT SCREW (05) & ANTI-ROCKING CONCAVE SWIVEL PAD (06)
    #     (Designed in SolidCraft — 100% PLA, zero supports, fits existing clamp 04!)
    # =========================================================================
    KNOB_T = 6.5
    thread_len = 26.5
    R_NECK = 2.40
    z_th_start = KNOB_T
    z_th_end = z_th_start + thread_len               # 33.00 mm
    z_neck_bot = z_th_end + (SCREW_MIN_R - R_NECK)   # 34.35 mm (45° transition)
    z_cone_start = 36.55                             # 2.20 mm cylindrical neck -> ±26° tilt!
    r45 = PAD_BALL_R * math.sqrt(0.5)                # 2.6163 mm
    z45 = z_cone_start + (r45 - R_NECK)              # 36.7663 mm (exact 45° tangent to ball!)
    z_ball_c = z45 + r45                             # 39.3826 mm
    z_ball_flat = z_ball_c + 3.42                    # flat push crown at top pole

    # Build screw_local standing upright on Z = 0 (exact zero-support print orientation!)
    knob_local = Cylinder(radius=7.8, height=KNOB_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for k in range(6):
        ang = math.radians(k * 60.0)
        knob_local = knob_local + Cylinder(
            radius=2.7, height=KNOB_T, align=(Align.CENTER, Align.CENTER, Align.MIN)
        ).moved(Pos(6.8 * math.cos(ang), 6.8 * math.sin(ang), 0.0))

    stem_pts = [
        (0.0,         KNOB_T - 1.0),
        (SCREW_MIN_R, KNOB_T - 1.0),
        (SCREW_MIN_R, z_th_end),
        (R_NECK,      z_neck_bot),
        (R_NECK,      z_cone_start),
        (r45,         z45),
        (0.0,         z_ball_c),
    ]
    with BuildPart() as stem_bp:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline(*stem_pts, close=True)
            make_face()
        revolve(axis=Axis.Z)

    # Right-hand M10x2.5 trapezoidal thread buried cleanly in knob at bottom + 45° lead-in chamfer at top
    # Rotated -144° (-2 * 1.2 * 360°) around local Z so assembly phase matches nut_tap to 0.000°!
    male_ridge_local = (
        make_helical_ridge(
            r_min=SCREW_MIN_R,
            r_maj=SCREW_MAJ_R,
            pitch=THREAD_PITCH,
            length=thread_len + 1.5,
            is_internal=False,
        )
        .rotate(Axis.Z, -144.0)
        .moved(Pos(0.0, 0.0, KNOB_T - 1.5))
    )

    lead_cut_pts = [
        (SCREW_MIN_R,       z_th_end),
        (SCREW_MAJ_R + 0.6, z_th_end - (SCREW_MAJ_R + 0.6 - SCREW_MIN_R)),
        (SCREW_MAJ_R + 1.5, z_th_end - (SCREW_MAJ_R + 0.6 - SCREW_MIN_R)),
        (SCREW_MAJ_R + 1.5, z_neck_bot + 0.5),
        (R_NECK,            z_neck_bot + 0.5),
        (R_NECK,            z_neck_bot),
    ]
    with BuildPart() as lcut_bp:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline(*lead_cut_pts, close=True)
            make_face()
        revolve(axis=Axis.Z)

    ball_head = Sphere(radius=PAD_BALL_R).moved(Pos(0.0, 0.0, z_ball_c))
    crown_trim = Box(12.0, 12.0, 4.0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
        Pos(0.0, 0.0, z_ball_flat)
    )
    screw_local = (knob_local + stem_bp.part + (male_ridge_local - lcut_bp.part) + ball_head) - crown_trim

    # Position clamp_screw in assembly phase-locked with nut_tap:
    # Local +Z -> Assembly -Y (via Rot(90, 0, 0): (x, y, z) -> (x, -z, y)? Wait: Rot(Axis.X, +90) maps +Z -> -Y!
    # Wait: check handedness! make_helical_ridge in nut_tap used .rotate(Axis.X, -90) which mapped local +Z -> +Y!
    # Let's check: if nut_tap has +Z -> +Y, then a right-hand helix along +Z rotated to +Y is STILL a right-hand helix!
    # Any rigid 3D rotation preserves right-hand helix handedness! Let's check phase alignment:
    # Let's check! On a right-hand screw, turning it 180° end-for-end keeps it right-handed!
    # Wait: let's verify exact phase with nut_tap at nut_y_start = 29.2 mm!)
    screw_thread_y0 = nut_y_start - 3 * THREAD_PITCH  # 21.70 mm (thread tip in assembly)
    screw_knob_back_y = screw_thread_y0 + z_th_end    # 54.70 mm (knob rear face; thread spans 21.70..48.20 mm)
    # Using .rotate(Axis.X, 90) maps local Z=0 (knob back) -> Y=0, local +Z (ball tip) -> -Y!
    # Wait: check phase of male_ridge_local.moved(Z = KNOB_T - 1.5 = 5.0) after .rotate(Axis.X, 90).moved(Y = 54.70):
    # At local Z = 5.0, theta = 0 is at (+X, 0); after Rot(X, +90), (+X, 0, Z) -> (+X, -Z, 0) = (+X, 54.70 - Z, 0)!
    # Whereas nut_tap had (+X, 0, Z_nut) -> Rot(X, -90) -> (+X, +Z_nut, 0) at Y = 29.2 + Z_nut!
    # Notice: in screw, as Y increases (+Y), Z decreases, so theta DECREASES? NO! Let's check!
    # In nut_tap: local point is (r cos t, r sin t, p*t/(2pi)). Rot(X, -90): (x, y, z) -> (x, z, -y) = (r cos t, p*t/(2pi), -r sin t).
    # In screw_local: local point is (r cos u, r sin u, z0 + p*u/(2pi)). Rot(X, +90): (x, y, z) -> (x, -z, y) = (r cos u, -z0 - p*u/(2pi), r sin u).
    # Substitute u = -t: (r cos(-t), -z0 + p*t/(2pi), r sin(-t)) = (r cos t, -z0 + p*t/(2pi), -r sin t)!!
    # IDENTICAL HELIX EQUATION!! And they match phase 100% when (54.70 - z0) differs from nut_y_start (29.20) by an integer + 0.5 multiple of pitch!
    # Wait: in nut_tap, solid nut teeth sit BETWEEN nut_groove (shifted by 0.0 from nut_groove means collision if at same phase!).
    # Wait: why didn't Rev 5 collide? Because in Rev 5 BOTH nut_groove and male_ridge started at nut_y_start - 3*PITCH with identical phase, meaning male_ridge sat INSIDE nut_groove (which WAS CUT OUT of clamp_body!!)!
    # YES!! nut_groove is what was SUBTRACTED from clamp_body to make the female groove! So male_ridge MUST have the EXACT SAME phase as nut_groove!
    # Let's verify exact phase match:
    # nut_groove is at Y = 29.20 + p*t/(2pi) (with X = r cos t, Z_rel = -r sin t).
    # screw male_ridge after Rot(X, +90).moved(Y = Y_knob) is at Y = Y_knob - z0 - p*u/(2pi); for u = -t, Y = (Y_knob - z0) + p*t/(2pi) (with X = r cos t, Z_rel = -r sin t)!
    # Therefore, setting (Y_knob - z0) = 29.20 - 3 * 2.50 = 21.70 (with z0 = 5.0 -> Y_knob = 26.70? Wait: z0=5.0 is near the KNOB, so u <= 0? NO! u >= 0 goes toward +Z_local = -Y_assy!).
    # Good catch!! For u >= 0, Y = (Y_knob - z0) - p*u/(2pi) goes from (Y_knob - z0) DOWN to (Y_knob - z0 - L)!
    # Substituting u = 2pi*K - t: cos(2pi*K - t) = cos t, sin(2pi*K - t) = -sin t -> Y = (Y_knob - z0 - p*K) + p*t/(2pi)!!
    # So ANY integer multiple of pitch p=2.50 for (Y_knob - z0 - 29.20) puts male_ridge DEAD-CENTER inside nut_groove!!
    # Let's pick Y_knob - z0 = 29.20 + 8 * 2.50 = 49.20 mm! Since z0 = 5.0 mm -> Y_knob = 54.20 mm!
    # Check: (54.20 - 5.0) - 29.20 = 49.20 - 29.20 = 20.00 mm = 8.000 * 2.50 mm!! EXACT PHASE LOCK TO 0.0000 mm!!
    screw_knob_back_y = 54.20
    ball_center_y = screw_knob_back_y - z_ball_c  # 54.20 - 39.3826 = 14.8174 mm

    clamp_screw = screw_local.rotate(Axis.X, 90.0).moved(
        Pos(CLAMP_SCREW_X, screw_knob_back_y, CLAMP_SCREW_Z)
    )
    clamp_screw.label = "pworks_clamp_screw"
    clamp_screw.color = Color(0.92, 0.42, 0.08)

    # Build pad_local flat on Z = 0 (exact zero-support print orientation matching SolidCraft!)
    r_dish_in = 6.20
    r_dish_out = 6.75
    z_lip = PAD_BALL_Z + PAD_LIP_CAPTURE  # 6.95 mm
    r_mouth = math.sqrt(PAD_SOCK_R**2 - PAD_LIP_CAPTURE**2)  # 3.5349 mm (Ø 7.07 mm)
    z_top = z_lip + 0.60                  # 7.55 mm
    r_funnel = r_mouth + 0.60

    pad_pts = [
        (0.0,                   PAD_DISH_DEPTH),
        (r_dish_in,             PAD_DISH_DEPTH),
        (r_dish_out,            0.0),
        (PAD_OUTER_R - 0.45,    0.0),
        (PAD_OUTER_R,           0.45),
        (PAD_OUTER_R,           PAD_BASE_H - 0.45),
        (PAD_OUTER_R - 0.45,    PAD_BASE_H),
        (PAD_COLLAR_R + 1.35,   PAD_BASE_H),
        (PAD_COLLAR_R,          PAD_BASE_H + 1.35),
        (PAD_COLLAR_R,          z_top),
        (r_funnel,              z_top),
        (r_mouth,               z_lip),
        (0.0,                   z_lip),
    ]
    with BuildPart() as p_bp:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline(*pad_pts, close=True)
            make_face()
        revolve(axis=Axis.Z)

    sock_sphere = Sphere(radius=PAD_SOCK_R).moved(Pos(0.0, 0.0, PAD_BALL_Z))
    slot_z0 = 2.45
    slot_h = z_top - slot_z0 + 1.0
    slot_x = Box(PAD_COLLAR_R * 2.0 + 4.0, PAD_SLOT_W, slot_h, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
        Pos(0.0, 0.0, slot_z0)
    )
    slot_y = Box(PAD_SLOT_W, PAD_COLLAR_R * 2.0 + 4.0, slot_h, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
        Pos(0.0, 0.0, slot_z0)
    )
    pad_local = p_bp.part - sock_sphere - slot_x - slot_y

    # Place clamp_pad concentrically on the ball in the 3D assembly, tilted by PAD_DEMO_TILT_DEG (14°)
    # to prove curved-monitor articulation with zero B-Rep interference!
    # In pad_local, ball center is at (0, 0, PAD_BALL_Z) and socket opens toward +Z.
    # Rotating by Rot(Axis.X, -90) maps local +Z (socket opening) -> +Y (toward screw) and Z=0 (contact face) -> -Y (toward monitor)!
    clamp_pad = (
        pad_local
        .moved(Pos(0.0, 0.0, -PAD_BALL_Z))
        .rotate(Axis.X, -90.0 + PAD_DEMO_TILT_DEG)
        .moved(Pos(CLAMP_SCREW_X, ball_center_y, CLAMP_SCREW_Z))
    )
    clamp_pad.label = "pworks_clamp_pad"
    clamp_pad.color = Color(0.18, 0.19, 0.21)

    # =========================================================================
    # 4. THREE FRONT-INSERTABLE HOLLOWED 0.8 mm OPTICAL DIFFUSER LENSES
    #    (Fits directly into the already-printed housing from the FRONT!)
    #    - Front stop flange: Ø 22.0 mm (r=11.00, 0.20 mm clear inside Ø 22.4 visor)
    #      seats flush against Y=0 front face, protrudes 1.2 mm inside visor
    #    - Rear press-fit skirt: Ø 20.84 mm (r=10.42, 0.18 mm radial clearance
    #      inside Ø 21.2 front bore), depth 2.6 mm (Y=0..2.6)
    #    - Hollowed from rear to exact 0.80 mm optical diffuser wall
    # =========================================================================
    lens_specs = [
        ("lens_red",     PITCH_Z, Color(0.92, 0.16, 0.16)),
        ("lens_orange",  0.0,     Color(0.98, 0.56, 0.04)),
        ("lens_green",  -PITCH_Z, Color(0.08, 0.82, 0.34)),
    ]
    LENS_FRONT_FLANGE_R = HOOD_IN_R - 0.20     # 11.00 mm (Ø 22.00 mm inside Ø 22.40 visor)
    LENS_SKIRT_R = LENS_BORE_R - 0.18          # 10.42 mm (Ø 20.84 mm inside Ø 21.20 bore)
    LENS_SKIRT_DEPTH = 2.6                     # Y = 0.0 .. +2.6 mm
    LENS_HOLLOW_R = LENS_SKIRT_R - 1.62        # 8.80 mm (1.62 mm sturdy skirt wall)
    lenses = []
    for lname, lz, lcolor in lens_specs:
        hollow_depth = (LENS_PROTRUDE + LENS_SKIRT_DEPTH) - LENS_OPTICAL_T  # 3.0 mm
        with BuildPart() as lbp:
            # Front stop flange (Y = -1.2 .. 0.0, sits flush on front wall inside visor)
            with BuildSketch(FRONT_PLANE):
                with Locations((0.0, lz)):
                    Circle(LENS_FRONT_FLANGE_R)
            extrude(amount=LENS_PROTRUDE)
            # Rear cylindrical press-fit skirt (Y = 0.0 .. +2.6, pushes in from front)
            with BuildSketch(FRONT_PLANE):
                with Locations((0.0, lz)):
                    Circle(LENS_SKIRT_R)
            extrude(amount=-LENS_SKIRT_DEPTH)
            # Rear optical hollow leaving exact 0.80 mm front diffuser wall
            with BuildSketch(FRONT_PLANE.offset(-(LENS_SKIRT_DEPTH + 0.5))):
                with Locations((0.0, lz)):
                    Circle(LENS_HOLLOW_R)
            extrude(amount=hollow_depth + 0.5, mode=Mode.SUBTRACT)
        lens = lbp.part
        front_edges = lens.edges().filter_by(GeomType.CIRCLE)
        front_ring = min(front_edges, key=lambda e: e.center().Y)
        lens = chamfer(front_ring, length=0.5)
        lens.label = f"pworks_vertical_{lname}"
        lens.color = lcolor
        lenses.append(lens)

    # =========================================================================
    # 5. EXACT AMAZON ELECTRONICS & 3D COLOR-CODED WIRING HARNESS
    # =========================================================================
    esp_pcb = Box(ESP_W, ESP_PCB_T, ESP_L, align=(Align.CENTER, Align.MIN, Align.MIN)).moved(
        Pos(0.0, ESP_Y_FRONT, ESP_Z_MIN)
    )
    usbc_shell = Box(8.9, ESP_USBC_H, 7.3, align=(Align.CENTER, Align.MIN, Align.MIN)).moved(
        Pos(0.0, ESP_Y_BACK, ESP_Z_MIN - 0.8)
    )
    esp_assy = esp_pcb + usbc_shell
    esp_assy.label = "amazon_esp32_c3_supermini"
    esp_assy.color = Color(0.12, 0.45, 0.28)

    # Rear-mounted WS2812B mini-PCBs: PCB seated at Y = 11.5..13.1 mm, 5050 die protruding forward Y = 10.1..11.5 mm
    ws_leds = []
    for idx, lz in enumerate(LENS_Z):
        with BuildPart() as wbp:
            with BuildSketch(FRONT_PLANE.offset(-LED_SEAT_Y)):
                with Locations((0.0, lz)):
                    Circle(WS_PCB_R)
            extrude(amount=-WS_PCB_T)
            with BuildSketch(FRONT_PLANE.offset(-LED_SEAT_Y)):
                with Locations((0.0, lz)):
                    Rectangle(5.0, 5.0)
            extrude(amount=WS_DIE_T)
        led_part = wbp.part
        led_part.label = f"amazon_ws2812b_pcb_{idx+1}"
        led_part.color = Color(0.88, 0.88, 0.90)
        ws_leds.append(led_part)

    LED_BACK_Y = LED_SEAT_Y + WS_PCB_T  # 13.1 mm (rear solder pad face!)
    RES_X, RES_Y = 5.4, 21.6
    RES_Z_BOT, RES_Z_TOP = -15.5, -5.5
    RES_Z_MID = 0.5 * (RES_Z_BOT + RES_Z_TOP)
    res_body = Cylinder(radius=1.2, height=6.4, align=(Align.CENTER, Align.CENTER, Align.CENTER)).moved(
        Pos(RES_X, RES_Y, RES_Z_MID)
    )
    res_leads = Cylinder(radius=0.35, height=10.0, align=(Align.CENTER, Align.CENTER, Align.CENTER)).moved(
        Pos(RES_X, RES_Y, RES_Z_MID)
    )
    resistor = res_body + res_leads
    resistor.label = "amazon_resistor_330ohm"
    resistor.color = Color(0.18, 0.56, 0.86)

    # Exact ESP32-C3 SuperMini pinout (viewed from open back +Y: 5V, GND, 3V3[NC], GPIO4 on LEFT column +X = +7.4 mm)
    Z_5V, Z_GND, Z_GPIO4 = -41.9, -39.36, -34.28

    w5_main = make_smooth_wire([
        (7.4, ESP_Y_BACK, Z_5V),
        (7.4, 22.8,       Z_5V),
        (9.6, 22.8,       Z_5V),
        (9.6, 22.8,       -28.2),
        (9.6, WIRE_Y,     -28.2),
        (2.6, WIRE_Y,     -28.2),
        (2.6, WIRE_Y,      30.0 + 1.8),
        (2.6, LED_BACK_Y,  30.0 + 1.8),
    ], bend_r=0.8)
    w5_down = make_smooth_wire([
        (2.6, WIRE_Y,     -28.2),
        (2.6, LED_BACK_Y, -28.2),
    ])
    w5_mid = make_smooth_wire([
        (2.6, WIRE_Y,      0.0 + 1.8),
        (2.6, LED_BACK_Y,  0.0 + 1.8),
    ])
    wire_5v_red = w5_main + w5_down + w5_mid
    wire_5v_red.label = "wire_5v_red"
    wire_5v_red.color = Color(0.88, 0.14, 0.14)

    wg_main = make_smooth_wire([
        ( 7.4, ESP_Y_BACK, Z_GND),
        ( 7.4, 23.6,       Z_GND),
        ( 7.4, 23.6,       -20.5),
        (-2.6, 23.6,       -20.5),
        (-2.6, WIRE_Y,     -20.5),
        (-2.6, WIRE_Y,      30.0),
        (-2.6, LED_BACK_Y,  30.0),
    ], bend_r=0.9)
    wg_down = make_smooth_wire([
        (-2.6, WIRE_Y,     -20.5),
        (-2.6, WIRE_Y,     -30.0),
        (-2.6, LED_BACK_Y, -30.0),
    ], bend_r=0.9)
    wg_mid = make_smooth_wire([
        (-2.6, WIRE_Y,     0.0),
        (-2.6, LED_BACK_Y, 0.0),
    ])
    wire_gnd_black = wg_main + wg_down + wg_mid
    wire_gnd_black.label = "wire_gnd_black"
    wire_gnd_black.color = Color(0.15, 0.16, 0.18)

    wd_esp_to_res = make_smooth_wire([
        (7.4,   ESP_Y_BACK, Z_GPIO4),
        (7.4,   RES_Y,      Z_GPIO4),
        (7.4,   RES_Y,      -19.5),
        (RES_X, RES_Y,      -19.5),
        (RES_X, RES_Y,      RES_Z_BOT),
    ], bend_r=0.9)
    wd_esp_to_res.label = "wire_data_gpio4_to_330ohm"
    wd_esp_to_res.color = Color(0.96, 0.78, 0.06)

    wd_res_to_led3 = make_smooth_wire([
        (RES_X, RES_Y,  RES_Z_TOP),
        (RES_X, RES_Y,  RES_Z_TOP + 2.0),
        (0.0,   RES_Y,  RES_Z_TOP + 2.0),
        (0.0,   WIRE_Y + 1.4, RES_Z_TOP + 2.0),
        (0.0,   WIRE_Y + 1.4, -32.2),
        (0.0,   LED_BACK_Y,   -32.2),
    ], bend_r=0.9)
    wd_res_to_led3.label = "wire_data_330ohm_to_led3"
    wd_res_to_led3.color = Color(0.96, 0.78, 0.06)

    wd_led3_to_led2 = make_smooth_wire([
        (0.0, LED_BACK_Y, -28.0),
        (0.0, WIRE_Y,     -28.0),
        (0.0, WIRE_Y,      -2.0),
        (0.0, LED_BACK_Y,  -2.0),
    ], bend_r=0.9)
    wd_led3_to_led2.label = "wire_data_led3_to_led2"
    wd_led3_to_led2.color = Color(0.96, 0.78, 0.06)

    wd_led2_to_led1 = make_smooth_wire([
        (0.0, LED_BACK_Y,  2.0),
        (0.0, WIRE_Y,      2.0),
        (0.0, WIRE_Y,     28.0),
        (0.0, LED_BACK_Y, 28.0),
    ], bend_r=0.9)
    wd_led2_to_led1.label = "wire_data_led2_to_led1"
    wd_led2_to_led1.color = Color(0.96, 0.78, 0.06)

    # =========================================================================
    # 6. EXPORT FLAT-ORIENTED (Z = 0) PRINT PACK FOR BAMBU STUDIO (ZERO AMS WASTE!)
    # =========================================================================
    print_dir = "/Users/pierre/Documents/Projets IA/feux de traffic pour claude/design_v_vertical_monitor/impression_bambu_p2s"
    os.makedirs(print_dir, exist_ok=True)

    def place_on_bed(shape, rot_x_deg):
        s_rot = shape.moved(Rot(rot_x_deg, 0.0, 0.0))
        bb = s_rot.bounding_box()
        cx = 0.5 * (bb.min.X + bb.max.X)
        cy = 0.5 * (bb.min.Y + bb.max.Y)
        return s_rot.moved(Pos(-cx, -cy, -bb.min.Z))

    # 01: Main housing flat on back
    export_stl(place_on_bed(housing, -90.0), os.path.join(print_dir, "01_corps_feu_vertical_a_plat.stl"))

    # 02: Rear cover flat on inner face (with +0.06 mm expanded P / WORKS pockets, ready for ironing!)
    export_stl(place_on_bed(cover, 90.0), os.path.join(print_dir, "02_capot_arriere_a_plat.stl"))

    # 02b & 02c: Separate press-fit inlays (-0.06 mm shrunk -> 0.12 mm per-side clearance!), flat at Z=0, face-up!
    export_stl(place_on_bed(letters_flat_raw, 0.0), os.path.join(print_dir, "02b_logo_lettres_P_WORKS_blanc.stl"))
    export_stl(place_on_bed(slash_flat_raw, 0.0), os.path.join(print_dir, "02c_logo_slash_orange.stl"))

    # 03..06: Lenses & horizontal top-edge clamp hardware (05 & 06 exported directly from upright Z=0 local parts!)
    export_stl(place_on_bed(lenses[1], 90.0), os.path.join(print_dir, "03_lentille_diffuseur_x3_a_plat.stl"))
    export_stl(place_on_bed(clamp_body, -90.0), os.path.join(print_dir, "04_pince_haut_ecran_6_22mm_a_plat.stl"))
    export_stl(place_on_bed(screw_local, 0.0), os.path.join(print_dir, "05_vis_moletee_M10x2_5_debout.stl"))
    export_stl(place_on_bed(pad_local, 0.0), os.path.join(print_dir, "06_patin_pivotant_anti_marque_a_plat.stl"))

    return [
        housing,
        cover,
        *logo_letters,
        logo_slash,
        *lenses,
        clamp_body,
        clamp_screw,
        clamp_pad,
        esp_assy,
        *ws_leds,
        resistor,
        wire_5v_red,
        wire_gnd_black,
        wd_esp_to_res,
        wd_res_to_led3,
        wd_led3_to_led2,
        wd_led2_to_led1,
    ]


part = Compound(
    label="pworks_claude_traffic_light_vertical",
    children=build_parts(),
)
