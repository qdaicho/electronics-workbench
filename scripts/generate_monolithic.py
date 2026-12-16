import sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import FreeCAD as A,Part,Sketcher
from design import ROOT,P
from generate_parts import CAT,DOCS
from generate_cnc import profile,edge_bore,tabs_edge
from generate_modular import purchased
V=A.Vector
CAT.update(json.loads((ROOT/'manufacturing/part_catalog.json').read_text()))

def finish(k):
 d,b=DOCS[k];d.recompute();assert b.Shape.isValid() and len(b.Shape.Solids)==1,(k,len(b.Shape.Solids))
 b.Visibility=True;b.Tip.Visibility=True;d.save();print('FINISHED',k,flush=True)

def mark(k):
 d,b=DOCS[k]
 if 'ThroughCutFeature' not in b.PropertiesList:b.addProperty('App::PropertyLink','ThroughCutFeature')
 b.ThroughCutFeature=b.Tip

def slots(k,points):
 d,b=DOCS[k];cat=[]
 # Independent closed profiles, grouped to keep sketches manageable.
 for start in range(0,len(points),160):
  old=b.Tip;s=b.newObject('Sketcher::SketchObject','Mounting_slots_%d'%start);s.setExpression('Placement.Base.z','Dims.Thickness')
  for x,y in points[start:start+160]:
   rr=2.5;q=5
   for g in [Part.LineSegment(V(x-rr,y-q,0),V(x-rr,y+q,0)),Part.Arc(V(x-rr,y+q,0),V(x,y+q+rr,0),V(x+rr,y+q,0)),Part.LineSegment(V(x+rr,y+q,0),V(x+rr,y-q,0)),Part.Arc(V(x+rr,y-q,0),V(x,y-q-rr,0),V(x-rr,y-q,0))]:
    i=s.addGeometry(g,False);s.addConstraint(Sketcher.Constraint('Block',i))
   cat.append([x,y,5,15])
  d.recompute();f=b.newObject('PartDesign::Pocket','Through_slots_%d'%start);f.Profile=s;f.Type=1;d.recompute();s.Visibility=False;old.Visibility=False
  assert not f.Shape.isNull(),(k,start)
 CAT[k]['slots']=cat;CAT[k]['purpose']='Single unspliced18 mm plywood panel.5 x15 through-slots,40 mm rows staggered20 mm; longer plywood-compatible hooks. Solid joint and shelf-bolt lanes retained.'
 mark(k);finish(k)

if not __import__("os").getenv("REUSE_SHELL"):
 levels=[100,420,740,1060,1380]
 for side in ['L','R']:
  k='MN_Side_'+side
  pts=[(0,0),(762,0),(762,1497)]
  for y in reversed([80,360,640]):pts += [(y+60,1497),(y+60,1515),(y,1515),(y,1497)]
  pts += [(0,1497)]
  wins=[(699.85,z-.15,718.15,z+50.15) for z in levels]
  hs=[(709,z+70,3.25) for z in levels]
  # Shelves hang on solid18 mm bands, independent of light hook slots.
  hs += [(y,z,3.25) for y in [350,550,650] for z in range(426,1387,40)]
  hs += [(y,z,4.5) for y in [50,740] for z in [60,140]]
  hs += [(y,1470,4.5) for y in [200,560]]
  profile(k,762,1515,18,pts,wins,hs,True)
  pts=[]
  for row,z in enumerate(range(50,1431,40)):
   for y in range(50+(20 if row%2 else 0),683,40):
    if min(abs(y-u) for u in [350,550,650])<22:continue
    if y<100 and z<210:continue
    pts.append((y,z))
  edge_bore(k,(0,1497,0),A.Rotation(V(1,0,0),-90),[(y,-9,3.25) for y in [200,560]],35,'Cap_bolt_tunnels')
  slots(k,pts)
 # One full-height rear panel requires a5x5 sheet;1515 x1506 mm blank.
 h=1497;local=list(levels)
 pts=[(18,0),(1488,0)]
 for z in local:pts += [(1488,z),(1506,z),(1506,z+50),(1488,z+50)]
 pts += [(1488,h)]
 for x in reversed([100,720,1320]):pts += [(x+60,h),(x+60,h+18),(x,h+18),(x,h)]
 pts += [(18,h)]
 for z in reversed(local):pts += [(18,z+50),(0,z+50),(0,z),(18,z)]
 # Barrel nuts sit below each locating tab, outside the slot fields.
 hs=[(x,z+70,4.5) for x in [60,1446] for z in local]+[(x,1470,4.5) for x in [441,1065]]
 hs += [(x,z,3.25) for x in [171,561,951,1341] for z in range(426,1387,40)]
 profile('MN_Back',1506,1515,18,pts,holes=hs)
 edge_bore('MN_Back',(18,0,0),A.Rotation(V(0,1,0),-90),[(9,z+70,3.25) for z in local],50,'Left_join_bolts')
 edge_bore('MN_Back',(1488,0,0),A.Rotation(V(0,1,0),90),[(-9,z+70,3.25) for z in local],50,'Right_join_bolts')
 edge_bore('MN_Back',(0,h,0),A.Rotation(V(1,0,0),-90),[(x,-9,3.25) for x in [441,1065]],35,'Cap_bolt_tunnels')
 points=[]
 for row,z in enumerate(range(50,1431,40)):
  for x in range(100+(20 if row%2 else 0),1407,40):
   if min(abs(x-u) for u in [171,561,951,1341])<22:continue
   points.append((x,z))
 slots('MN_Back',points)
 wins=[(x-.15,y-.15,x+18.15,y+60.15) for x in [9,1497] for y in [80,360,640]]
 wins += [(9+x-.15,699.85,9+x+60.15,718.15) for x in [100,720,1320]]
 hs=[(x,y,3.25) for x in [18,1506] for y in [200,560]]+[(x,709,3.25) for x in [450,1074]]
 profile('MN_Top',1524,762,18,windows=wins,holes=hs,relieve=True)
 points=[(x,y) for row,y in enumerate(range(50,651,40)) for x in range(60+(20 if row%2 else 0),1465,40)]
 slots('MN_Top',points)
