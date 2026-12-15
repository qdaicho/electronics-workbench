import FreeCAD as A,Part,Sketcher,json,math
from design import *
from generate_parts import CAT,DOCS,sheet,pocket,make,V
from generate_cnc import profile,edge_bore,tabs_edge
R0=A.Rotation();RX=A.Rotation(V(1,0,0),90);LEFT=A.Rotation(V(0,1,0),V(0,0,1),V(1,0,0),'ZXY')

def cam_mark(d,b):
 if 'ThroughCutFeature' not in b.PropertiesList:b.addProperty('App::PropertyLink','ThroughCutFeature')
 b.ThroughCutFeature=b.Tip;d.recompute();d.save()

def circles_cut(name,label,centres,depth=None,back=False):
 d,b=DOCS[name];old=b.Tip;t=CAT[name]['thickness'];s=b.newObject('Sketcher::SketchObject',label+'_layout');s.Placement=A.Placement(V(0,0,0 if back else t),A.Rotation(V(1,0,0),180) if back else R0)
 for x,y,r in centres:
  i=s.addGeometry(Part.Circle(V(x,-y if back else y,0),V(0,0,1),r),False);s.addConstraint(Sketcher.Constraint('Block',i))
 d.recompute();f=b.newObject('PartDesign::Pocket',label);f.Profile=s
 if depth is None:f.Type=1
 else:f.Length=depth
 d.recompute();s.Visibility=False;old.Visibility=False;d.save()
 return f

def rectangles_cut(name,label,rects,depth=None,back=False):
 d,b=DOCS[name];old=b.Tip;t=CAT[name]['thickness'];s=b.newObject('Sketcher::SketchObject',label+'_layout');s.Placement=A.Placement(V(0,0,0 if back else t),A.Rotation(V(1,0,0),180) if back else R0)
 for a,b0,c,d0 in rects:
  pts=[(a,b0),(c,b0),(c,d0),(a,d0)]
  if back:pts=[(x,-y) for x,y in pts]
  for p,q in zip(pts,pts[1:]+pts[:1]):
   i=s.addGeometry(Part.LineSegment(V(*p,0) if False else V(p[0],p[1],0),V(q[0],q[1],0)),False);s.addConstraint(Sketcher.Constraint('Block',i))
 d.recompute();f=b.newObject('PartDesign::Pocket',label);f.Profile=s
 if depth is None:f.Type=1
 else:f.Length=depth
 d.recompute();s.Visibility=False;old.Visibility=False;d.save();return f

