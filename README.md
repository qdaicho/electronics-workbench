# Modular electronics workbench

A plywood enclosure turns a 60 × 30 inch steel desk into a vertical electronics lab. The oscilloscope and function generator share the lowest shelf, leaving **414 mm of clear height** over the work surface. Four removable shelves span the back of the desk. Each takes up only its own 24 mm thickness.

[Open in FreeCAD](#open-in-freecad) · [Shelf layout](#shelf-layout) · [Panel design](#panel-design) · [Fabrication](#fabrication) · [Assembly guide](assembly_instructions.md) · [Validation](reports/validation_summary.md)

![FreeCAD view of the populated bench with the printer on the filing cabinet](previews/monolithic_isometric.png)

> **Revision 14 · CAD prototype.** All four saved assemblies reopen and solve with zero translation drift. Physical load capacity, clamp slip and resistance to tipping remain unverified. The rack plywood alone weighs an estimated [72–94 kg](reports/material_mass.json) depending on stock density. Check the desk and loaded assembly before building.

## Open in FreeCAD

1. Choose **Code → Download ZIP** and extract the entire repository, or run `git clone https://github.com/qdaicho/electronics-workbench.git`.
2. Open [Electronics_Workbench_Assembly.FCStd](freecad/Electronics_Workbench_Assembly.FCStd) in FreeCAD 26.3.0. Keep the surrounding folders together so all 176 component links resolve.
3. Compare the saved layouts below. Each has a matching bill of materials.

| Layout | FreeCAD model | Parts list |
| --- | --- | --- |
| Everyday electronics work | [Modular Lab](freecad/configurations/Modular_Lab.FCStd) | [Lab BOM](manufacturing/Modular_Lab_BOM.csv) |
| More component bins | [Maximum Storage](freecad/configurations/Maximum_Storage.FCStd) | [Storage BOM](manufacturing/Maximum_Storage_BOM.csv) |
| Upper shelves raised 80 mm | [Open Work](freecad/configurations/Open_Work.FCStd) | [Open BOM](manufacturing/Open_Work_BOM.csv) |

### Choose a layout

| Layout | Instrument spaces including scope and generator | Bins | Use |
| --- | ---: | ---: | --- |
| Modular Lab | 7 | 30 | Two meters flank the monitor. A third meter, a spectrum analyzer and a supply share the CNC shelf. |
| Maximum Storage | 4 | 48 | Two rows of nine bins replace the optional instruments beside the CNC. Lift out the front row for rear access. |
| Open Work | 2 | 30 | Leave the space beside the CNC empty and raise both upper shelves 80 mm. |

![Maximum Storage front view](previews/storage.png)

The teal instrument blocks reserve space only. The meters are 100 × 200 × 50 mm each, the supply is 220 × 300 × 160 mm and the analyzer is 393 × 116.5 × 207 mm. Check controls, connectors, ventilation and weight against actual equipment. The power strip remains below the first shelf.

### Assembly structure

The master uses FreeCAD’s native Assembly workbench. Expand **Assembly** to inspect the grounded desk, the panels, four shelf modules and the cabinet. Repeated parts are links to the same [Part Design body](freecad/parts/). Edit the source body once to update all its instances. Use a copy for experiments and solve again after changes.

Purchased equipment uses [reference models](freecad/equipment/) for clearance. The Flashforge Adventurer 5M sits directly on the metal filing cabinet. Its 363 × 402 mm chassis is centered on the 406 × 533 mm top. Check the actual spool and cable space separately.

## Shelf layout

| Equipped bench | Empty shelves |
| --- | --- |
| ![Front elevation with equipment and bins](previews/monolithic_front.png) | ![Unobstructed shelf undersides](previews/flat_shelves_front.png) |

| Shelf | Top above desk | Depth | Clear gap below |
| --- | ---: | ---: | ---: |
| Instruments | 438 mm | 399.7 mm | 414 mm |
| CNC 3018 storage | 678 mm | 379.7 mm | 216 mm |
| Lower bins | 1,078 mm | 189.7 mm | 376 mm |
| Upper bins | 1,278 mm | 189.7 mm | 176 mm |

The two deep shelves use ten M6 bolts each, three through each side and four through the back. The bin shelves use two per side and four at the back. Recessed cross-dowels keep the underside clear. To change height, unload and support the shelf, then move the bolts to matching rows on the 40 mm grid. Leave access behind the bench. Bring the CNC down for cutting.

### Adjust and transport

Change **GridOffsetZ** on a shelf assembly in integer steps and solve the root assembly. One step is 40 mm. The shelf, fasteners and equipment move together. Check for collisions after every move. Leave the monitor arm fixed unless its reach is redesigned.

The [packing guide](assembly_instructions.md#packing-and-reassembly) uses the existing removable hardware. The one-piece back is the largest transport constraint. The [layout check](reports/layout.json) tests a 1,430 × 700 mm work rectangle to 304.8 mm above the desk. The walls and clamp fittings still occupy the perimeter.

## Panel design

| Shell and cap | Rear elevation |
| --- | --- |
| ![Three tabletop-bearing walls and one-piece cap](previews/monolithic_structure.png) | ![Rear through-slot field and leg connections](previews/monolithic_rear.png) |

The two sides and back rest along their full lower edges on the tabletop. A single cap closes the top. Four plywood plates connect the sides to the desk legs with two square U-bolts per leg spaced 280 mm apart. The desk needs no drilled holes. Allow an extra 35 mm on either side and 22 mm at the front and rear for hardware.

The four 18 mm panels carry 2,340 rounded through-slots. The 5 × 15 mm slots repeat every 40 mm with alternate rows offset by 20 mm. Use long-neck hooks designed for thick plywood. Test a sample before cutting the full pattern. Overhead accessories need positive retention.

## Fabrication

Start with [measurements and assumptions](assumptions_and_measurements.md). The one-piece back needs a **1,506 × 1,515 mm blank**. A nominal 5 × 5 ft sheet leaves just 4 mm minimum edge margin in this layout. Check usable stock and workholding before buying material.

| Step | Files |
| --- | --- |
| Plan the five sheets | [Plywood cut list](manufacturing/plywood_cut_list.csv) · [Sheet maps](manufacturing/nesting/) · [Blank positions](manufacturing/nesting/placements.csv) |
| Prepare toolpaths | [Cutting notes](manufacturing/cutting_instructions.md) · [DXF](manufacturing/dxf/) · [Edge drilling](manufacturing/edge_drilling.json) |
| Fit the hardware | [Joinery](manufacturing/joinery.md) · [Fasteners](manufacturing/fasteners.csv) · [Metal parts](manufacturing/metal_cut_list.csv) |
| Assemble and inspect | [Assembly sequence](assembly_instructions.md) · [Panel contact checks](reports/flat_panel_validation.json) · [Assembly solve report](reports/delivery_reopen.json) |

The sheet plan uses three 18 mm 4 × 8 ft sheets, one 18 mm 5 × 5 ft sheet and one 24 mm 4 × 8 ft sheet. The profiles require CAM setup and separate edge drilling.

<details>
<summary>Regenerate the model and drawings</summary>

Work in a copy. The [scripts](scripts/) overwrite generated files. Run `generate_monolithic.py`, `rebuild_monolithic.py` and `export_monolithic.py` in order with FreeCADCmd, then run `nest_monolithic.py` with Python 3. Use the FreeCAD macro `preview_monolithic.FCMacro` to refresh the views. After dimensional edits, check the mating parts and hardware together and repeat the [validation checks](reports/validation_summary.md).

</details>
