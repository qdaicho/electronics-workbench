import FreeCAD as A,Part,Sketcher,json,math
from design import *
from generate_parts import CAT,DOCS,sheet,pocket,make,V

def profile(name,w,h,t,outline=None,windows=None,holes=None,relieve=False,material='plywood'):
 d=A.newDocument(name);sheet(d,dict(Width=w,Depth=h,Thickness=t));b=d.addObject('PartDesign::Body','Body');s=b.newObject('Sketcher::SketchObject','CNC_outline')
 pts=outline or [(0,0),(w,0),(w,h),(0,h)]
 for p,q in zip(pts,pts[1:]+pts[:1]):s.addGeometry(Part.LineSegment(V(*p,0) if False else V(p[0],p[1],0),V(q[0],q[1],0)),False)
 for i,(x,y) in enumerate(pts):
  s.addConstraint(Sketcher.Constraint('Coincident',i,2,(i+1)%len(pts),1))
  for axis,value,span,alias in [('DistanceX',x,w,'Width'),('DistanceY',y,h,'Depth')]:
   c=s.addConstraint(Sketcher.Constraint(axis,i,1,float(value)))
   if abs(value)>1e-9:s.setExpression('Constraints[%d]'%c,'Dims.%s * %.12g'%(alias,value/span))
 d.recompute();pad=b.newObject('PartDesign::Pad','Sheet_stock');pad.Profile=s;pad.setExpression('Length','Dims.Thickness');d.recompute();s.Visibility=False
 if windows:
  sk=b.newObject('Sketcher::SketchObject','Mortises_and_windows');sk.setExpression('Placement.Base.z','Dims.Thickness')
  for x1,y1,x2,y2 in windows:
   for p,q in [((x1,y1),(x2,y1)),((x2,y1),(x2,y2)),((x2,y2),(x1,y2)),((x1,y2),(x1,y1))]:
    i=sk.addGeometry(Part.LineSegment(V(p[0],p[1],0),V(q[0],q[1],0)),False);sk.addConstraint(Sketcher.Constraint('Block',i))
  old=b.Tip;pocket(d,b,sk,'Through_mortises');old.Visibility=False
 rounds=list(holes or [])
 if relieve:
  for x1,y1,x2,y2 in windows or []:
   if x2-x1<30 or y2-y1<30:
    rounds.extend((x,y,P['CutterDiameter']/2+.1) for x in [x1,x2] for y in [y1,y2])
 if rounds:
  sk=b.newObject('Sketcher::SketchObject','Bores_and_corner_reliefs');sk.setExpression('Placement.Base.z','Dims.Thickness')
  for x,y,r in rounds:
   i=sk.addGeometry(Part.Circle(V(x,y,0),V(0,0,1),r),False);sk.addConstraint(Sketcher.Constraint('Block',i))
  old=b.Tip;pocket(d,b,sk,'Round_cuts');old.Visibility=False
 b.addProperty('App::PropertyString','MaterialName');b.MaterialName=material
 b.addProperty('App::PropertyString','ManufacturingNote');b.ManufacturingNote='Profile CNC-cut in XY; Dims controls outline scale and thickness. Regenerate joinery from master for stock/fit changes. Cross-dowel tunnels require edge-drilling jig.'
 d.recompute();b.Tip.Visibility=True;path=ROOT/'freecad/parts/cnc'/(name+'.FCStd');path.parent.mkdir(exist_ok=True);d.saveAs(str(path));DOCS[name]=(d,b)
 CAT[name]=dict(group='cnc',width=w,depth=h,thickness=t,material='plywood' if material=='shell' else material,outline=pts,windows=windows or [],holes=rounds,slots=[],triangle=False,path=str(path.relative_to(ROOT)))
 return d,b

def edge_bore(name,base,rotation,centres,depth,label):
 d,b=DOCS[name];old=b.Tip;sk=b.newObject('Sketcher::SketchObject',label+'_jig');sk.Placement=A.Placement(V(*base),rotation)
 for x,y,r in centres:
  i=sk.addGeometry(Part.Circle(V(x,y,0),V(0,0,1),r),False);sk.addConstraint(Sketcher.Constraint('Block',i))
 d.recompute();f=b.newObject('PartDesign::Pocket',label);f.Profile=sk;f.Length=depth;d.recompute();sk.Visibility=False;old.Visibility=False;d.save()
 CAT[name].setdefault('edge_drilling',[]).append(dict(base=base,holes=centres,depth=depth,label=label,rotation_quaternion=list(rotation.Q)))

def tabs_edge(y0,ymax,core,outer,levels,ascending=True):
 points=[(core,y0)]
 for z in levels:
  points.extend([(core,z),(outer,z),(outer,z+40),(core,z+40)])
 points.append((core,ymax));return points if ascending else points[::-1]