def accessory_bays(name,bays,back=True):
 d,b=DOCS[name];old=b.Tip;t=CAT[name]['thickness'];s=b.newObject('Sketcher::SketchObject','Integral_SKADIS_slots');s.setExpression('Placement.Base.z','Dims.Thickness');slots=[]
 for a,z,w,h in bays:
  row=0;y=z+20
  while y<=z+h-20:
   x=a+20+(20 if row%2 else 0)
   while x<=a+w-20:
    rr=P['SlotWidth']/2;q=(P['SlotLength']-P['SlotWidth'])/2
    for g in [Part.LineSegment(V(x-rr,y-q,0),V(x-rr,y+q,0)),Part.Arc(V(x-rr,y+q,0),V(x,y+q+rr,0),V(x+rr,y+q,0)),Part.LineSegment(V(x+rr,y+q,0),V(x+rr,y-q,0)),Part.Arc(V(x+rr,y-q,0),V(x,y-q-rr,0),V(x-rr,y-q,0))]:
     i=s.addGeometry(g,False);s.addConstraint(Sketcher.Constraint('Block',i))
    slots.append([x,y,P['SlotWidth'],P['SlotLength']]);x+=40
   row+=1;y+=20
 d.recompute();f=b.newObject('PartDesign::Pocket','Integral_hook_slots');f.Profile=s;f.Type=1;d.recompute();s.Visibility=False;old.Visibility=False
 CAT[name]['slots']=slots;cam_mark(d,b)
 # Rounded back pockets leave an actual 5.5 mm face, not an18 mm hook throat.
 old=b.Tip;s=b.newObject('Sketcher::SketchObject','Back_pocket_layout');s.Placement=A.Placement(V(0,0,0 if back else t),A.Rotation(V(1,0,0),180) if back else R0)
 if not back:s.setExpression('Placement.Base.z','Dims.Thickness')
 for a,z,w,h in bays:
  rr=8;pts=[(a+rr,z),(a+w-rr,z),(a+w,z+rr),(a+w,z+h-rr),(a+w-rr,z+h),(a+rr,z+h),(a,z+h-rr),(a,z+rr)]
  mids=[(a+w-rr+rr/math.sqrt(2),z+rr-rr/math.sqrt(2)),(a+w-rr+rr/math.sqrt(2),z+h-rr+rr/math.sqrt(2)),(a+rr-rr/math.sqrt(2),z+h-rr+rr/math.sqrt(2)),(a+rr-rr/math.sqrt(2),z+rr-rr/math.sqrt(2))]
  vec=lambda p:V(p[0],-p[1] if back else p[1],0)
  for k in range(4):
   for g in [Part.LineSegment(vec(pts[2*k]),vec(pts[2*k+1])),Part.Arc(vec(pts[2*k+1]),vec(mids[k]),vec(pts[(2*k+2)%8]))]:
    i=s.addGeometry(g,False);s.addConstraint(Sketcher.Constraint('Block',i))
 d.recompute();f=b.newObject('PartDesign::Pocket','Hook_clearance_pockets');f.Profile=s;d.Dims.set('A4','FaceThickness');d.Dims.set('B4',str(P['AccessoryFaceThickness']));d.Dims.setAlias('B4','FaceThickness');f.setExpression('Length','Dims.Thickness - Dims.FaceThickness');d.recompute();s.Visibility=False;old.Visibility=False;d.save()
 CAT[name]['accessory_bays']=bays;CAT[name].setdefault('pocket_operations',[]).append(dict(face='bottom' if back else 'top',depth_mm=t-5.5,corner_radius_mm=8,rectangles=bays,purpose='Leave5.5 mm integral SKADIS-style face'))

def purchased(name,shape):
 d=A.newDocument(name);o=d.addObject('PartDesign::Feature','Envelope');o.Shape=shape;o.addProperty('App::PropertyString','ReferenceOnly');o.ReferenceOnly='Purchased hardware geometry; nominal smooth threads, not a manufacturing model or rating.';p=ROOT/'freecad/equipment'/f'{name}.FCStd';d.saveAs(str(p));DOCS['REF_'+name]=(d,o)

def gridholes(cols,base):
 hs=[(u,z-base,4.5) for u in cols for z in GRID_ROWS]
 for u in cols:
  for z,h in CARTRIDGES:hs += [(u-14,z+10-base,1.25),(u+14,z+h-10-base,1.25)]
 return hs

