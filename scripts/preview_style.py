import Part
import FreeCAD as App,FreeCADGui as Gui,sys,json,traceback,os,time,re
from pathlib import Path
from PySide import QtCore,QtWidgets
sys.path.insert(0,str(Path(globals().get('__file__',str(Path.cwd()/'scripts/preview.FCMacro'))).resolve().parent))
from design import ROOT,COLORS
sys.path.append(App.getResourceDir()+'Mod/Assembly')
import JointObject

def settle():
 for _ in range(25):
  QtWidgets.QApplication.processEvents();time.sleep(0.05)

def style(doc,records):
 for d in list(App.listDocuments().values()):
  if not d.FileName.startswith(str(ROOT)):continue
  for o in d.Objects:
   if o.TypeId=='PartDesign::Body':
    color=(.68,.65,.53) if d.Name.startswith('CL_Apron') else (.66,.69,.71) if d.Name.startswith('CL_DeskLeg') else COLORS.get(getattr(o,'MaterialName','equipment'),COLORS['equipment']);o.ViewObject.ShapeColor=color;o.Visibility=True
    for f in o.Group:
     if hasattr(f,'ViewObject'):f.Visibility=False
    o.Tip.Visibility=True;o.Tip.ViewObject.ShapeColor=color
    o.Origin.Visibility=False
    for datum in getattr(o.Origin,"OriginFeatures",[]):datum.Visibility=False
    if getattr(o,'MaterialName','')=='polycarbonate':o.ViewObject.Transparency=75;o.Tip.ViewObject.Transparency=75
   if o.TypeId=='Part::Box' and d!=doc:
    if d.FileName.find('/equipment/')<0:continue
    o.Visibility=True;o.ViewObject.ShapeColor=(0.12,0.16,0.19) if 'Printer' in d.Label or 'Monitor' in d.Label or 'PC' in d.Label else (0.22,0.42,0.50) if 'Component_Bin' in d.Label else (0.63,0.68,0.70)
 doc.DeskTopSource.ViewObject.ShapeColor=(.78,.75,.64)
 for o in doc.Objects:
  if o.TypeId=='Assembly::AssemblyObject':o.Visibility=True
  elif o.TypeId in ['Part::Box','App::Origin','Assembly::JointGroup']:o.Visibility=False
  elif o.TypeId=='App::FeaturePython':
   if hasattr(o,'JointType') and not hasattr(o.ViewObject.Proxy,'switch_JCS1'):
    vp=JointObject.ViewProviderJoint.__new__(JointObject.ViewProviderJoint);vp.attach(o.ViewObject);JointObject.ViewProviderJoint.__init__(vp,o.ViewObject)
   elif hasattr(o,'ObjectToGround') and not hasattr(o.ViewObject.Proxy,'app_obj'):
    vp=JointObject.ViewProviderGroundedJoint.__new__(JointObject.ViewProviderGroundedJoint);vp.attach(o.ViewObject);JointObject.ViewProviderGroundedJoint.__init__(vp,o.ViewObject)
   o.Visibility=False
 for r in records:
  o=doc.getObject(r['name']);o.Visibility=r['visible']
  if 'optional clearance' in r['label']:o.LinkedObject.ViewObject.ShapeColor=(0.12,0.46,0.51)
  if hasattr(o,'LinkVisibility'):o.LinkVisibility=r['visible']
 doc.recompute();App.setActiveDocument(doc.Name);Gui.activeDocument().activeView().viewAxonometric();Gui.activeDocument().activeView().fitAll();Gui.updateGui();settle()

def save_view(path):
 v=Gui.activeDocument().activeView();camera=v.getCamera()
 camera=re.sub(r'(\bheight\s+)([0-9.eE+-]+)',lambda m:m.group(1)+str(float(m.group(2))*1.3),camera)
 v.setCamera(camera);settle();v.saveImage(str(path),1800,1200,'White')

