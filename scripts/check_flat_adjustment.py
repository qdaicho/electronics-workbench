import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import FreeCAD as A
from design import ROOT
sys.path.append(A.getResourceDir()+'Mod/Assembly')
import Assembly,JointObject
r=ROOT;d=A.openDocument(str(r/'freecad/Electronics_Workbench_Assembly.FCStd'));d.recompute();rec=json.loads((r/'reports/Modular_Lab_instances.json').read_text());g=d.Cassette_Instruments;links=[o for o in g.Group if o.TypeId=='App::Link'];before={o.Name:g.Placement.multiply(o.Placement) for o in links};shapes={o.Name:o.Shape.copy() for o in links}
g.GridOffsetZ=1;d.recompute();status=d.Assembly.solve();d.recompute();errors=[(g.Placement.multiply(o.Placement).Base-before[o.Name].Base-A.Vector(0,0,40)).Length for o in links];axes=[]
for row in rec:
 if row['group']!='Cassette_Instruments' or row['part']!='REF_MonoJointSide':continue
 z=row['pos'][2]-749.3+40
 axes.append({'position':row['pos'],'aligned':abs((z-426)/40-round((z-426)/40))<1e-6})
moved_hits=[]
for name,sh in shapes.items():
 sh.translate(A.Vector(0,0,40))
 for row in rec:
  if not row['visible'] or row['group']=='Cassette_Instruments':continue
  other=d.getObject(row['name'])
  if sh.BoundBox.intersect(other.Shape.BoundBox) and sh.common(other.Shape).Volume>1:moved_hits.append([name,row['label']])
g.GridOffsetZ=0;d.recompute();d.Assembly.solve();d.recompute()
result={'vertical_move_mm':40,'solver':status,'components_moved':len(links),'max_movement_error_mm':max(errors),'slot_axes':axes,'movement_passed':max(errors)<1e-5 and all(a['aligned'] for a in axes),'interface_tests':[],'moved_shelf_collisions':moved_hits}

(r/'reports/shelf_adjustment.json').write_text(json.dumps(result,indent=2))
print('FLAT SHELF ADJUSTMENT COMPLETE')
