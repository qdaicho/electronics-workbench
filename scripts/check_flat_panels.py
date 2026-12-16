import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import FreeCAD as A
from design import ROOT,P
r=ROOT;d=A.openDocument(str(r/'freecad/Electronics_Workbench_Assembly.FCStd'));d.recompute();rec=json.loads((r/'reports/Modular_Lab_instances.json').read_text());H=P['DeskHeight'];report={'wall_bearing':{},'flat_shelves':[]}
for k,expected in [('MN_Side_L',762*18),('MN_Side_R',762*18),('MN_Back',1470*18)]:
 rows=[x for x in rec if x['part']==k];assert len(rows)==1
 o=d.getObject(rows[0]['name']);sh=o.Shape
 area=sum(f.Area for f in sh.Faces if abs(f.BoundBox.ZMin-H)<1e-5 and abs(f.BoundBox.ZMax-H)<1e-5)
 report['wall_bearing'][k]=dict(bottom_z_mm=sh.BoundBox.ZMin,contact_area_mm2=area,expected_area_mm2=expected,single_solid=len(sh.Solids)==1)
 assert abs(sh.BoundBox.ZMin-H)<1e-5 and abs(area-expected)<.01 and len(sh.Solids)==1
for row in rec:
 if not row['part'].startswith('MN_Shelf_'):continue
 o=d.getObject(row['name']);bb=o.Shape.BoundBox
 kits=[d.getObject(x['name']) for x in rec if x['group']==row['group'] and x['part']=='REF_MonoJointSide']
 assert len(kits)==(8 if row['part']=='MN_Shelf_Storage' else 10) and abs(bb.ZLength-24)<1e-5
 below=[x.Name for x in kits if x.Shape.BoundBox.ZMin<bb.ZMin-1e-5]
 above=[x.Name for x in kits if x.Shape.BoundBox.ZMax>bb.ZMax+1e-5]
 assert not below and not above,(row['group'],below,above)
 report['flat_shelves'].append(dict(group=row['group'],thickness_mm=bb.ZLength,underside_height_above_table_mm=bb.ZMin-H,top_height_above_table_mm=bb.ZMax-H,edge_bolt_sets=len(kits),hardware_below_slab=below,hardware_above_slab=above))
assert len(report['flat_shelves'])==4
report['shell_panel_instances']={k:sum(x['part']==k for x in rec) for k in ['MN_Side_L','MN_Back','MN_Side_R','MN_Top']}
assert set(report['shell_panel_instances'].values())=={1}
report['forbidden_old_shelf_parts']=[x['part'] for x in rec if x['group'].startswith('Cassette_') and (x['part'].startswith('LN_') or x['part']=='MD_RearCNCLip')]
assert not report['forbidden_old_shelf_parts']
(r/'reports/flat_panel_validation.json').write_text(json.dumps(report,indent=2));print('FULL BEARING / FLAT SHELF CHECKS PASSED')