def generate():
 CAT.update(json.loads((ROOT/'manufacturing/part_catalog.json').read_text()))
 master=ROOT/'freecad/Parameters.FCStd'
 if master.exists():
  d=A.openDocument(str(master))
  for k in P:
   try:P[k]=float(d.Parameters.get(k))
   except Exception:pass
  A.closeDocument(d.Name)
 P['MaxHeight']=P['DeskHeight']+P['VerticalAllowance']
 d=A.newDocument('Parameters');sheet(d,P,'Parameters');d.saveAs(str(master))
 t=P['ShellThickness'];fit=P['JointClearance']/2;W=P['DeskWidth'];D=P['DeskDepth'];base=P['FootThickness'];fs=P['FootSize'];rear=P['RearPanelY'];front=P['FrontReturnY']
 profile('CN_Foot',fs,fs,base,holes=[(35,49,3.25)])
 # Rear foot differs only in drilling datum to match rear structural panel.
 profile('CN_RearFoot',fs,fs,base,holes=[(35,rear-(D-fs)+t/2,3.25)])
 profile('CN_Foot_R',fs,fs,base,holes=[(fs-35,49,3.25)])
 profile('CN_RearFoot_R',fs,fs,base,holes=[(fs-35,rear-(D-fs)+t/2,3.25)])
 for cfg in CONFIGS.values():
  height=cfg['height'];h=height-base;levels=[z-base for z in [90,350,650,950,1250,1430] if z+65<height]
  holes=[(yy+t/2,z+60,3.25) for yy in [front,rear] for z in levels]
  windows=[(yy-fit,z-fit,yy+t+fit,z+40+fit) for yy in [front,rear] for z in levels]
  for z1,z2 in [(450,540),(700,760),(900,940),(1100,1140),(1300,1340)]:
   if z2<height-40:windows.append((180,z1-base,610,z2-base))
  # All shelf bearing tongues and gussets locate in actual through mortises.
  for side in ['L','R']:
   win=list(windows);hs=list(holes)
   for zz in [440,560]+([1010,1270 if height==1500 else 1170] if height>=1320 else []):
    hs.extend((yy,zz-base,3.25) for yy in [190,410])
   shelfdefs=[(400,500,90,450,80,[140,400])]
   shelfdefs += [(680,500,160,500,80,[190,450]),(860,500,160,500,80,[190,450])] if side=='L' else [(630,590,80,510,80,[130,460])]
   for level,width,y1,y2,gh,ys in shelfdefs:
    for yy in [y1+35,y2-70]:win.append((yy-fit,level-base-fit,yy+40+fit,level-base+t+fit))
    for yy in ys:
     for zz in [level-gh+10,level-25]:win.append((yy-fit,zz-base-fit,yy+t+fit,zz-base+15+fit))
     hs.append((yy+t/2,level-gh/2-base,3.25))
   for level in cfg['upper_levels']:
    for yy in [520,640]:win.append((yy-fit,level-base-fit,yy+40+fit,level-base+t+fit))
    win.append((500-fit,level-45-base-fit,500+t+fit,level-15-base+fit));hs.append((509,level-60+10-base,3.25))
   outline=[(0,0),(fs,0),(fs,320-base),(D-fs,320-base),(D-fs,0),(D,0),(D,h),(0,h)]
   profile(f'CN_Side_{side}_{height}',D,h,t,outline,win,hs,True,'shell')
  # Rear sheet spans full width, tabbed into both side frames, with arch below the work zone.
  pts=[(t,0),(fs,0),(fs,320-base),(W-fs,320-base),(W-fs,0)]+tabs_edge(0,h,W-t,W,levels)+tabs_edge(0,h,t,0,levels,False)
  # Remove repeated vertices along outline.
  pts=[p for i,p in enumerate(pts) if i==0 or p!=pts[i-1]]
  if pts[-1]==pts[0]:pts.pop()
  win=[];hs=[(60,z+60,5) for z in levels]+[(W-60,z+60,5) for z in levels]
  # Upper decks are housed along the rear and locked to the side panels.
  for level in cfg['upper_levels']:
   for xx in [200,550,900,1250]:win.append((xx-fit,level-base-fit,xx+50+fit,level-base+t+fit))
  for xx in [360,820,1128]:
   for zz in [910,995]:win.append((xx-fit,zz-base-fit,xx+t+fit,zz-base+15+fit))
   hs.append((xx+t/2,960-base,3.25))
  for xx in [580,850]:
   for zz in [800,825]:win.append((xx-fit,zz-base-fit,xx+t+fit,zz-base+15+fit))
   hs.append((xx+t/2,820-base,3.25))
  hs += [(35,32,5),(W-35,32,5),(580,420-base,25),(940,420-base,25),(732,530-base,3.25),(792,530-base,3.25)]
  name=f'CN_Rear_{height}';profile(name,W,h,t,pts,win,hs,True,'shell')
  edge_bore(name,(0,0,0),A.Rotation(V(0,1,0),-90),[(t/2,z+60,3.25) for z in levels],65,'Left_drawbolts')
  edge_bore(name,(W,0,0),A.Rotation(V(0,1,0),90),[(-t/2,z+60,3.25) for z in levels],65,'Right_drawbolts')
  edge_bore(name,(0,0,0),A.Rotation(V(1,0,0),90),[(xx,t/2,3.25) for xx in [35,W-35]],37,'Foot_drawbolts')
  # Two sheet-width rear panels; continuous vertical seam strap, no horizontal layer joint.
  boltlevels=[z for z in [360,560,760,960,1160,1360,1460] if z<height-30]
  for half in ['L','R']:
   off=0 if half=='L' else W/2
   if half=='L':poly=[(t,0),(fs,0),(fs,320-base),(W/2-fit,320-base),(W/2-fit,h)]+tabs_edge(0,h,t,0,levels,False)
   else:poly=[(W/2+fit,320-base),(W-fs,320-base),(W-fs,0)]+tabs_edge(0,h,W-t,W,levels)+[(W/2+fit,h)]
   poly=[q for j,q in enumerate(poly) if j==0 or q!=poly[j-1]]
   if poly[-1]==poly[0]:poly.pop()
   poly=[(x-off,y) for x,y in poly]
   ww=[(a-off,b0,c-off,d0) for a,b0,c,d0 in win if (c<=W/2 if half=='L' else a>=W/2)]
   hh=[(x-off,y,r) for x,y,r in hs if (x<W/2 if half=='L' else x>W/2)]
   hh += [(735-off if half=='L' else 789-off,z-base,3.25) for z in boltlevels]
   nm=f'CN_Rear_{half}_{height}';profile(nm,W/2,h,t,poly,ww,hh,True,'shell')
   edge_bore(nm,(0 if half=='L' else W/2,0,0),A.Rotation(V(0,1,0),-90 if half=='L' else 90),[(t/2 if half=='L' else -t/2,z+60,3.25) for z in levels],65,'Side_drawbolts')
   edge_bore(nm,(0,0,0),A.Rotation(V(1,0,0),90),[(35 if half=='L' else W/2-35,t/2,3.25)],37,'Foot_drawbolt')
  profile(f'CN_SeamSpine_{height}',90,height-320,t,holes=[(xx,z-320,3.25) for xx in [18,72] for z in boltlevels]+[(15,210,3.25),(75,210,3.25)],material='shell')
  # Front returns make L-section continuous uprights; no layer splice.
  pts=[(t,0),(fs,0),(fs,h)]+tabs_edge(0,h,t,0,levels,False)
  pts=[p for i,p in enumerate(pts) if i==0 or p!=pts[i-1]]
  if pts[-1]==pts[0]:pts.pop()
  name=f'CN_FrontReturn_{height}';profile(name,fs,h,t,pts,holes=[(60,z+60,5) for z in levels]+[(35,32,5)],material='shell')
  edge_bore(name,(0,0,0),A.Rotation(V(0,1,0),-90),[(t/2,z+60,3.25) for z in levels],65,'Side_drawbolts')
  # Bottom clamping bolts through desk and foot into cross dowels in the return.
  edge_bore(name,(0,0,0),A.Rotation(V(1,0,0),90),[(35,t/2,3.25)],37,'Foot_drawbolts')
 # Side shelf profiles and tabbed triangular supports, all removable.
 for tag,width,y1,y2,gh,ys in [('Instrument',500,90,450,80,[140,400]),('LeftStorage',500,160,500,80,[190,450]),('CNC',590,80,510,80,[130,460])]:
  depth=y2-y1;slots=[y1+35,y2-70];p=[(t,0),(width,0),(width,depth),(t,depth)]
  for yy in reversed(slots):p += [(t,yy-y1+40),(0,yy-y1+40),(0,yy-y1),(t,yy-y1)]
  # Left part; right assembly rotates it around vertical and front/back y.
  extra=[(195,24,3.25),(395,24,3.25)] if tag=='Instrument' else []
  win=[(x-fit,15-fit,x+20+fit,33+fit) for x in [130,430]] if tag=='Instrument' else []
  profile('CN_Deck_'+tag,width,depth,t,p,windows=win,holes=[(90,yy-y1+t/2,3.25) for yy in ys]+extra,relieve=True)
  profile('CN_Deck_'+tag+'_R',width,depth,t,[(width-x,y) for x,y in reversed(p)],windows=[(x-fit,12-fit,x+20+fit,30+fit) for x in [48,width-68]] if tag=='CNC' else [],holes=[(width-90,yy-y1+t/2,3.25) for yy in ys],relieve=True)
  g=[(t,0),(width,gh),(t,gh),(t,gh-10),(0,gh-10),(0,gh-25),(t,gh-25),(t,25),(0,25),(0,10),(t,10)]
  name='CN_Gusset_'+tag;profile(name,width,gh,t,g,holes=[(60,gh/2,5),(90,gh-15,5)])
  edge_bore(name,(0,0,0),A.Rotation(V(0,1,0),-90),[(t/2,gh/2,3.25)],65,'Root_drawbolt')
  edge_bore(name,(0,gh,0),A.Rotation(V(1,0,0),-90),[(90,-t/2,3.25)],20,'Deck_drawbolt')
 # Full rear shelves form rigid diaphragms with a deep front apron.
 p=[(t,0),(W-t,0)]
 for yy in [40,160]:p += [(W-t,yy),(W,yy),(W,yy+40),(W-t,yy+40)]
 p += [(W-t,224)]
 for xx in [1250,900,550,200]:p += [(xx+50,224),(xx+50,242),(xx,242),(xx,224)]
 p += [(t,224)]
 for yy in [160,40]:p += [(t,yy+40),(0,yy+40),(0,yy),(t,yy)]
 win=[(x-fit,20-fit,x+40+fit,20+t+fit) for x in [60,400,740,1080,1420]]
 profile('CN_UpperDeck',W,242,t,p,win,relieve=True)
 p=[(t,0),(W-t,0),(W-t,15),(W,15),(W,45),(W-t,45),(W-t,60)]
 for xx in [1420,1080,740,400,60]:p += [(xx+40,60),(xx+40,78),(xx,78),(xx,60)]
 p += [(t,60),(t,45),(0,45),(0,15),(t,15)]
 name='CN_UpperApron';profile(name,W,78,t,p,holes=[(60,10,5),(W-60,10,5)])
 edge_bore(name,(0,0,0),A.Rotation(V(0,1,0),-90),[(t/2,10,3.25)],65,'Left_drawbolt')
 edge_bore(name,(W,0,0),A.Rotation(V(0,1,0),90),[(-t/2,10,3.25)],65,'Right_drawbolt')
 # Rear cantilevers. Local X goes outward from the rear; mirrored at assembly.
 for tag,depth,gh in [('Upper',186,120),('Middle',284,60)]:
  # Root at X=0, tongues project18 backward into rear panel.
  p=[(18,0),(18+depth,gh),(18,gh),(18,gh-10),(0,gh-10),(0,gh-25),(18,gh-25),(18,25),(0,25),(0,10),(18,10)]
  name='CN_RearGusset_'+tag;profile(name,depth+18,gh,18,p,holes=[(60,gh/2,5)]+([(42,gh-15,5)] if tag=='Middle' else []))
  edge_bore(name,(0,0,0),A.Rotation(V(0,1,0),-90),[(9,gh/2,3.25)],65,'Rear_drawbolt')
  if tag=='Middle':edge_bore(name,(0,gh,0),A.Rotation(V(1,0,0),-90),[(42,-9,3.25)],20,'Deck_drawbolt')
 profile('CN_MiddleDeck',424,284,18,holes=[(89,260,3.25),(359,260,3.25)])
 make('CN_ToolTile','skadis',240,280,5.5,'peg',holes=[(x,y,3.25) for x in [10,230] for y in [10,270]],slots=True)
 for hh in [140,180]:make('CN_ToolTile'+str(hh),'skadis',240,hh,5.5,'peg',holes=[(x,y,3.25) for x in [10,230] for y in [10,hh-10]],slots=True)
 name='CN_PowerBack';profile(name,400,98,t,[(0,0),(400,0),(400,80),(355,80),(355,98),(335,98),(335,80),(55,80),(55,98),(35,98),(35,80),(0,80)],holes=[(50,20,3.25),(350,20,3.25),(100,65,5),(300,65,5)])
 edge_bore(name,(0,80,0),A.Rotation(V(1,0,0),-90),[(100,-t/2,3.25),(300,-t/2,3.25)],20,'Deck_drawbolts')
 profile('CN_CNCLip',554,48,t,[(0,18),(30,18),(30,0),(50,0),(50,18),(504,18),(504,0),(524,0),(524,18),(554,18),(554,48),(0,48)])
 profile('CN_FitCoupon_Female',120,100,18,windows=[(39.85,29.85,58.15,70.15)],holes=[(90,50,3.25)],relieve=True)
 profile('CN_FitCoupon_Male',80,60,18,outline=[(0,0),(60,0),(60,10),(78,10),(78,50),(60,50),(60,60),(0,60)],holes=[(40,30,5)])
 (ROOT/'manufacturing/part_catalog.json').write_text(json.dumps(CAT,indent=2))
