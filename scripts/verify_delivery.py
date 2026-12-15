import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from design import ROOT
import FreeCAD as A
sys.path.append(A.getResourceDir()+'Mod/Assembly')
import Assembly,JointObject
results={}
for name,path in [('Modular_Lab',ROOT/'freecad/configurations/Modular_Lab.FCStd'),('Master',ROOT/'freecad/Electronics_Workbench_Assembly.FCStd'),('Maximum_Storage',ROOT/'freecad/configurations/Maximum_Storage.FCStd'),('Open_Work',ROOT/'freecad/configurations/Open_Work.FCStd')]:
 d=A.openDocument(str(path));d.recompute();links=[o for o in d.Objects if o.TypeId=='App::Link'];before={o.Name:A.Placement(o.Placement) for o in links};status=d.Assembly.solve();d.recompute()
 results[name]=dict(links=len(links),unresolved=[o.Name for o in links if not o.LinkedObject],solver=status,max_translation_drift_mm=max((o.Placement.Base-before[o.Name].Base).Length for o in links),invalid_states=[o.Name for o in d.Objects if 'Invalid' in o.State])
 assert d.Assembly.TypeId=='Assembly::AssemblyObject'
 bodies={o.LinkedObject.Document.FileName for o in links if o.LinkedObject.TypeId=='PartDesign::Body'}
 assert bodies=={str(p) for p in (ROOT/'freecad/parts').rglob('*.FCStd')}
 assert all(o.LinkedObject.Document.FileName.startswith(str(ROOT)) for o in links)
 cab,printer=[o.Shape.BoundBox for o in d.Filing_Cabinet.Group if o.TypeId=='App::Link']
 assert abs(printer.ZMin-cab.ZMax)<1e-6 and cab.XMin<printer.XMin<printer.XMax<cab.XMax and cab.YMin<printer.YMin<printer.YMax<cab.YMax
 results[name].update(part_design_sources=len(bodies),printer_gap_mm=printer.ZMin-cab.ZMax)
 A.closeDocument(d.Name)
(ROOT/'reports/delivery_reopen.json').write_text(json.dumps(results,indent=2))
