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

def generate():
 existing=ROOT/'freecad/Parameters.FCStd'
 if existing.exists():
  prior=A.openDocument(str(existing))
  for key in P:
   try:P[key]=float(prior.Parameters.get(key))
   except Exception:pass
  A.closeDocument(prior.Name)
 assert P['SlotLength']>P['SlotWidth']>0, 'Slot length must exceed positive width'
 assert 0<P['CutterDiameter']<=P['SlotWidth'], 'Cutter cannot exceed slot width'
 for folder in ['equipment','configurations','subassemblies']: (ROOT/'freecad'/folder).mkdir(parents=True,exist_ok=True)
 master=A.newDocument('Parameters');sheet(master,P,'Parameters');master.saveAs(str(ROOT/'freecad/Parameters.FCStd'))
 # Stock parts built along local Z; assembly rotations choose orientation.
 for name,length in [('BasePost',P['DeskHeight']+P['BaseModuleHeight']),('CompactPost',P['BaseModuleHeight']),('ExtensionPost',P['ExtensionModuleHeight']),('HalfExtensionPost',P['HalfModuleHeight']),('TallExtensionPost',P['TallModuleHeight']),('RearRail',P['DeskWidth']+70),('SideRail',P['DeskDepth']-2*P['LumberWide']),('StationPost',P['StationDeckHeight']-P['LumberWide']),('StationRail',650-2*P['LumberNarrow']),('StationSideRail',750-2*P['LumberNarrow']),('ShelfArm',450),('ShelfLedger',P['DeskDepth']-2*P['LumberWide']),('RearSideTie',35),('PCRiserFoot',P['PCZ']-18)]:
  make(name,'structural',P['LumberNarrow'],P['LumberWide'],length,'lumber')
 # Cross-drilled stacking holes; stable YZ sketch at the outer lumber face.
 for name in ['BasePost','CompactPost','ExtensionPost','HalfExtensionPost','TallExtensionPost']:
  doc,b=DOCS[name];height=CAT[name]['thickness'];sk=b.newObject('Sketcher::SketchObject','Stack_bolt_pattern')
  sk.Placement=A.Placement(V(P['LumberNarrow'],0,0),A.Rotation(V(0,1,0),V(0,0,1),V(1,0,0),'ZXY'))
  heights=sorted(set(([35,85] if 'Extension' in name else [])+[height-85,height-35]))
  for yy in [22,66.9]:
   for zz in heights:
    i=sk.addGeometry(Part.Circle(V(yy,zz,0),V(0,0,1),P['BoltHole']/2),False);sk.addConstraint(Sketcher.Constraint('Block',i))
  old=b.Tip;tip=pocket(doc,b,sk,'Cross_drilled_stack_holes');old.Visibility=False;doc.recompute();doc.save()
  CAT[name]['cross_drill']={'axis':'X','y_mm':[22,66.9],'z_mm':heights,'diameter_mm':P['BoltHole']}
 t=P['PlywoodThickness']
 make('SplicePlate','joints',88.9,240,t,holes=[(x,y,P['BoltHole']/2) for x in [22,66.9] for y in [35,85,155,205]])
 make('CornerPlate','joints',200,200,t,holes=[(30,30,P['BoltHole']/2),(75,30,P['BoltHole']/2),(30,75,P['BoltHole']/2),(150,30,P['BoltHole']/2),(30,150,P['BoltHole']/2)],triangle=True)
 make('ShelfGusset','shelves',350,100,t,triangle=True,holes=[(20,20,P['BoltHole']/2),(20,65,P['BoltHole']/2),(150,20,P['BoltHole']/2)])
 make('InstrumentShelf','shelves',P['ShelfWidth'],P['ShelfDepth'],t,holes=[(25,25,P['BoltHole']/2),(395,25,P['BoltHole']/2),(25,345,P['BoltHole']/2),(395,345,P['BoltHole']/2)])
 make('StorageShelf','shelves',P['DeskWidth'],180,t,holes=[(x,90,P['BoltHole']/2) for x in [30,510,1014,1494]])
 make('MachineDeck','shelves',650,750,t,holes=[(x,y,P['BoltHole']/2) for x in [19.05,630.95] for y in [44.45,705.55]])
 make('StationRearBrace','plywood',650,150,t,holes=[(x,y,P['BoltHole']/2) for x in [19,631] for y in [25,125]])
 make('StationSideBrace','plywood',750,150,t,holes=[(x,y,P['BoltHole']/2) for x in [44,706] for y in [25,125]])
 make('PCDeck','shelves',340,620,t,holes=[(20,20,P['BoltHole']/2),(320,20,P['BoltHole']/2),(20,600,P['BoltHole']/2),(320,600,P['BoltHole']/2)])
 make('KeyboardTray','shelves',600,240,t)
 make('MonitorPlate','mounts',160,160,t,holes=[(x,y,2.5) for x in [80-P['VESAPitch']/2,80+P['VESAPitch']/2] for y in [80-P['VESAPitch']/2,80+P['VESAPitch']/2]]+[(80,20,P['BoltHole']/2),(80,140,P['BoltHole']/2)])
 make('RearBrace','plywood',P['DeskWidth']+70,200,t,holes=[(x,y,P['BoltHole']/2) for x in [22,88,750,844,1506,1572] for y in [35,165]])
 make('SideBrace','plywood',P['DeskDepth'],200,t,holes=[(x,y,P['BoltHole']/2) for x in [35,80,682,727] for y in [35,165]])
 for name,w,h,kind in [('RearTile',480,280,True),('LeftTile',320,280,True),('RightTile',320,280,True),('HalfTile',240,280,True),('BlankTile',480,280,False),('CableTile',480,280,False),('PowerTile',480,280,False),('MonitorAccessTile',480,280,False),('AccessoryTile',480,280,True),('HookTestCoupon',120,100,True)]:
  holes=[(x,y,P['PanelBoltHole']/2) for x in [10,w-10] for y in [10,h-10]]
  if name=='CableTile':holes+=[(w/2,h/2,25)]
  if name=='MonitorAccessTile':holes+=[(w/2,P['MonitorZ']+165-(P['DeskHeight']+310),65)]
  if name=='PowerTile':holes+=[(100,140,P['PanelBoltHole']/2),(380,140,P['PanelBoltHole']/2)]
  make(name,'skadis',w,h,P['PegThickness'],'peg',holes=holes,slots=kind)
 # Side panel variants with clearance windows around structural shelf arms.
 for row in [0,1]:
  for col in [0,1]:
   name='LeftShelfTile_%d_%d'%(row,col)
   gx0=(315 if col==0 else 595)-(40 if col==0 else 380);lo0=max(2,(970 if row==0 else 1190)-88.9-(P['DeskHeight']+10+row*300)-2)
   make(name,'skadis',320,280,P['PegThickness'],'peg',holes=[(x,y,P['PanelBoltHole']/2) for x in [10,310] for y in [10,270]],slots=True,exclusions=[(gx0-7,lo0,min(318,gx0+40.1),min(278,lo0+94))])
   doc,b=DOCS[name];sk=b.newObject('Sketcher::SketchObject','Arm_clearance');sk.setExpression('Placement.Base.z','Dims.Thickness')
   # Cut window through panel only; bracket bypasses the thin pegboard.
   gx=(315 if col==0 else 595)-(40 if col==0 else 380)
   low=(970 if row==0 else 1190)-88.9-(P['DeskHeight']+10+row*300)-2
   low=max(2,low);high=min(278,low+94)
   x1=max(2,gx-7);x2=min(318,gx+40.1)
   for u,v in [((x1,low),(x2,low)),((x2,low),(x2,high)),((x2,high),(x1,high)),((x1,high),(x1,low))]:
    i=sk.addGeometry(Part.LineSegment(V(u[0],u[1],0),V(v[0],v[1],0)),False);sk.addConstraint(Sketcher.Constraint('Block',i))
   old=b.Tip;tip=pocket(doc,b,sk,'Shelf_arm_window');old.Visibility=False;doc.recompute();doc.save()
   CAT[name]['windows']=[[x1,low,x2,high]]
 for side in ['Left','Right']:
  lo0=P['BaseModuleHeight']-18-P['LumberWide']-610-2;ex=[(a,lo0,c,lo0+P['LumberWide']+4) for a,c in ([(198,240.1),(268,310.1)] if side=='Left' else [(79.9,122),(9.9,52)])]
  name=side+'StorageTile';make(name,'skadis',320,280,P['PegThickness'],'peg',holes=[(x,y,P['PanelBoltHole']/2) for x in [10,310] for y in [10,270]],slots=True,exclusions=ex)
  doc,b=DOCS[name];sk=b.newObject('Sketcher::SketchObject','Storage_beam_clearances');sk.setExpression('Placement.Base.z','Dims.Thickness');windows=[]
  for x1,x2 in ([(198,240.1),(268,310.1)] if side=='Left' else [(79.9,122),(9.9,52)]):
   low=P['BaseModuleHeight']-18-P['LumberWide']-610-2;high=low+P['LumberWide']+4;windows.append([x1,low,x2,high])
   for u,v in [((x1,low),(x2,low)),((x2,low),(x2,high)),((x2,high),(x1,high)),((x1,high),(x1,low))]:
    j=sk.addGeometry(Part.LineSegment(V(u[0],u[1],0),V(v[0],v[1],0)),False);sk.addConstraint(Sketcher.Constraint('Block',j))
  old=b.Tip;tip=pocket(doc,b,sk,'Beam_windows');old.Visibility=False;doc.recompute();doc.save();CAT[name]['windows']=windows
 # Bent steel angle: editable purchased/custom bracket envelope, drilled on both legs.
 make('SteelArmAngle','joints',90,88.9,5,'hardware',holes=[(55,22,P['BoltHole']/2),(55,66.9,P['BoltHole']/2)])
 doc,b=DOCS['SteelArmAngle'];sk=b.newObject('Sketcher::SketchObject','Perpendicular_flange');sk.Placement.Base.z=5
 for a,c in [((0,0),(5,0)),((5,0),(5,88.9)),((5,88.9),(0,88.9)),((0,88.9),(0,0))]:
  j=sk.addGeometry(Part.LineSegment(V(a[0],a[1],0),V(c[0],c[1],0)),False);sk.addConstraint(Sketcher.Constraint('Block',j))
 old=b.Tip;doc.recompute();pad=b.newObject('PartDesign::Pad','Flange');pad.Profile=sk;pad.Length=85;doc.recompute();old.Visibility=False;sk.Visibility=False
 sk=b.newObject('Sketcher::SketchObject','Flange_holes');sk.Placement=A.Placement(V(0,0,0),A.Rotation(V(0,1,0),-90))
 for xx in [25,65]:
  for yy in [22,66.9]:
   j=sk.addGeometry(Part.Circle(V(xx,yy,0),V(0,0,1),P['BoltHole']/2),False);sk.addConstraint(Sketcher.Constraint('Block',j))
 tip=pocket(doc,b,sk,'Flange_bores');pad.Visibility=False;doc.recompute();doc.save()
 CAT['SteelArmAngle']['note']='Bent 5 mm steel angle; 90 x 88.9 x 90; 2 base and 4 flange holes; verify supplier/rating; do not cut as a flat 5 mm rectangle.'
 make('PanelBackingStrip','mounts',40,280,t,holes=[(20,10,2.5),(20,270,2.5)])
 make('PanelSpacer','mounts',20,20,P['PanelStandoff'],'hardware',holes=[(10,10,P['PanelBoltHole']/2)])
 # Purchased fastener envelopes, modeled with native pads for editable length.
 make('M8BoltEnvelope','joints',8,8,80,'hardware')
 make('M8WasherEnvelope','joints',24,24,2,'hardware',holes=[(12,12,P['BoltHole']/2)])
 doc,b=DOCS['M8BoltEnvelope'];sk=b.newObject('Sketcher::SketchObject','Head_profile');sk.Placement.Base.z=80
 i=sk.addGeometry(Part.Circle(V(4,4,0),V(0,0,1),6.5),False);sk.addConstraint(Sketcher.Constraint('Block',i));doc.recompute();old=b.Tip;head=b.newObject('PartDesign::Pad','Socket_head');head.Profile=sk;head.Length=8;doc.recompute();sk.Visibility=False;old.Visibility=False;doc.save()

 for name,(w,d,h,mass,source) in E.items():
  if name=='PC' and int(P['PCOrientation'])==1:w,d,h=508,508,254
  doc=A.newDocument('Ref_'+name);s=sheet(doc,dict(Width=w,Depth=d,Height=h)); box=doc.addObject('Part::Box','Envelope');box.Label=name
  for prop,ex in [('Length','Width'),('Width','Depth'),('Height','Height')]:box.setExpression(prop,'Dims.'+ex)
  for prop,typ,val in [('MassKg','App::PropertyFloat',mass),('DimensionSource','App::PropertyString',source),('RearCableClearance','App::PropertyLength',70),('VentilationClearance','App::PropertyLength',50),('ServiceClearance','App::PropertyLength',600),('Optional','App::PropertyBool',name in ['SSA3021X_Plus','DSG815','HF2LI','Keysight_VNA','NI_USB6009','Hot_Air','Bench_PSU'])]:box.addProperty(typ,prop,'Reference');setattr(box,prop,val)
  if A.GuiUp:box.ViewObject.ShapeColor=(0.16,0.19,0.22) if name in ['PC','Monitor'] else (0.68,0.70,0.70)
  doc.recompute();doc.saveAs(str(ROOT/'freecad/equipment'/(name+'.FCStd')));DOCS['REF_'+name]=(doc,box)
 (ROOT/'manufacturing').mkdir(exist_ok=True);(ROOT/'manufacturing/part_catalog.json').write_text(json.dumps(CAT,indent=2));(ROOT/'reports/part_validation.json').write_text(json.dumps(checks,indent=2))
 return master
if __name__=='__main__':generate()
