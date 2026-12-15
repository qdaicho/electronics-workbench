import sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import FreeCAD as A
from design import ROOT
cat=json.loads((ROOT/'manufacturing/part_catalog.json').read_text());keys=set()
for c in ['Modular_Lab','Maximum_Storage','Open_Work']:
 keys.update(r['part'] for r in json.loads((ROOT/'reports'/f'{c}_instances.json').read_text()) if r['visible'])
keys.update(json.loads((ROOT/'manufacturing/fabrication_auxiliary.json').read_text()))
# Active manufactured parts only in revision10.
report={}
for k in sorted(keys):
 if k not in cat:continue
 p=cat[k]
 if p['material'] not in ['plywood','shell','peg','polycarbonate'] and not k.startswith(('CL_Cheek','CL_InnerBacker','SB_','MC_','LN_','MN_')):continue
 d=A.openDocument(str(ROOT/p['path']));b=d.Body;feature=getattr(b,'ThroughCutFeature',None);feature=d.getObject(feature) if isinstance(feature,str) else feature;shape=(feature or d.getObject('Round_cuts') or d.getObject('Through_mortises') or d.getObject('Sheet_stock') or b).Shape;faces=[f for f in shape.Faces if abs(f.BoundBox.ZMin)<1e-5 and abs(f.BoundBox.ZMax)<1e-5]
 seg=[]
 for f in faces:
  for e in f.Edges:
   c=e.Curve;a=e.valueAt(e.FirstParameter);z=e.valueAt(e.LastParameter)
   if hasattr(c,'Radius'):
    v=c.Center;r=c.Radius
    if abs(e.Length-2*math.pi*r)<1e-5:seg.append(['CIRCLE',v.x,v.y,r])
    else:
     m=e.valueAt((e.FirstParameter+e.LastParameter)/2);ang=lambda q:math.degrees(math.atan2(q.y-v.y,q.x-v.x))%360
     aa,bb,mm=ang(a),ang(z),ang(m)
     if (mm-aa)%360>(bb-aa)%360:aa,bb=bb,aa
     seg.append(['ARC',v.x,v.y,r,aa,bb])
   else:seg.append(['LINE',a.x,a.y,z.x,z.y])
 for operation in p.get('edge_drilling',[]):
  sk=d.getObject(operation['label']+'_jig')
  if sk:
   direction=sk.Placement.Rotation.multVec(A.Vector(0,0,-1));operation['drill_axis']=[direction.x,direction.y,direction.z]
   operation['hole_starts_xyz']=[[v.x,v.y,v.z] for v in [sk.Placement.multVec(A.Vector(x,y,0)) for x,y,r in operation['holes']]]
 p['actual_contours']=seg
 report[k]=dict(bottom_profile_area_mm2=sum(f.Area for f in faces),edges=len(seg),valid=b.Shape.isValid(),solids=len(b.Shape.Solids),volume_mm3=b.Shape.Volume)
 A.closeDocument(d.Name)
(ROOT/'manufacturing/part_catalog.json').write_text(json.dumps(cat,indent=2));(ROOT/'reports/profile_validation.json').write_text(json.dumps(report,indent=2))
