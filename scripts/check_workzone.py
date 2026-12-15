import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import FreeCAD as A,Part
from design import ROOT
p=ROOT/'reports/geometry_validation.json';report=json.loads(p.read_text());assert len(report)==3
for c,v in report.items():
 d=A.openDocument(str(ROOT/'freecad/configurations'/(c+'.FCStd')));d.recompute();rec=json.loads((ROOT/'reports'/f'{c}_instances.json').read_text())
 zone=Part.makeBox(1470,700,304.8,A.Vector(27,0,749.3))
 for x in [0,1434]:
  for y in [0,672]:zone=zone.cut(Part.makeBox(90,90,304.8,A.Vector(x,y,749.3)))
 hits=[];b=zone.BoundBox
 for row in rec:
  if not row['visible'] or row['group'] in ['Existing_Desk','Printer_Station','Filing_Cabinet']:continue
  o=d.getObject(row['name']);a=o.Shape.BoundBox
  if a.XMax<=b.XMin+.01 or b.XMax<=a.XMin+.01 or a.YMax<=b.YMin+.01 or b.YMax<=a.YMin+.01 or a.ZMax<=b.ZMin+.01 or b.ZMax<=a.ZMin+.01:continue
  if zone.common(o.Shape).Volume>1:hits.append(o.Label)
 v['legacy_raised_wall_workzone_intrusions']=v['working_clearance_intrusions']
 v['working_clearance_intrusions']=hits;v['usable_tabletop_m2']=zone.Volume/304.8/1e6
 v['working_zone_definition']='304.8 mm above the tabletop inside the new full-height walls (X27..1497,Y0..700), excluding the four90 mm corner clamp regions. Full-bearing perimeter walls are intentional user-requested boundaries.'
 assert not hits,(c,hits)
 A.closeDocument(d.Name)
p.write_text(json.dumps(report,indent=2));print('INTERIOR WORKZONE PASSED ALL THREE LAYOUTS')
