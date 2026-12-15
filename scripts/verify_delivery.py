import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from design import ROOT
import FreeCAD as A
sys.path.append(A.getResourceDir()+'Mod/Assembly')
import Assembly,JointObject
results={}
for name,path in [('Master',ROOT/'freecad/Electronics_Workbench_Assembly.FCStd'),('Maximum_Storage',ROOT/'freecad/configurations/Maximum_Storage.FCStd'),('Open_Work',ROOT/'freecad/configurations/Open_Work.FCStd')]:
 d=A.openDocument(str(path));d.recompute();links=[o for o in d.Objects if o.TypeId=='App::Link'];before={o.Name:A.Placement(o.Placement) for o in links};status=d.Assembly.solve();d.recompute()
 results[name]=dict(links=len(links),unresolved=[o.Name for o in links if not o.LinkedObject],solver=status,max_translation_drift_mm=max((o.Placement.Base-before[o.Name].Base).Length for o in links),invalid_states=[o.Name for o in d.Objects if 'Invalid' in o.State])
 A.closeDocument(d.Name)
(ROOT/'reports/delivery_reopen.json').write_text(json.dumps(results,indent=2))
