# Revision 14 verification

[Native solve](delivery_reopen.json) checks the master and three saved layouts for missing links, placement drift, invalid objects, all 22 Part Design sources and the printer-to-cabinet gap. [Panel inspection](flat_panel_validation.json) checks wall contact, shelf thickness and bolt positions. The [40 mm upward adjustment](shelf_adjustment.json) moves 15 linked components on the instrument shelf.

[Layout checks](layout.json) compare each changed shelf, its contents and the clamp assemblies against surrounding geometry. The test flags common volumes above 1 mm³. It also checks a clear rectangular prism from X 47 to 1477 and Y 0 to 700, extending 304.8 mm above the desktop. The existing desk apron still limits knee clearance. The 414 mm first-shelf clearance applies to the slab only. The monitor starts 310 mm above the desktop.

[Profile checks](profile_validation.json) cover exported part solids. [Nesting](nesting_validation.json) checks bounding blanks. Verify the back sheet's 4 mm margin and machine travel. FreeCAD emitted scope warnings on generated bodies and shape-hasher warnings during Boolean checks. Inspect the actual CAM paths before machining.

The 280 mm clamp spacing provides a longer lever arm. For an ideal resisting force couple with the same applied moment, the force ratio is 220/280 = 0.786. This comparison ignores friction, plate flexure, plywood crushing, leg wall deformation and the connection to the tabletop. It gives no clamp or desk rating. The extra bolts distribute attachment points but do not establish allowable shelf deflection or capacity.

Measure the equipment and confirm the desk, shelf joints and stability under the intended loads before overhead storage. No physical proof test or independent anti-tip anchor is included.
