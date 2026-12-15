# Fabrication files

Units are millimetres. DXF/SVG files contain un-offset face profiles for active plywood parts. `edge_drilling.json` separately records furniture-bolt tunnel axes and starts. New wall/top holes are straight through-slots. Flat shelves have through cross-dowel bores and edge tunnels, with no underside recesses or separate supports. These exports are geometry, not G-code.

`nesting/placements.csv` and sheet SVGs locate bounding blanks; apply their rotations/translations to the corresponding exact profiles in CAM. Stock dimensions are 1219 × 2438 mm for 4×8 and 1524 × 1524 mm for 5×5. The full-height back is 1506 × 1515 mm. The square sheet uses a tight 4 mm minimum perimeter margin; all 4×8 layouts use 10 mm margins/gaps. Confirm usable sheet size, grain orientation, cutter sweep and workholding. If the 5×5 sheet is undersized or the margin is insufficient for your process, use larger stock; do not splice the monolithic back without revising the requirement.

All four flat shelves nest on one 24 mm 4×8 sheet. The three 18 mm 4× 8 shell sheets also supply smaller clamp pieces and retained printer/PC wood from offcuts. The fourth 18 mm shell sheet is the square back. No 9 mm sheet is needed. The four 11 mm spacers are faced from 18 mm offcuts to match the measured desk gap.

Slot width 5 mm, end radius 2.5 mm. Nominal cutter 3.175 mm fits; provided joinery relief radius 1.6875 mm. Review tool runout, corner cleanup, multiple depth passes, tabbing and hold-down. Thousands of slots add CNC time even though the finished assembly has few pieces. Cross-dowel/edge-bore coupons are required before drilling the full sheets.

Metal STEP files represent finished backing plates. U-bolts and matched plates are purchased parts; dimensions must be checked against actual hardware. Protective pads are hand-cut 25.4 × 248 × 2 mm, four pieces. No welded clamp fabrication.

No price quote or load rating is attached to these fabrication files. Sheet thickness is nominal; source materials, fasteners and the existing table need physical verification before heavy equipment is installed.

The back requires a machining envelope covering 1506 × 1515 mm for a single setup. A 4×8 cutting envelope cannot cover it in one setup; use a suitably sized machine or a separately validated indexing/registration process with adequate stock support. No indexed toolpath is supplied.
