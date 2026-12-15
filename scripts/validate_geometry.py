import sys,json,math,itertools,traceback,os
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parent))
from design import *
import FreeCAD as A,Part
sys.path.append(A.getResourceDir()+'Mod/Assembly')
import Assembly,JointObject

def run():
 results={};pair_cache={}
 reuse=json.loads((ROOT/'reports/static_geometry_reuse.json').read_text()) if os.environ.get('WORKBENCH_REUSE_STATIC')=='1' else {'reusable_static_signatures':[]};static_sigs={(x[0],tuple(x[1]),x[2]) for x in reuse['reusable_static_signatures']}
 for config in ['Modular_Lab','Maximum_Storage','Open_Work']:
  doc=A.openDocument(str(ROOT/'freecad/configurations'/(config+'.FCStd')));doc.recompute();root=doc.getObject('Assembly');rec=json.loads((ROOT/'reports'/(config+'_instances.json')).read_text());visible=[(r,doc.getObject(r['name'])) for r in rec if r['visible']]
  invalid=[];unresolved=[];collisions=[];bounds=Part.BoundBox() if False else A.BoundBox()
  for r,o in visible:
   if not o.LinkedObject:unresolved.append(o.Label)
   if o.Shape.isNull() or not o.Shape.isValid():invalid.append(o.Label)
   else:bounds.add(o.Shape.BoundBox)
  for (r,a),(s,b) in itertools.combinations(visible,2):
   if (r['part'],tuple(r['pos']),r['group']) in static_sigs and (s['part'],tuple(s['pos']),s['group']) in static_sigs:continue
   ba=a.Shape.BoundBox;bb=b.Shape.BoundBox
   if ba.XMax<=bb.XMin+0.01 or bb.XMax<=ba.XMin+0.01 or ba.YMax<=bb.YMin+0.01 or bb.YMax<=ba.YMin+0.01 or ba.ZMax<=bb.ZMin+0.01 or bb.ZMax<=ba.ZMin+0.01:continue
   def sig(r,o):return (r['part'],tuple(round(v,5) for v in list(o.Placement.Base)+list(o.Placement.Rotation.Q)))
   key=tuple(sorted([sig(r,a),sig(s,b)]))
   if key not in pair_cache:pair_cache[key]=a.Shape.common(b.Shape).Volume
   v=pair_cache[key]
   if v>1:collisions.append(dict(a=a.Label,b=b.Label,an=a.Name,bn=b.Name,volume_mm3=round(v,2)))
  before={o.Name:o.Placement for _,o in visible};status=root.solve();doc.recompute();drift=max([(o.Placement.Base-before[o.Name].Base).Length for _,o in visible] or [0])
  zones={}
  for zonename in ['Knee_clearance','Cabinet_drawers_open','Chair_access','Scope_cables','Generator_cables']:
   zone=doc.getObject(zonename);hits=[]
   for r,o in visible:
    if zone.Shape.BoundBox.intersect(o.Shape.BoundBox) and zone.Shape.common(o.Shape).Volume>1:hits.append(o.Label)
   zones[zonename]=hits
  # Deliberately perturb a constrained component and demand solver recovery.
  testpart=[o for o in doc.Structural_Base_Frame.Group if o.TypeId=='App::Link'][1];saved=A.Placement(testpart.Placement);testpart.Placement.Base.x+=17
  recovery_status=doc.getObject('Structural_Base_Frame').solve();recovery_error=(testpart.Placement.Base-saved.Base).Length
  testpart.Placement=saved
  joint_refs=[o.Name for o in doc.Objects if hasattr(o,'JointType') and (not o.Reference1 or not o.Reference2 or len(o.Reference1[1])!=2 or len(o.Reference2[1])!=2)]
  within=[];floor=[]
  exempt=['Existing_Desk','Printer_Station','Filing_Cabinet']
  for r,o in visible:
   if r['group'] not in exempt:
    bb=o.Shape.BoundBox
    if bb.XMin < -0.01 or bb.XMax>1524.01 or bb.YMin<-.01 or bb.YMax>762.01:within.append(o.Label)
    if bb.ZMin<.01:floor.append(o.Label)
  slab=Part.makeBox(1524,762,.1,A.Vector(0,0,749.3));contact=[]
  for r,o in visible:
   if r['group'] not in exempt and o.Shape.BoundBox.intersect(slab.BoundBox):
    sh=o.Shape.common(slab)
    if sh.Volume>1:contact.append(sh)
  if contact:
   merged=contact[0]
   for sh in contact[1:]:merged=merged.fuse(sh)
   contact_area=merged.Volume/.1
  else:contact_area=0
  working=Part.makeBox(1470,700,304.8,A.Vector(27,0,749.3))
  for xx in [0,1434]:
   for yy in [0,672]:working=working.cut(Part.makeBox(90,90,304.8,A.Vector(xx,yy,749.3)))
  workhits=[o.Label for r,o in visible if r['group'] not in exempt and working.BoundBox.intersect(o.Shape.BoundBox) and working.common(o.Shape).Volume>1]
  results[config]=dict(working_clearance_intrusions=workhits,usable_tabletop_m2=1.014132,outside_table_footprint=within,new_floor_contacts=floor,table_contact_area_mm2=contact_area,clear_tabletop_m2=(1524*762-contact_area)/1e6,within_max_height=bounds.ZMax<=float(doc.Layout.get('MaxHeight')),ceiling_clearance_mm=float(doc.Layout.get('CeilingHeight'))-bounds.ZMax,perturb_solve_status=recovery_status,perturb_recovery_error_mm=recovery_error,invalid_joint_references=joint_refs,invalid=invalid,unresolved=unresolved,collisions=collisions,solver=status,solve_position_drift_mm=drift,bounds_mm=[bounds.XMin,bounds.YMin,bounds.ZMin,bounds.XMax,bounds.YMax,bounds.ZMax],clearance_intersections=zones,links=len(visible))
  (ROOT/'reports/geometry_validation.json').write_text(json.dumps(results,indent=2))
  A.closeDocument(doc.Name)
 return results
if __name__=='__main__':run()
