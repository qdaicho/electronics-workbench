"""Design inputs in millimetres. No equipment placeholder is a confirmed measurement."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
P=dict(DeskWidth=1524,DeskDepth=762,DeskHeight=749.3,DeskTopThickness=25,DeskLegSize=25.4,DeskLegInset=50,
 LumberNarrow=38.1,LumberWide=88.9,PlywoodThickness=18,PegThickness=5.5,SlotWidth=5,SlotLength=15,SlotPitch=40,SlotOffset=20,PanelMargin=20,
 BaseModuleHeight=750,ExtensionModuleHeight=300,HalfModuleHeight=150,TallModuleHeight=450,ShelfWidth=420,ShelfDepth=370,ShelfSpacing=220,
 InstrumentRearClearance=70,InstrumentSideClearance=25,MonitorX=495.5,MonitorY=650,MonitorZ=1020,MonitorDepth=55,VESAPitch=100,
 BoltDiameter=8,BoltHole=9,PanelBoltHole=6.5,CutterDiameter=3.175,DogboneRadius=1.5875,FitAllowance=0.3,PanelStandoff=25,
 StoragePitch=100,CabinetX=-690,CabinetY=50,CabinetZ=0,DrawerExtension=500,PrinterX=-668.5,PrinterY=115.5,PrinterZ=686,
 CNCX=1660,CNCY=50,CNCZ=818,PCX=1120,PCY=100,PCZ=80,PCOrientation=0,MaxHeight=2300,CeilingHeight=2440,
 KneeWidth=900,KneeDepth=600,KneeHeight=650,ChairClearance=900,ServiceClearance=600,SheetWidth=1220,SheetLength=2440,NestGap=10,
 ScopeX=50,ScopeY=380,ScopeZ=988,GeneratorX=50,GeneratorY=300,GeneratorZ=1208,
 RackGap=35,EyeX=762,EyeY=-150,EyeZ=1210)
# W,D,H, mass kg (-1 = unknown), provenance
E={
'PC':(254,508,508,-1,'User dimensions; upright; mass unknown'),
'Printer':(363,402,448,10.8,'Adventurer 5M chassis excluding spool'),
'Monitor':(533,55,330,-1,'User width/height; depth and VESA unconfirmed'),
'Oscilloscope':(312,133,151,2.6,'SDS824X-HD; Siglent SDS800X HD datasheet'),
'Function_Generator':(260,296,107,-1,'SDG1022X Plus; user provisional'),
'CNC3018':(400,330,240,-1,'User typical variant; moving envelope unconfirmed'),
'Filing_Cabinet':(406,533,686,-1,'User measured'),
'SSA3021X_Plus':(393,116.5,207,4.4,'Siglent published dimensions; optional'),
'DSG815':(350,350,150,-1,'SPACE RESERVATION ONLY; measure actual unit'),
'HF2LI':(450,450,100,-1,'SPACE RESERVATION ONLY; measure actual unit'),
'Keysight_VNA':(500,500,250,-1,'SPACE RESERVATION ONLY; model unknown'),
'NI_USB6009':(81.8,85.1,23.2,0.084,'NI USB-6009 specification with connectors'),
'Soldering_Station':(200,220,130,-1,'Adjustable reservation; measure'),
'Hot_Air':(200,240,160,-1,'Optional adjustable reservation; measure'),
'Bench_PSU':(220,300,160,-1,'Optional adjustable reservation; measure'),
'DMM':(100,200,50,-1,'Adjustable reservation; measure'),
'Power_Strip':(400,65,45,-1,'Certified purchased unit reservation'),
'LED':(1100,25,15,-1,'Purchased low voltage task light reservation'),
'Keyboard':(450,150,25,-1,'Adjustable reservation'),
'Component_Bin':(90,150,70,-1,'Purchased or printed bin reservation'),
}
CONFIGS={'Compact':dict(tiers=0,desk_mounted=True,storage_rows=1),'Standard':dict(tiers=1,desk_mounted=False,storage_rows=2),'Maximum_Storage':dict(tiers=2,desk_mounted=False,storage_rows=3)}
COLORS={'lumber':(0.20,0.24,0.27),'plywood':(0.76,0.61,0.40),'peg':(0.72,0.76,0.76),'hardware':(0.45,0.48,0.52),'equipment':(0.28,0.32,0.36)}

# Revision 2: tabletop-supported surround; approved printer/cabinet remains unchanged.
P.update(BearingWidth=80,FootThickness=18,TablePostLeft=20,TablePostRight=1465.9,TablePostFront=20,TablePostRear=653.1,MonitorX=365,MonitorY=558,MonitorZ=1040,ScopeX=115,ScopeY=300,ScopeZ=998,GeneratorX=100,GeneratorY=220,GeneratorZ=1218,CNCX=964,CNCY=217,CNCZ=825.3,CNCBayX=904,CNCBayY=162,CNCBayWidth=520,CNCBayDepth=450,CNCBayHeight=450,CNCTrayTravel=140,CNCTravel=0)
CONFIGS={"Compact":dict(tiers=0,base_height=650,storage_rows=0),"Standard":dict(tiers=0,base_height=750,storage_rows=1),"Maximum_Storage":dict(tiers=1,base_height=750,storage_rows=2)}
COLORS["polycarbonate"]=(0.62,0.82,0.88)

P["ShelfDepth"]=348

# Revision 3: clean desktop, minimum 1 ft clear height, modular 5 ft rack.
P.update(VerticalAllowance=1524,MinimumWorkingClearance=304.8,FootThickness=8,FootWidth=80,FootDepth=120,ModuleHeight=300,InstrumentShelfLevel=400,CNCStorageLevel=620,MonitorX=495.5,MonitorY=560,MonitorZ=1079.3,ScopeX=160,ScopeY=100,ScopeZ=1167.3,GeneratorX=1050,GeneratorY=100,GeneratorZ=1167.3,CNCX=984,CNCY=115,CNCZ=1390.3,MaxHeight=2273.3,CeilingHeight=2273.3,PowerX=95,PowerY=60,PowerZ=1064.3)
CONFIGS={'Compact':dict(modules=3,upper_levels=[],bins=12),'Standard':dict(modules=4,upper_levels=[1020],bins=25),'Maximum_Storage':dict(modules=5,upper_levels=[1020,1200,1400],bins=51)}

# Revision4: continuous CNC plywood shell, no structural layer splices.
P.update(ShellThickness=18,ShellHeight=1500,FootSize=90,FootThickness=18,SideDepth=762,FrontReturnY=40,RearPanelY=704,JointClearance=0.3,CrossDowelDiameter=10,BoltClearance=6.5,InstrumentLevel=400,CNCStorageLevel=620,UpperShelfDepth=224,UpperShelfFront=480,MaxHeight=2249.3,CeilingHeight=2273.3)
CONFIGS={'Compact':dict(height=1120,upper_levels=[1020],bins=26,modules=1),'Standard':dict(height=1320,upper_levels=[1020,1220],bins=40,modules=1),'Maximum_Storage':dict(height=1500,upper_levels=[1020,1220,1420],bins=54,modules=1)}
COLORS['plywood']=(0.76,0.63,0.45)
COLORS['shell']=(0.22,0.29,0.33)

P.update(CNCStorageLevel=630,CNCZ=1400.3)

P["MaxHeight"]=2273.3

# Revision5: capped structural shell, interchangeable carriers and recessed accessory bays.
P.update(ShellHeight=1470,FootThickness=36,SideInset=9,SideInner=27,RearPanelY=695,FrontReturnY=21,GridPitch=40,GridStart=360,GridEnd=1440,CarrierWidth=120,CarrierHeight=160,CarrierThickness=18,CarrierDrop=20,CarrierBoltPitch=80,NutCartridgeThickness=9,AccessoryFaceThickness=5.5,AccessoryBackClearance=21.5,CapBottom=1470,CapSkin=6,CapCore=36,CapHeight=48,ScopeZ=1187.3,GeneratorX=1010,GeneratorZ=1187.3,CNCStorageLevel=660,CNCZ=1430.3,InstrumentLevel=420,PowerY=40,PowerZ=1089.3)
CONFIGS={'Modular_Lab':dict(height=1470,upper_levels=[940,1140,1340],upper_widths=[440,440,440],left_levels=[740,940],bins=48,modules=1),'Maximum_Storage':dict(height=1470,upper_levels=[940,1140,1340],upper_widths=[1400],left_levels=[740,940],bins=54,modules=1),'Open_Work':dict(height=1470,upper_levels=[1140,1340],upper_widths=[880,440],left_levels=[900],bins=32,modules=1)}
SIDE_COLS=[110,190,350,430,590,670]
REAR_COLS=[100,180,340,420,580,660,820,900,1060,1140,1300,1380]
GRID_ROWS=list(range(360,1441,40))
CARTRIDGES=[(340,240),(580,240),(820,240),(1060,240),(1300,160)]

P["CarrierHeight"]=200

P["MonitorZ"]=1059.3

# Revision 6: photo-corrected steel desk and no-drill leg attachment.
P.update(DeskLegInset=0,DeskLegWidth=25.4,DeskLegDepth=25.4,DeskTubeWall=1.5,ApronDepth=75,ApronThickness=1.5,ApronReturn=20,ClampPlateThickness=6,ClampPadThickness=2,ClampInsideWidth=27.4,ClampInsideLength=60,ClampRodDiameter=8,ClampStationSpacing=130)

P.update(ClampInsideWidth=32,ClampInsideLength=50)
CONFIGS['Modular_Lab']['upper_widths']=[880,440]

# Revision 7: all shelves mount to the rear wall and span the usable table width.
P.update(ScopeX=100,ScopeY=310,GeneratorX=1110,GeneratorY=310,MonitorY=215)
for c in CONFIGS.values():
 c['upper_widths']=[1400]
 c['left_levels']=[]

P.update(ScopeY=290,GeneratorY=290)
CONFIGS['Modular_Lab']['upper_levels']=[1060,1260]
CONFIGS['Maximum_Storage']['upper_levels']=[1060,1260]

P["MonitorY"]=195

# Revision8: shelves span reinforced left/right SKADIS docks.
P.update(SpanWidth=1450,SpanLeft=37,BeamDepth=50,BeamHeight=25,BeamWall=2,EndShoeThickness=3,DockTaperDrop=5.5,DockStudPitch=40)

P["StoragePitch"]=95

# Revision 9: regenerate mounts and matching assembly after changing this value.
P["MountBoltSpacing"]=280

# Revision 10: low-cost keyed plywood frame and shelves.
P.update(ScopeY=300, GeneratorY=300, LeanDeckWidth=1434, LeanBeamHeight=70, LeanDeckRear=695, LeanCncTop=718)

# Current grid. Dimensions are reference envelopes, not equipment ratings.
P.update(ScopeX=55,GeneratorX=1045,ScopeY=310,GeneratorY=310,CNCStorageLevel=678,CNCZ=1430.3,
         ClampStationSpacing=280,PowerY=635,PowerZ=1094.3,ShelfWidth=1469.4)
for config in CONFIGS.values():config['machine_top']=678
