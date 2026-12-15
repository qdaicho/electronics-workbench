import FreeCAD as A, Part, sys, json, math
from design import *
from generate_parts import DOCS, sheet
sys.path.append(A.getResourceDir()+'Mod/Assembly')
import Assembly, JointObject
V=A.Vector
R0=A.Rotation(); RX=A.Rotation(V(1,0,0),90)
# local long Z stock axis -> world X or Y
BEAM_X=A.Rotation(V(0,1,0),90); BEAM_Y=A.Rotation(V(1,0,0),-90)
LEFT=A.Rotation(V(0,1,0),V(0,0,1),V(1,0,0),'ZXY')
RIGHT=A.Rotation(V(0,-1,0),V(0,0,1),V(-1,0,0),'ZXY')
GROUPS=['Existing_Desk','Structural_Base_Frame','Rear_Wall','Left_Wall','Right_Wall','Vertical_Extensions','SKADIS_Panels','Instrument_Shelves','Monitor_Mount','PC_Station','Printer_Station','CNC3018_Station','Filing_Cabinet','Power_And_Cable_Management','Component_Storage','Equipment_Reference_Models','Fasteners_And_Connectors','Top_Cap','Nut_Cartridges','Anti_Tip_Interfaces']
BUILDS={}
def loadsrc(key):
 if key in DOCS:return DOCS[key][1]
 if key.startswith('REF_'):path=ROOT/'freecad/equipment'/(key[4:]+'.FCStd');obj='Envelope'
 else:
  cat=json.loads((ROOT/'manufacturing/part_catalog.json').read_text());path=ROOT/cat[key]['path'];obj='Body'
 doc=A.openDocument(str(path));DOCS[key]=(doc,doc.getObject(obj));return DOCS[key][1]

