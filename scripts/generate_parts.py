import sys, math, json
from pathlib import Path
import FreeCAD as A, Part, Sketcher
from design import *
V=A.Vector
CAT={}; DOCS={}; checks=[]
def sheet(doc,values,name='Dims'):
 s=doc.addObject('Spreadsheet::Sheet',name)
 for i,(key,val) in enumerate(values.items(),1):
  s.set('A'+str(i),key); s.set('B'+str(i),str(val)); s.setAlias('B'+str(i),key)
 s.setColumnWidth('A',210); doc.recompute(); return s

def rect(body,w,h):
 s=body.newObject('Sketcher::SketchObject','Outline')
 pts=[(0,0),(w,0),(w,h),(0,h)]
 for i in range(4):
  p,q=pts[i],pts[(i+1)%4]; s.addGeometry(Part.LineSegment(V(*p,0) if False else V(p[0],p[1],0),V(q[0],q[1],0)),False)
 for i in range(4): s.addConstraint(Sketcher.Constraint('Coincident',i,2,(i+1)%4,1))
 for i in [0,2]: s.addConstraint(Sketcher.Constraint('Horizontal',i))
 for i in [1,3]: s.addConstraint(Sketcher.Constraint('Vertical',i))
 s.addConstraint(Sketcher.Constraint('Coincident',0,1,-1,1))
 c=s.addConstraint(Sketcher.Constraint('Distance',0,w)); s.setExpression('Constraints[%d]'%c,'Dims.Width')
 c=s.addConstraint(Sketcher.Constraint('Distance',1,h)); s.setExpression('Constraints[%d]'%c,'Dims.Depth')
 return s

def holes_sk(body,holes,t,name='Mounting_holes'):
 s=body.newObject('Sketcher::SketchObject',name); s.Placement.Base.z=t; s.setExpression('Placement.Base.z','Dims.Thickness')
 for x,y,r in holes:
  idx=s.addGeometry(Part.Circle(V(x,y,0),V(0,0,1),r),False); s.addConstraint(Sketcher.Constraint('Block',idx))
 return s

def pocket(doc,body,sk,name):
 doc.recompute(); f=body.newObject('PartDesign::Pocket',name); f.Profile=sk; f.Type=1; doc.recompute(); sk.Visibility=False; return f

def make(name,group,w,d,t,material='plywood',holes=None,slots=False,triangle=False,exclusions=None):
 doc=A.newDocument(name); sheet(doc,dict(Width=w,Depth=d,Thickness=t)); b=doc.addObject('PartDesign::Body','Body'); b.Label=name
 if triangle:
  s=b.newObject('Sketcher::SketchObject','Outline')
  for p,q in [((0,0),(w,0)),((w,0),(0,d)),((0,d),(0,0))]:
   s.addGeometry(Part.LineSegment(V(p[0],p[1],0),V(q[0],q[1],0)),False)
  for i in range(3):s.addConstraint(Sketcher.Constraint('Coincident',i,2,(i+1)%3,1))
  s.addConstraint(Sketcher.Constraint('Horizontal',0));s.addConstraint(Sketcher.Constraint('Vertical',2));s.addConstraint(Sketcher.Constraint('Coincident',0,1,-1,1))
  c=s.addConstraint(Sketcher.Constraint('Distance',0,w));s.setExpression('Constraints[%d]'%c,'Dims.Width')
  c=s.addConstraint(Sketcher.Constraint('Distance',2,d));s.setExpression('Constraints[%d]'%c,'Dims.Depth')
 elif name in ['M8BoltEnvelope','M8WasherEnvelope']:
  s=b.newObject('Sketcher::SketchObject','Round_profile');idx=s.addGeometry(Part.Circle(V(w/2,d/2,0),V(0,0,1),w/2),False);s.addConstraint(Sketcher.Constraint('Block',idx))
 else:s=rect(b,w,d)
 doc.recompute(); pad=b.newObject('PartDesign::Pad','Stock'); pad.Profile=s; pad.setExpression('Length','Dims.Thickness'); doc.recompute(); s.Visibility=False; tip=pad
 if holes:
  sk=holes_sk(b,holes,t); tip=pocket(doc,b,sk,'Bolt_clearances'); pad.Visibility=False
 slotlist=[]
 if slots:
  sk=b.newObject('Sketcher::SketchObject','SKADIS_slots'); sk.setExpression('Placement.Base.z','Dims.Thickness')
  sw=P['SlotWidth']; sl=P['SlotLength']; pitch=P['SlotPitch']; margin=P['PanelMargin']; r=sw/2; straight=(sl-sw)/2
  row=0; y=margin+sl/2
  while y<=d-margin-sl/2:
   x=margin+sw/2+(P['SlotOffset'] if row%2 else 0)
   while x<=w-margin-sw/2:
    if not any(abs(x-hx)<12 and abs(y-hy)<18 for hx,hy,hr in (holes or [])) and not any(x+sw/2>a and x-sw/2<c and y+sl/2>b0 and y-sl/2<d0 for a,b0,c,d0 in (exclusions or [])):
     geos=[Part.LineSegment(V(x-r,y-straight,0),V(x-r,y+straight,0)),Part.Arc(V(x-r,y+straight,0),V(x,y+straight+r,0),V(x+r,y+straight,0)),Part.LineSegment(V(x+r,y+straight,0),V(x+r,y-straight,0)),Part.Arc(V(x+r,y-straight,0),V(x,y-straight-r,0),V(x-r,y-straight,0))]
     for geo in geos:
      idx=sk.addGeometry(geo,False);sk.addConstraint(Sketcher.Constraint('Block',idx))
     slotlist.append([x,y,sw,sl])
    x+=pitch
   y+=pitch/2; row+=1
  tip.Visibility=False; tip=pocket(doc,b,sk,'Hook_slots')
 b.addProperty('App::PropertyString','MaterialName');b.MaterialName=material
 b.addProperty('App::PropertyString','ManufacturingNote');b.ManufacturingNote='Dimensions editable in Dims; constrained hole/slot topology regenerated from master via scripts.'
 doc.recompute(); tip.Visibility=True
 if A.GuiUp: b.ViewObject.ShapeColor=COLORS[material]; tip.ViewObject.ShapeColor=COLORS[material]
 path=ROOT/'freecad/parts'/group/(name+'.FCStd');path.parent.mkdir(parents=True,exist_ok=True);doc.saveAs(str(path))
 CAT[name]=dict(group=group,width=w,depth=d,thickness=t,material=material,holes=holes or [],slots=slotlist,triangle=triangle,path=str(path.relative_to(ROOT)))
 DOCS[name]=(doc,b)
 checks.append(dict(part=name,valid=b.Shape.isValid(),solids=len(b.Shape.Solids),volume=b.Shape.Volume,sketches=[dict(name=o.Name,dof=o.FullyConstrained) for o in doc.Objects if o.TypeId=='Sketcher::SketchObject']))
 return b