# Four simple solid plywood drop plates; standard U-bolts wrap the exposed steel legs.
for end,cy,py in [('Front',34.7,72),('Rear',75.3,66)]:
 k='MN_Clamp_'+end
 profile(k,110,620,18,holes=[(u,z,4.5) for u in [cy-20,cy+20] for z in [30,310]]+[(py,z,4.5) for z in [500,580]])
 mark(k);finish(k)
profile('MN_Spacer',40,140,11,holes=[(20,z,4.5) for z in [30,110]]);mark('MN_Spacer');finish('MN_Spacer')
CAT['MN_Spacer']['process']='CNC face an18 mm offcut down to the measured11 mm gap; adjust after measuring tabletop edge/leg alignment.'
profile('MN_PostBacker',40,140,3,holes=[(20,z,4.5) for z in [30,110]],material='hardware');finish('MN_PostBacker')
profile('MN_UboltPlate',64,50,3,holes=[(x,25,4.5) for x in [12,52]],material='hardware');finish('MN_UboltPlate')
profile('MN_LegPad',25.4,308,2,material='protective_liner');finish('MN_LegPad')
# Smooth purchased fastener envelopes; actual catalog dimensions must be checked.
u=Part.makeCylinder(4,64.4,V(-35,-20,0),V(1,0,0)).fuse(Part.makeCylinder(4,64.4,V(-35,20,0),V(1,0,0))).fuse(Part.makeCylinder(4,40,V(29.4,-20,0),V(0,1,0)))
purchased('MonoUbolt',u.removeSplitter())
ns=[]
for y in [-20,20]:
 ns.append(Part.makeCylinder(9,2,V(-25,y,0),V(1,0,0)).cut(Part.makeCylinder(4.5,2,V(-25,y,0),V(1,0,0))))
 ns.append(Part.makeCylinder(7,6.5,V(-31.5,y,0),V(1,0,0)).cut(Part.makeCylinder(4.1,6.5,V(-31.5,y,0),V(1,0,0))))
purchased('MonoUNuts',Part.makeCompound(ns))
# Along local +X; outside washer at0..2 and inside washer52..54.
bs=[Part.makeCylinder(4,62,V(0,0,0),V(1,0,0)),Part.makeCylinder(7,4,V(-4,0,0),V(1,0,0))]
for x in [0,52]:bs.append(Part.makeCylinder(9,2,V(x,0,0),V(1,0,0)).cut(Part.makeCylinder(4.5,2,V(x,0,0),V(1,0,0))))
bs.append(Part.makeCylinder(7,6.5,V(54,0,0),V(1,0,0)).cut(Part.makeCylinder(4.1,6.5,V(54,0,0),V(1,0,0))))
purchased('MonoPostBolt',Part.makeCompound(bs))
for tag,dist,length in [('Side',62,68),('Cap',47,53)]:
 barrel=Part.makeCylinder(4.5,18,V(dist,-9,0),V(0,1,0)).cut(Part.makeCylinder(3.1,12,V(dist-6,0,0),V(1,0,0)))
 bs=[Part.makeCylinder(3,length,V(0,0,0),V(1,0,0)),Part.makeCylinder(5.5,4,V(-4,0,0),V(1,0,0)),Part.makeCylinder(7,2,V(0,0,0),V(1,0,0)).cut(Part.makeCylinder(3.25,2,V(0,0,0),V(1,0,0))),barrel]
 purchased('MonoJoint'+tag,Part.makeCompound(bs))
# Flat shelves: one24 mm plywood slab each, eight or ten edge bolts, recessed cross-dowels.
for tag,front,nodes in [('Instrument',300,[350,550,650]),('Machine',320,[350,550,650]),('Storage',510,[550,650])]:
 k='MN_Shelf_'+tag;depth=699.7-front
 hs=[(x,y-front,4.5) for x in [41.7,1427.7] for y in nodes]
 hs += [(x-27.3,658-front,4.5) for x in [180,570,960,1350]]
 profile(k,1469.4,depth,24,holes=hs);mark(k)
 edge_bore(k,(0,0,0),A.Rotation(V(0,1,0),-90),[(12,y-front,3.25) for y in nodes],50,'Left_edge_bolts')
 edge_bore(k,(1469.4,0,0),A.Rotation(V(0,1,0),90),[(-12,y-front,3.25) for y in nodes],50,'Right_edge_bolts')
 edge_bore(k,(0,depth,0),A.Rotation(V(1,0,0),-90),[(x-27.3,-12,3.25) for x in [180,570,960,1350]],50,'Rear_edge_bolts')
 CAT[k]['purpose']='One flat24 mm shelf; four or six side and four rear M6 edge bolts. Cross-dowels remain recessed inside thickness. No beams, ledges, turnbuttons or glue.'
 finish(k)
(ROOT/'manufacturing/part_catalog.json').write_text(json.dumps(CAT,indent=2));print('MONOLITHIC SOURCES COMPLETE',flush=True)
