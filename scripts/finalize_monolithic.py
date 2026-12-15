from pathlib import Path
from collections import Counter
import json,csv,shutil
from design import ROOT
r=ROOT;load=lambda n:json.loads((r/'reports'/n).read_text())
g=load('geometry_validation.json');s=load('source_validation.json');d=load('delivery_reopen.json');p=load('delivery_checks.json');a=load('shelf_adjustment.json');n=load('nesting_validation.json');m=load('material_mass.json');f=load('flat_panel_validation.json');profiles=load('profile_validation.json')
assert g['Modular_Lab']['links']==len([x for x in load('Modular_Lab_instances.json') if x['visible']])
assert 'MN_Shelf_Instrument' in s['parts']
assert load('current_display.json')['label'].startswith('Workbench — REV 12')
assert len(g)==3 and all(not v['collisions'] and not v['invalid'] and not v['unresolved'] and not v['invalid_joint_references'] and not v['working_clearance_intrusions'] and not v['new_floor_contacts'] and v['solver']==0 for v in g.values())
assert all(v['valid'] and v['solids']==1 and not v['unconstrained'] for v in s['parts'].values())
assert all(v['valid'] and v['changed'] for v in s['parameter_tests'])
assert all(not v['unresolved'] and not v['invalid_states'] and v['solver']==0 and v['max_translation_drift_mm']<1e-6 for v in d.values())
assert all(p['preserved_stations'].values()) and not p['copied_master']['unresolved'] and not p['copied_master']['sources_outside_copy']
assert a['movement_passed'] and not a['moved_shelf_collisions']
assert n['bounds_and_spacing_passed'] and n['total_sheets']==5
assert all(v['valid'] and v['solids']==1 and v['edges'] for v in profiles.values())
cat=json.loads((r/'manufacturing/part_catalog.json').read_text());rec=load('Modular_Lab_instances.json');qty=Counter(x['part'] for x in rec if x['visible']);slots=sum(len(cat[k]['slots']) for k in ['MN_Side_L','MN_Side_R','MN_Back','MN_Top'])
(r/'manufacturing/active_parts.json').write_text(json.dumps(sorted(qty),indent=2))
with (r/'manufacturing/fasteners.csv').open('w',newline='') as out:
 w=csv.writer(out);w.writerow(['reference','quantity','scope'])
 for k,q in sorted(qty.items()):
  if k.startswith('REF_Mono'):w.writerow([k,q,'Simplified purchased kit; confirm actual hardware dimensions and thread engagement'])
 w.writerow(['MN_PostBacker',4,'Inside panel backer40x140x3 mm with two9 mm holes'])
 w.writerow(['MN_UboltPlate',8,'Prefer matched purchased U-bolt backing plates; nominal64x50x3 mm,40 mm bore spacing'])
 w.writerow(['MN_LegPad',4,'Firm protective25.4x248x2 mm pad'])
 w.writerow(['Retained PC/printer hardware','existing','Unchanged approved stations; see BOM'])
 w.writerow(['Equipment mounting fittings','actual products','Power strip, monitor arm and low-voltage light require their purchased mounting provisions'])
# Superseded delivery data must not remain among current cut files.
keep={'active_parts.json','part_catalog.json','baseline_catalog.json','span_baseline.json','fabrication_auxiliary.json','pocket_operations.json','edge_drilling.json','metal_cut_list.csv','plywood_cut_list.csv','Modular_Lab_BOM.csv','Maximum_Storage_BOM.csv','Open_Work_BOM.csv','fasteners.csv','joinery.md','cutting_instructions.md'}
arc=r/'reports/development_history/superseded';arc.mkdir(parents=True,exist_ok=True)
for q in (r/'manufacturing').iterdir():
 if q.is_file() and q.name not in keep:shutil.move(str(q),str(arc/q.name))
(r/'reports/validation_summary.md').write_text(f'''# Revision 12 verification

Four monolithic main panels and four single-slab shelves are present in the assembly. Each wall's complete bottom edge lies on the tabletop plane. Verified bearing area: two13716 mm² side edges and one26460 mm² rear edge. Each shelf is24 mm thick with eight edge bolt sets. Every shelf fastener stays within the slab's vertical envelope; no old beams, ledges, turnbuttons or CNC retaining lip remain.

The four main panels contain {slots} integral through-slots. Solid joint and shelf-bolt lanes are excluded from these fields. Hook fit, hook strength and real hardware dimensions require physical checks.

All three configurations have zero detected overlaps above1 mm³, no invalid shapes/unresolved links/invalid joint references, and successful native assembly solutions. The304.8 mm work zone between the perimeter walls remains unobstructed. There are no new rack floor contacts. Cap fastener heads remain3 mm below the1524 mm height allowance. The existing desk apron still slightly intersects the legacy knee-clearance box; that inherited desk limitation is not concealed.

{len(s['parts'])} active native manufactured sources are valid single-solid Bodies with fully constrained sketches. Local shelf width/thickness and side-panel height edits change valid geometry and restore successfully. These tests do not establish automatic compatibility after arbitrary global material changes.

Master and alternate layouts reopen and solve without invalid states or placement drift. The copied-folder master resolves all {p['copied_master']['links']} links inside the copied directory. Approved PC/printer/cabinet placement signatures remain unchanged.

The instrument shelf +40 mm test moves all {a['components_moved']} components correctly, keeps edge bolt rows aligned and detects no new collisions. This is one tested move, not approval for every possible equipment layout. Other moves need checks and outside fastener access.

Stock plan: {n['sheets']}; {n['parts']} blanks. Spacing/bounds pass at the recorded margins. The5×5 back has a tight4 mm minimum margin; verify usable sheet size, CAM cutter allowance and workholding. New shelves require no glue or underside parts. CNC cut files, edge-bore operations and flat-metal STEP references are exported. Viewport images were inspected and source visibility saved in FreeCAD.

Modeled rack plywood at650 kg/m³: {m['main_rack_plywood_kg_at_650']:.2f} kg; at an assumed500 kg/m³: {m['main_rack_plywood_kg_at_650']*500/650:.2f} kg. Modeled steel/hardware at7850 kg/m³: {m['main_rack_modeled_steel_kg_at_7850']:.2f} kg. These exclude equipment, desk, retained PC/printer material, rubber and unmodeled fittings. Density values are scenarios, not measured stock properties.

These are geometry, native solver, source, adjustment and fabrication-layout checks. No physical proof load, material-specific structural analysis, clamp-slip capacity or whole-desk overturning rating is supplied. Full tabletop contact and three-edge shelf attachment do not by themselves prove a safe equipment load.
''')
(r/'reports/design_metrics.json').write_text(json.dumps({'revision':12,'monolithic_shell_panels':4,'tabletop_bearing_walls':3,'wall_bearing_area_mm2':53892,'shelf_panels':4,'shelf_thickness_mm':24,'under_shelf_structural_projection_mm':0,'shelf_edge_bolt_sets_each':8,'hook_slots':slots,'shell_furniture_bolt_sets':16,'leg_U_bolts':8,'stock':n['sheets'],'slot_pattern_note':'Custom long-neck plywood hooks, not guaranteed IKEA interchangeability'},indent=2))
print('MONOLITHIC FINAL CHECKS PASSED')