def generate():
 CAT.update(json.loads((ROOT/'manufacturing/part_catalog.json').read_text()));t=18;W=1524;D=762;B=36;hh=1470-B;fit=.15
 if (ROOT/'freecad/Parameters.FCStd').exists():
  d=A.openDocument(str(ROOT/'freecad/Parameters.FCStd'))
  for k in P:
   try:P[k]=float(d.Parameters.get(k))
   except Exception:pass
  A.closeDocument(d.Name)
 d=A.newDocument('Parameters');sheet(d,P,'Parameters');d.saveAs(str(ROOT/'freecad/Parameters.FCStd'))
 levels=[80-B,220-B,500-B,820-B,1140-B,1400-B]
 # Continuous shell: structural bolt lanes separated from recessed accessory bays.
 for side in ['L','R']:
  hs=gridholes(SIDE_COLS,B)
  if side=='R':
   hs=[q for q in hs if q[2]!=1.25]
   for u in SIDE_COLS:
    for z,h in CARTRIDGES:hs += [(u+14,z+10-B,1.25),(u-14,z+h-10-B,1.25)]
  win=[(u-fit,z-fit,u+18+fit,z+40+fit) for u in [21,695] for z in levels]
  hs += [(u+9,z+60,4.5) for u in [21,695] for z in levels]
  hs += [(740,110-B,4.5),(740,230-B,4.5),(60,1450-B,6),(745,1450-B,6)]
  name='MD_Side_'+side;profile(name,D,hh,t,[(0,0),(90,0),(90,320-B),(672,320-B),(672,0),(D,0),(D,hh),(0,hh)],win,hs,True,'shell')
  accessory_bays(name,[(u,z-B,100,160) for u in [220,460] for z in [380,620,860,1100]],side=='L')
  edge_bore(name,(0,hh,0),A.Rotation(V(1,0,0),-90),[(u,-9,4.5) for u in [60,745]],35,'Cap_drawbolts')
 # Front L-section returns; base bolts clamp through the tabletop and chassis.
 poly=[(18,0),(81,0),(81,hh)]+tabs_edge(0,hh,18,0,levels,False)
 poly=[p for i,p in enumerate(poly) if i==0 or p!=poly[i-1]]
 if poly[-1]==poly[0]:poly.pop()
 name='MD_FrontReturn';profile(name,81,hh,t,poly,holes=[(51,z+60,6) for z in levels]+[(36,32,6),(61,32,6),(46,1450-B,6)],material='shell');cam_mark(*DOCS[name])
 edge_bore(name,(0,0,0),A.Rotation(V(0,1,0),-90),[(9,z+60,4.5) for z in levels],58,'Side_drawbolts')
 edge_bore(name,(0,0,0),RX,[(36,9,4.5),(61,9,4.5)],44,'Base_drawbolts')
 edge_bore(name,(0,hh,0),A.Rotation(V(1,0,0),-90),[(46,-9,4.5)],35,'Cap_drawbolt')
 # Rear halves fit standard sheet stock; vertical joint reinforced outside accessory bays.
 for side in ['L','R']:
  off=0 if side=='L' else 762
  if side=='L':poly=[(27,0),(90,0),(90,320-B),(761.85,320-B),(761.85,hh)]+tabs_edge(0,hh,27,9,levels,False)
  else:poly=[(762.15,320-B),(1434,320-B),(1434,0)]+tabs_edge(0,hh,1497,1515,levels)+[(762.15,hh)]
  poly=[p for i,p in enumerate(poly) if i==0 or p!=poly[i-1]]
  if poly[-1]==poly[0]:poly.pop()
  cols=[u for u in REAR_COLS if (u<762 if side=='L' else u>762)]
  hs=gridholes(cols,B)+[(60 if side=='L' else 1464,z+60,6) for z in levels]
  hs += [(735 if side=='L' else 789,z-B,4.5) for z in [360,560,760,960,1160,1360,1440]]
  hs += [(140 if side=='L' else 1340,z-B,4.5) for z in [1380,1420]]
  hs += [(55 if side=='L' else 1469,1450-B,6)]
  hs += [(732 if side=='L' else 792,530-B,3.25)]
  name='MD_Rear_'+side;profile(name,762,hh,t,[(x-off,y) for x,y in poly],holes=[(x-off,y,r) for x,y,r in hs],material='shell')
  bays=[(u-off,z-B,100,160) for u in ([210,450] if side=='L' else [930,1170]) for z in [380,620,860,1100]]
  accessory_bays(name,bays,True)
  edge_bore(name,(9 if side=='L' else 753,0,0),A.Rotation(V(0,1,0),-90 if side=='L' else 90),[(9 if side=='L' else -9,z+60,4.5) for z in levels],58,'Side_drawbolts')
  edge_bore(name,(0,hh,0),A.Rotation(V(1,0,0),-90),[(55-off if side=='L' else 1469-off,-9,4.5)],35,'Cap_drawbolt')
 profile('MD_RearSpine',90,1150,18,holes=[(x,z-320,4.5) for x in [18,72] for z in [360,560,760,960,1160,1360,1440]],material='shell')
 # Repeated nut cartridges: wall thickness remains full in every load-bearing lane.
 for height in [240,160]:
  ys=list(range(20,height,40));name='MD_NutCartridge_'+str(height)
  profile(name,40,height,9,holes=[(20,y,4.5) for y in ys]+[(6,10,2.25),(34,height-10,2.25)])
  cam_mark(*DOCS[name]);rectangles_cut(name,'Captive_square_nut_seats',[(13.3,y-6.7,26.7,y+6.7) for y in ys],6.7)
  circles_cut(name,'Nut_corner_reliefs',[(x,y+dy,1.7) for y in ys for x in [13.3,26.7] for dy in [-6.7,6.7]],6.7)
  CAT[name]['pocket_operations']=[dict(face='top',depth_mm=6.7,rectangles=[(13.3,y-6.7,13.4,13.4) for y in ys],corner_relief_radius_mm=1.7,purpose='M8 square-nut capture; preload for front-only reconfiguration')]
  circles_cut(name,'Retainer_head_pockets',[(6,10,3.75),(34,height-10,3.75)],3,True)
  CAT[name]['pocket_operations'].append(dict(face='bottom',diameter_mm=7.5,depth_mm=3,centres=[(6,10),(34,height-10)]))
  nuts=[]
  for y in ys:
   q=Part.makeBox(13,13,6.5,V(13.5,y-6.5,2.5));q=q.cut(Part.makeCylinder(4.1,6.5,V(20,y,2.5)));nuts.append(q)
  purchased('M8NutBank_'+str(height),Part.makeCompound(nuts))
 # Universal carrier: three gravity-seated keyholes and one positive round-hole locking bolt.
 name='MD_Carrier';profile(name,120,200,18,windows=[(50.85,9.85,69.15,30.15),(50.85,69.85,69.15,90.15)],holes=[(100,160,4.5),(60,50,3.25)],relieve=True)
 d,b=DOCS[name];old=b.Tip;s=b.newObject('Sketcher::SketchObject','Keyhole_layout');s.setExpression('Placement.Base.z','Dims.Thickness')
 for x,y in [(20,40),(100,40),(20,160)]:
  cy=y-20;r=13;neck=4.5;meet=cy+math.sqrt(r*r-neck*neck)
  gs=[Part.LineSegment(V(x-neck,meet,0),V(x-neck,y,0)),Part.Arc(V(x-neck,y,0),V(x,y+neck,0),V(x+neck,y,0)),Part.LineSegment(V(x+neck,y,0),V(x+neck,meet,0)),Part.Arc(V(x+neck,meet,0),V(x,cy-r,0),V(x-neck,meet,0))]
  for g in gs:
   i=s.addGeometry(g,False);s.addConstraint(Sketcher.Constraint('Block',i))
 d.recompute();f=b.newObject('PartDesign::Pocket','Carrier_keyholes');f.Profile=s;f.Type=1;d.recompute();old.Visibility=False;s.Visibility=False;cam_mark(d,b)
 circles_cut(name,'Flush_root_bolt_head',[(60,50,7)],5,True)
 CAT[name]['pocket_operations']=[dict(face='bottom',diameter_mm=14,depth_mm=5,centres=[(60,50)],purpose='Flush M6 gusset drawbolt head')]
 # Hardware kit in carrier coordinates; captive nuts are modeled in the cartridges.
 kit=[]
 for x,y in [(20,40),(100,40),(20,160),(100,160)]:
  shaft=Part.makeCylinder(4,45,V(x,y,-25));head=Part.makeCylinder(6.6,4.4,V(x,y,20));washer=Part.makeCylinder(12,2,V(x,y,18)).cut(Part.makeCylinder(4.25,2,V(x,y,18)))
  kit += [shaft.fuse(head),washer]
 purchased('M8CarrierKit',Part.makeCompound(kit))
 profile('MD_UniversalAdapter',120,120,18,holes=[(x,y,4.5) for x in [20,100] for y in [20,100]]+[(x,y,3.25) for x in [40,80] for y in [40,80]])
 # Shelf modules are complete removable cassettes; no shelf braces the carcass.
 for tag,run in [('Side',455),('CNC',545),('Rear',159),('Middle',219),('RearCNC',342)]:
  width=run+18;poly=[(18,0),(width,100),(18,100),(18,90),(0,90),(0,70),(18,70),(18,30),(0,30),(0,10),(18,10)]
  name='MD_Gusset_'+tag;profile(name,width,100,18,poly,holes=[(60,50,5),(90,85,5)]);cam_mark(*DOCS[name])
  edge_bore(name,(0,0,0),A.Rotation(V(0,1,0),-90),[(9,50,3.25)],65,'Root_drawbolt')
  edge_bore(name,(0,100,0),A.Rotation(V(1,0,0),-90),[(90,-9,3.25)],20,'Deck_drawbolt')
 for tag,w,depth,rear,supports in [('Side',455,360,False,[60,300]),('CNC',545,450,False,[70,310]),('Rear440',440,197,True,[88,328]),('Rear880',880,197,True,[88,328,568,808]),('Rear1400',1400,197,True,[88,328,568,808,1048,1288]),('Middle',440,257,True,[88,328]),('RearCNC',440,380,True,[88,328])]:
  apronys=[20] if rear else [20,depth-38];tabs=[100,w-140] if 'CNC' in tag else [20,w-60]
  win=[(xx-.15,yy-.15,xx+40.15,yy+18.15) for xx in tabs for yy in apronys]
  holes=[(x,depth-72,3.25) for x in supports] if rear else [(72,y,3.25) for y in supports]
  holes += [(w/2,yy+9,3.25) for yy in apronys]
  # CNC retaining lip has its own drop-in tongues.
  if 'CNC' in tag:win += [(48-.15,11.85,68+.15,30.15),(w-68-.15,11.85,w-48+.15,30.15)]
  name='MD_Deck_'+tag;profile(name,w,depth,18,windows=win,holes=holes,relieve=True);cam_mark(*DOCS[name])
  circles_cut(name,'Deck_head_pockets',[(x,y,7) for x,y,r in holes],5)
  CAT[name]['pocket_operations']=[dict(face='top',diameter_mm=14,depth_mm=5,centres=[(x,y) for x,y,r in holes])]
  if tag in ['Side','CNC']:
   nm=name+'_R';profile(nm,w,depth,18,windows=win,holes=[(w-x,y,r) for x,y,r in holes],relieve=True);cam_mark(*DOCS[nm]);circles_cut(nm,'Deck_head_pockets',[(w-x,y,7) for x,y,r in holes],5)
   CAT[nm]['pocket_operations']=[dict(face='top',diameter_mm=14,depth_mm=5,centres=[(w-x,y) for x,y,r in holes])]
  poly=[(10,0),(w-10,0),(w-10,60)]
  for xx in reversed(tabs):poly += [(xx+40,60),(xx+40,78),(xx,78),(xx,60)]
  poly += [(10,60)]
  profile('MD_Apron_'+tag,w,78,18,poly,holes=[(w/2,45,5)]);cam_mark(*DOCS['MD_Apron_'+tag])
  edge_bore('MD_Apron_'+tag,(0,60,0),A.Rotation(V(1,0,0),-90),[(w/2,-9,3.25)],20,'Deck_clamp')
 # Scope cassette uses its power backboard as the front stiffener.
 profile('MD_Deck_Scope',455,360,18,windows=[(19.85,321.85,60.15,340.15),(394.85,321.85,435.15,340.15),(69.85,14.85,90.15,33.15),(369.85,14.85,390.15,33.15)],holes=[(72,60,3.25),(72,300,3.25),(135,24,3.25),(335,24,3.25),(227.5,331,3.25)],relieve=True)
 cam_mark(*DOCS['MD_Deck_Scope']);circles_cut('MD_Deck_Scope','Deck_head_pockets',[(72,60,7),(72,300,7),(135,24,7),(335,24,7),(227.5,331,7)],5)
 CAT['MD_Deck_Scope']['pocket_operations']=[dict(face='top',diameter_mm=14,depth_mm=5,centres=[(72,60),(72,300),(135,24),(335,24),(227.5,331)])]
 # Foot cassettes and positive under-table chassis.
 for side in ['L','R']:
  xx=[45,70] if side=='L' else [45,20]
  for end,yy in [('Front',30),('Rear',68)]:profile(f'MD_Foot_{end}_{side}',90,90,36,holes=[(x,yy,4.5) for x in xx])
 name='MD_RearAnchorReturn';profile(name,63,266,18,holes=[(18,32,6),(43,32,6),(33,74,6),(33,194,6)]);cam_mark(*DOCS[name])
 edge_bore(name,(0,0,0),RX,[(18,9,4.5),(43,9,4.5)],44,'Base_drawbolts')
 edge_bore(name,(0,0,0),A.Rotation(V(0,1,0),-90),[(9,74,4.5),(9,194,4.5)],40,'Side_drawbolts')
 for tag,w,d0,h in [('BaseFrontInnerWeb',63,266,18),('BaseFrontSideWeb',33,266,18),('BaseFrontCap',63,51,18),('BaseRearSideWeb',18,266,18),('BaseRearCap',63,36,18)]:profile('MD_'+tag,w,d0,h)
 bridge_x=[140,440,740,940]
 for end in ['Front','Rear']:
  rear=end=='Rear';hs=[(x,359 if rear else 30,4.5) for x in [45,70,1454,1479]]
  hs += [(x+dx,60 if rear else 321,4.5) for x in bridge_x for dx in [20,60]]
  name='MD_UnderChassis_'+end;profile(name,1524,381,18,holes=hs)
  cuts=[(46,-1,80,335),(1444,-1,1478,335),(1058,-1,1120,263),(1380,-1,1444,263)] if rear else [(46,46,80,382),(1444,46,1478,382),(1058,62,1120,382),(1380,62,1444,382)]
  for k,r in enumerate(cuts):rectangles_cut(name,'Leg_and_PC_access_'+str(k),[r])
  cam_mark(*DOCS[name])
 profile('MD_BaseSeamBridge',80,200,18,holes=[(x,y,4.5) for x in [20,60] for y in [40,160]])
 #48 mm torsion cap:6 mm skins,36 mm core, half-lapped cross ribs and solid anchor blocks.
 capholes=[(18,60),(55,30),(1506,60),(1469,30),(18,745),(55,704),(1506,745),(1469,704)]
 for face in ['Top','Bottom']:
  name='MD_CapSkin_'+face;profile(name,W,D,6,holes=[(x,y,4.5) for x,y in capholes]);cam_mark(*DOCS[name])
  if face=='Top':circles_cut(name,'Recessed_cap_fasteners',[(x,y,13) for x,y in capholes],4.5);CAT[name]['pocket_operations']=[dict(face='top',diameter_mm=26,depth_mm=4.5,centres=capholes)]
 for side in ['L','R']:
  for end in ['Front','Rear']:
   x0=0 if side=='L' else 1434;y0=0 if end=='Front' else 672
   hs=[(x-x0,y-y0,4.5) for x,y in capholes if x0<=x<=x0+90 and y0<=y<=y0+90]
   profile('MD_CapCorner_'+end+'_'+side,90,90,36,holes=hs)
 profile('MD_CapLongRail',1344,36,18);profile('MD_CapSideRail',582,36,18)
 profile('MD_CapDepthRib',656,36,18,[(0,0),(332.85,0),(332.85,18.1),(351.15,18.1),(351.15,0),(656,0),(656,36),(0,36)],holes=[(332.85,18.1,1.7),(351.15,18.1,1.7)])
 pp=[(0,0),(1470,0),(1470,36)]
 for x in [1107,726,345]:pp += [(x+18.15,36),(x+18.15,18),(x-.15,18),(x-.15,36)]
 pp += [(0,36)];profile('MD_CapCrossRib',1470,36,18,pp,holes=[(x+dx,18,1.7) for x in [345,726,1107] for dx in [-.15,18.15]])
 # Steel tie clevis stays within the table outline and provides a real pin attachment.
 name='MD_AntiTipClevis';profile(name,40,43,80,[(0,0),(40,0),(40,43),(34,43),(34,6),(6,6),(6,43),(0,43)],material='hardware');cam_mark(*DOCS[name])
 edge_bore(name,(0,0,0),RX,[(20,20,4.5),(20,60,4.5)],6,'Rear_panel_mount')
 edge_bore(name,(0,0,0),A.Rotation(V(0,1,0),-90),[(40,31,5.25)],40,'Tie_pin_bore')
 purchased('AntiTipPin',Part.makeCylinder(5,40,V(0,0,0),V(1,0,0)))
 # Fit samples and accessories are provided as real editable parts.
 profile('MD_GridCoupon',120,160,18,holes=[(x,y,4.5) for x in [20,100] for y in [40,120]])
 profile('MD_SKADISCoupon',120,180,18);accessory_bays('MD_SKADISCoupon',[(10,10,100,160)],True)
 profile('MD_CNCLip',509,48,18,[(0,18),(30,18),(30,0),(50,0),(50,18),(459,18),(459,0),(479,0),(479,18),(509,18),(509,48),(0,48)])
 profile('MD_RearCNCLip',404,48,18,[(0,18),(30,18),(30,0),(50,0),(50,18),(354,18),(354,0),(374,0),(374,18),(404,18),(404,48),(0,48)])
 profile('MD_PowerBack',400,80,18,holes=[(50,20,3.25),(350,20,3.25)])
 for k,(d,b) in DOCS.items():
  if k in CAT and 'ThroughCutFeature' not in b.PropertiesList:cam_mark(d,b)
 (ROOT/'manufacturing/part_catalog.json').write_text(json.dumps(CAT,indent=2))