def build(config,output=None,access=False):
 cfg=CONFIGS[config];doc=A.newDocument('Workbench_'+config);doc.saveAs(str(output or ROOT/'freecad/configurations'/(config+'.FCStd')));params=dict(P);params['TierCount']=cfg['modules'];s=sheet(doc,params,'Layout')
 root=doc.addObject('Assembly::AssemblyObject','Assembly');root.Type='Assembly';jg=root.newObject('Assembly::JointGroup','Joints')
 sub={};records=[];joints=[]
 # Native nested assemblies, fixed at their own origins. Links have datum-based fixed joints within each assembly.
 for name in GROUPS:
  a=root.newObject('Assembly::AssemblyObject',name);a.Type='Assembly';a.newObject('Assembly::JointGroup',name+'_Joints');sub[name]=a
 base=doc.addObject('Part::Box','DeskTopSource');base.Length=P['DeskWidth'];base.Width=P['DeskDepth'];base.Height=P['DeskTopThickness'];base.Visibility=False
 anchor=None;subanchors={}
 def link(key,group,pos,rot=R0,label=None,visible=True):
  nonlocal anchor
  src=loadsrc(key) if isinstance(key,str) else key;a=sub[group];o=a.newObject('App::Link','Component');o.setLink(src);o.Label=label or (key if isinstance(key,str) else src.Label);o.LinkPlacement=A.Placement(V(*pos),rot)
  groupjoint=next(o for o in a.Group if o.TypeId=="Assembly::JointGroup")
  if group not in subanchors:
   g=groupjoint.newObject('App::FeaturePython','Grounded');JointObject.GroundedJoint(g,o);g.Visibility=False;subanchors[group]=o
  else:
   ref=subanchors[group]
   j=groupjoint.newObject('App::FeaturePython','Fixed');JointObject.Joint(j,0);j.Detach1=True;j.Detach2=True;j.Reference1=(ref,['','']);j.Reference2=(o,['','']);j.Placement1=ref.Placement.inverse().multiply(o.Placement);j.Placement2=A.Placement();j.Visibility=False;joints.append(j)
  o.Visibility=visible
  records.append(dict(name=o.Name,label=o.Label,part=key if isinstance(key,str) else src.Name,group=group,pos=list(pos),visible=visible))
  return o
 desk=link(base,'Existing_Desk',(0,0,P['DeskHeight']-P['DeskTopThickness']),label='Existing tabletop — thickness unmeasured')
 # Photo-based desk reference: separate hollow legs, folded aprons and underside channels.
 for xx in [0,P['DeskWidth']-P['DeskLegWidth']]:
  for yy in [0,P['DeskDepth']-P['DeskLegDepth']]:link('CL_DeskLeg','Existing_Desk',(xx,yy,0),label='Existing edge-aligned tubular steel leg — wall thickness assumed')
 railX=A.Rotation(V(0,1,0),V(0,0,1),V(1,0,0),'ZXY')
 railY=A.Rotation(V(1,0,0),V(0,0,-1),V(0,1,0),'ZXY')
 for yy in [0,P['DeskDepth']-20]:link('CL_Apron_Long','Existing_Desk',(P['DeskLegWidth'],yy,P['DeskHeight']-25-75),railX,label='Existing folded steel apron — provisional section')
 for xx in [0,P['DeskWidth']-20]:link('CL_Apron_Side','Existing_Desk',(xx,P['DeskLegDepth'],P['DeskHeight']-25),railY,label='Existing side apron — provisional section')
 for xx in [480,1024]:link('CL_Crossmember','Existing_Desk',(xx,20,P['DeskHeight']-25),railY,label='Existing underside channel — provisional position')
 base.Visibility=False
 # Root-level grounded desk subassembly and fixed subassembly origin joints.
 g=jg.newObject('App::FeaturePython','GroundedDesk');JointObject.GroundedJoint(g,sub['Existing_Desk']);g.Visibility=False
 for name,a in sub.items():
  if name=='Existing_Desk':continue
  j=jg.newObject('App::FeaturePython','FixedModule');JointObject.Joint(j,0);j.Detach1=True;j.Detach2=True;j.Reference1=(sub['Existing_Desk'],['','']);j.Reference2=(a,['','']);j.Placement1=A.Placement();j.Placement2=A.Placement();j.Visibility=False
 W=P['DeskWidth'];D=P['DeskDepth'];H=P['DeskHeight'];n=38.1;b=88.9;t=18;B=36
 FLIP=A.Rotation(V(-1,0,0),V(0,0,1),V(0,1,0),'ZXY')
 def cassette(name,surface,level):
  a=root.newObject('Assembly::AssemblyObject',name);a.Type='Assembly';a.newObject('Assembly::JointGroup',name+'_Joints');sub[name]=a
  a.addProperty('App::PropertyInteger','GridOffsetZ','Reconfigure');a.GridOffsetZ=0
  a.addProperty('App::PropertyInteger','StationOffset','Reconfigure');a.StationOffset=0
  a.addProperty('App::PropertyString','MountSurface','Reconfigure');a.MountSurface=surface
  a.addProperty('App::PropertyLength','NominalDeckLevel','Reconfigure');a.NominalDeckLevel=level
  a.addProperty('App::PropertyLength','CurrentDeckLevel','Reconfigure');a.setExpression('CurrentDeckLevel','NominalDeckLevel + GridOffsetZ * 40 mm')
  a.addProperty('App::PropertyString','ReconfigureNote','Reconfigure');a.ReconfigureNote='Unload; remove round-hole locking bolt, loosen3 keyhole bolts per carrier, lift20 mm. GridOffsetZ moves40 mm; StationOffset moves240 mm. Solve root and check clearances.'
  j=jg.newObject('App::FeaturePython','CassetteDatum');JointObject.Joint(j,0);j.Detach1=True;j.Detach2=True;j.Reference1=(sub['Existing_Desk'],['','']);j.Reference2=(a,['','']);j.Placement1=A.Placement();j.Placement2=A.Placement()
  j.setExpression('Placement1.Base.z',name+'.GridOffsetZ * Layout.GridPitch')
  j.setExpression('Placement1.Base.'+('x' if surface=='Rear' else 'y'),name+'.StationOffset * 240 mm');j.Visibility=False
  return name
 from monolithic_frame import frame
 frame(link,H)
 def spanning(name,level,tag,depth,bins=False):
  top=H+(718 if tag=='Machine' else level+18)
  g=cassette(name,'Flat_three_edge_bolted_shelf',top-H);sub[g].setEditorMode('StationOffset',1)
  sub[g].ReconfigureNote='Unload and support shelf. Remove eight M6 edge bolts from outside walls; withdraw the single shelf forward. Refit at matching40 mm rows. Cross-dowels are recessed within24 mm slab. Check all equipment clearances.'
  front=700-depth;nodes=[550,650] if tag=='Storage' else [350,650]
  link('MN_Shelf_'+tag,g,(27.3,front,top-24))
  leftrot=A.Rotation(V(1,0,0),V(0,0,1),V(0,-1,0),'ZXY')
  rightrot=A.Rotation(V(-1,0,0),V(0,0,1),V(0,1,0),'ZXY')
  rearrot=A.Rotation(V(0,-1,0),V(0,0,1),V(-1,0,0),'ZXY')
  for y in nodes:
   link('REF_MonoJointSide',g,(7,y,top-12),leftrot)
   link('REF_MonoJointSide',g,(1517,y,top-12),rightrot)
  for x in [180,570,960,1350]:link('REF_MonoJointSide',g,(x,720,top-12),rearrot)
  if bins:
   for i in range(15):link('REF_Component_Bin',g,(52+P['StoragePitch']*i,front+5,top))
  return g
 instruments=spanning('Cassette_Instruments',420,'Instrument',400)
 link('REF_Oscilloscope',instruments,(P['ScopeX'],P['ScopeY'],P['ScopeZ']))
 link('REF_Function_Generator',instruments,(P['GeneratorX'],P['GeneratorY'],P['GeneratorZ']))
 link('REF_Power_Strip','Power_And_Cable_Management',(80,635,H+345))
 cnc=spanning('Cassette_CNC_Rear',660,'Machine',380)
 for yy in ([335,495] if config=='Maximum_Storage' else [335]):
  for bx in [52+P['StoragePitch']*i for i in range(7)]+[822,917]:link('REF_Component_Bin',cnc,(bx,yy,H+718))
 link('VP_CNC_Mat',cnc,(1032,353,H+718));link('REF_CNC3018',cnc,(1032,353,H+721))
 for tier,level in enumerate(cfg['upper_levels']):spanning('Cassette_Upper_'+str(tier),level,'Storage',190,True)
 link('REF_Monitor','Monitor_Mount',(P['MonitorX'],P['MonitorY'],P['MonitorZ']))
 # Purchased/articulated monitor-arm envelope routes above the machine-storage deck.
 link('MonitorPlate','Monitor_Mount',(682,268,H+440),RX)
 arm=doc.addObject('Part::Box','MonitorArmSource');arm.Length=60;arm.Width=432;arm.Height=30;arm.Visibility=False
 link(arm,'Monitor_Mount',(732,268,H+750),label='Monitor arm overhead reach — adjustable envelope');arm.Visibility=False
 drop=doc.addObject('Part::Box','MonitorDropSource');drop.Length=60;drop.Width=8;drop.Height=270;drop.Visibility=False
 link(drop,'Monitor_Mount',(732,268,H+480),label='Monitor arm front drop — adjustable envelope');drop.Visibility=False
 link('REF_LED','Power_And_Cable_Management',(210,675,H+1000))
 # Suspended PC cradle: no new floor feet, same under-desk envelope as before.
 pc=link('REF_PC','PC_Station',(P['PCX'],P['PCY'],P['PCZ']))
 link('PCDeck','PC_Station',(1080,60,62))
 for xx in [1080,1402]:
  for yy in [80,620]:
   link('TT_PCHanger','PC_Station',(xx,yy,80));link('TT_PCHangerPlate','PC_Station',(xx-21,yy-17,H-P['DeskTopThickness']-4))
 # Approved printer / filing cabinet unit, retained at its original positions.
 def printer_station(x,y):
  g='Printer_Station'
  for xx in [x,x+650-n]:
   for yy in [y,y+750-b]:link('StationPost',g,(xx,yy,0))
  for yy in [y,y+750-b]:link('StationRail',g,(x+n,yy,800-b+n),BEAM_X)
  for xx in [x,x+650-n]:link('StationSideRail',g,(xx,y+n,800),BEAM_Y)
  link('MachineDeck',g,(x,y,800));link('StationRearBrace',g,(x,y+768,500),RX);link('StationSideBrace',g,(x-18,y,500),LEFT)
 printer_station(-780,0)
 link('REF_Printer','Printer_Station',(P['PrinterX'],P['PrinterY'],P['PrinterZ']));link('REF_Spool','Printer_Station',(-580,630,830))
 cabinet=link('REF_Filing_Cabinet','Filing_Cabinet',(P['CabinetX'],P['CabinetY'],P['CabinetZ']))
 zones=doc.addObject('App::DocumentObjectGroup','Clearance_Zones')
 def zone(name,pos,size):
  o=doc.addObject('Part::Box',name);o.Length,o.Width,o.Height=size;o.Placement.Base=V(*pos);zones.addObject(o);o.Visibility=False
  if A.GuiUp:o.ViewObject.Transparency=85
  return o
 zone('Knee_clearance',(150,0,0),(900,600,650));zone('Chair_access',(150,-900,0),(1100,900,1100))
 zone('Cabinet_drawers_open',(-690,-450,0),(406,500,686))
 zone('Scope_cables',(P['ScopeX'],433,H+438),(312,70,151));zone('Generator_cables',(P['GeneratorX'],596,H+438),(260,70,107))
 for a in sub.values():a.Visibility=True
 root.Visibility=True
 root.addProperty('App::PropertyString','LoadPath','Design');root.LoadPath='Four single-piece18 mm plywood panels: left, rear, right and top. Integral through-slot fields accept long plywood-compatible hooks. Solid side and rear lanes carry single24 mm flat shelves through eight edge bolts each, with no parts underneath. CNC locating tenons and16 removable furniture bolts join the shell. Four simple drop plates and eight square U-bolts attach to existing steel legs without drilling. Geometry only; loads and desk stability unverified.'
 doc.recompute();results={name:a.solve() for name,a in sub.items() if name in subanchors};results['ROOT']=root.solve();doc.recompute()
 path=output or ROOT/'freecad/configurations'/(config+'.FCStd');doc.saveAs(str(path))
 tag='CNC_Access' if access else config
 (ROOT/'reports'/(tag+'_instances.json')).write_text(json.dumps(records,indent=2));(ROOT/'reports'/(tag+'_solver.json')).write_text(json.dumps(results,indent=2))
 return doc
