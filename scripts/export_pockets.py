import sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import FreeCAD as A,Part
from design import ROOT
from export_manufacturing import dxf,svg
cat=json.loads((ROOT/'manufacturing/part_catalog.json').read_text())
used=set()
for c in ['Modular_Lab','Maximum_Storage','Open_Work']:used.update(r['part'] for r in json.loads((ROOT/'reports'/f'{c}_instances.json').read_text()) if r['visible'])
# Active parts only.
ops=[]
for k in sorted(used):
 if k not in cat:continue
 p=cat[k]
 for i,op in enumerate(p.get('pocket_operations',[])):
  solids=[]
  for x,y in op.get('centres',[]):solids.append(Part.makeCylinder(op['diameter_mm']/2,1,A.Vector(x,y,0)))
  for x,y,w,h in op.get('rectangles',[]):
   r=op.get('corner_radius_mm',0)
   if r:
    q=Part.makeBox(w-2*r,h,1,A.Vector(x+r,y,0)).fuse(Part.makeBox(w,h-2*r,1,A.Vector(x,y+r,0)))
    for xx in [x+r,x+w-r]:
     for yy in [y+r,y+h-r]:q=q.fuse(Part.makeCylinder(r,1,A.Vector(xx,yy,0)))
   else:q=Part.makeBox(w,h,1,A.Vector(x,y,0))
   r=op.get('corner_relief_radius_mm',0)
   if r:
    for xx in [x,x+w]:
     for yy in [y,y+h]:q=q.fuse(Part.makeCylinder(r,1,A.Vector(xx,yy,0)))
   solids.append(q.removeSplitter())
  sh=Part.makeCompound(solids);seg=[]
  for f in sh.Faces:
   if abs(f.BoundBox.ZMin)>1e-6 or abs(f.BoundBox.ZMax)>1e-6:continue
   for e in f.Edges:
    c=e.Curve;a=e.valueAt(e.FirstParameter);b=e.valueAt(e.LastParameter)
    if hasattr(c,'Radius'):
     v=c.Center;r=c.Radius
     if abs(e.Length-2*math.pi*r)<1e-5:seg.append(['CIRCLE',v.x,v.y,r])
     else:
      mid=e.valueAt((e.FirstParameter+e.LastParameter)/2);ang=lambda q:math.degrees(math.atan2(q.y-v.y,q.x-v.x))%360
      aa,bb,mm=ang(a),ang(b),ang(mid)
      if (mm-aa)%360>(bb-aa)%360:aa,bb=bb,aa
      seg.append(['ARC',v.x,v.y,r,aa,bb])
    else:seg.append(['LINE',a.x,a.y,b.x,b.y])
  tag=f'{k}_POCKET_{i+1}_{op["face"]}_D{op["depth_mm"]}'
  pp=dict(p,actual_contours=seg)
  (ROOT/'manufacturing/dxf'/f'{tag}.dxf').write_text(dxf(pp));(ROOT/'manufacturing/svg'/f'{tag}.svg').write_text(svg(pp,tag))
  ops.append(dict(part=k,file=tag,**op))
(ROOT/'manufacturing/pocket_operations.json').write_text(json.dumps(ops,indent=2))
(ROOT/'manufacturing/edge_drilling.json').write_text(json.dumps({k:cat[k]['edge_drilling'] for k in used if k in cat and cat[k].get('edge_drilling')},indent=2))
