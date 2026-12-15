import FreeCAD as A
V=A.Vector
LEFT=A.Rotation(V(0,1,0),V(0,0,1),V(1,0,0),'ZXY')
RX=A.Rotation(V(1,0,0),90)
R0=A.Rotation();MIRROR=A.Rotation(V(0,1,0),180)
SIDE_DOWN=A.Rotation(V(0,0,-1),V(1,0,0),V(0,-1,0),'ZXY')
BACK_DOWN=A.Rotation(V(0,0,-1),V(0,1,0),V(1,0,0),'ZXY')
def frame(link,H):
 for side,x in [('L',9),('R',1497)]:
  group='Left_Wall' if side=='L' else 'Right_Wall';mirror=side=='R';rot=MIRROR if mirror else R0
  link('MN_Side_'+side,group,(x,0,H),LEFT)
  for z in [100,420,740,1060,1380]:link('REF_MonoJointSide','Fasteners_And_Connectors',(1517 if mirror else 7,709,H+z+70),rot)
  for y in [200,560]:link('REF_MonoJointCap','Fasteners_And_Connectors',(1506 if mirror else 18,y,H+1517),SIDE_DOWN)
  for end,origin,cy,py in [('Front',-22,12.7,50),('Rear',674,749.3,740)]:
   link('MN_Clamp_'+end,'Structural_Base_Frame',(1526 if mirror else -20,origin,H-380),LEFT)
   link('MN_Spacer','Structural_Base_Frame',(1515 if mirror else -2,py-20,H+30),LEFT)
   link('MN_PostBacker','Fasteners_And_Connectors',(1494 if mirror else 27,py-20,H+30),LEFT)
   for z in [60,140]:link('REF_MonoPostBolt','Fasteners_And_Connectors',(1546 if mirror else -22,py,H+z),rot)
   link('MN_LegPad','Structural_Base_Frame',(1524 if mirror else -2,cy-12.7,H-364),LEFT)
   for z in [-350,-130]:
    link('REF_MonoUbolt','Fasteners_And_Connectors',(1524 if mirror else 0,cy,H+z),rot)
    link('REF_MonoUNuts','Fasteners_And_Connectors',(1524 if mirror else 0,cy,H+z),rot)
    link('MN_UboltPlate','Fasteners_And_Connectors',(1544 if mirror else -23,cy-32,H+z-25),LEFT)
 link('MN_Back','Rear_Wall',(9,718,H),RX)
 link('MN_Top','Top_Cap',(0,0,H+1497))
 for x in [450,1074]:link('REF_MonoJointCap','Fasteners_And_Connectors',(x,709,H+1517),BACK_DOWN)
