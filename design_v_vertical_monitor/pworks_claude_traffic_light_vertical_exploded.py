from build123d import *
import pworks_claude_traffic_light_vertical as base

# =============================================================================
# P / WORKS 02 — REV 5 EXPLODED VIEW (SEPARATE PRESS-FIT P / WORKS INLAY)
# =============================================================================

parts = base.build_parts()

exploded = []
for p in parts:
    lbl = p.label or ""
    if "lens_" in lbl:
        exploded.append(p.moved(Pos(0.0, -24.0, 0.0)))
    elif lbl == "pworks_vertical_housing":
        exploded.append(p)
    elif lbl == "pworks_vertical_rear_cover":
        exploded.append(p.moved(Pos(0.0, 48.0, -14.0)))
    elif lbl.startswith("logo_p_works_"):
        # Slightly pulled back (+8 mm behind rear cover) to show separate press-fit inlay!
        exploded.append(p.moved(Pos(0.0, 56.0, -14.0)))
    elif lbl == "pworks_clamp_body":
        exploded.append(p.moved(Pos(0.0, 78.0, 0.0)))
    elif lbl == "pworks_clamp_pad":
        exploded.append(p.moved(Pos(0.0, 64.0, 0.0)))
    elif lbl == "pworks_clamp_screw":
        exploded.append(p.moved(Pos(0.0, 100.0, 0.0)))
    else:
        exploded.append(p.moved(Pos(0.0, 24.0, 0.0)))

part = Compound(
    label="pworks_claude_traffic_light_vertical_exploded",
    children=exploded,
)
