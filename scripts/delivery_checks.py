import sys,json,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import FreeCAD as A
from design import ROOT
r=ROOT;d=A.openDocument(str(r/'freecad/Electronics_Workbench_Assembly.FCStd'));d.recompute();rows=json.loads((r/'reports/Modular_Lab_instances.json').read_text());bb=A.BoundBox()
for row in rows:
 if row['visible'] and row['group'] not in ['Existing_Desk','PC_Station','Printer_Station','Filing_Cabinet']:bb.add(d.getObject(row['name']).Shape.BoundBox)
report={'rack_including_mounts_bounds_mm':[bb.XMin,bb.YMin,bb.ZMin,bb.XMax,bb.YMax,bb.ZMax]}
old=json.loads((r/'reports/approved_stations_baseline.json').read_text())
report['preserved_stations']={}
for g in ['PC_Station','Printer_Station','Filing_Cabinet']:
 sig=lambda arr:sorted((x['part'],tuple(x['pos'])) for x in arr if x['group']==g)
 report['preserved_stations'][g]=sig(rows)==sig(old)
for doc in list(A.listDocuments().values()):A.closeDocument(doc.Name)
dest=Path('/tmp/monolithic_final_portability_check');shutil.copytree(r/'freecad',dest/'freecad',dirs_exist_ok=True)
d=A.openDocument(str(dest/'freecad/Electronics_Workbench_Assembly.FCStd'));d.recompute();links=[o for o in d.Objects if o.TypeId=='App::Link']
report['copied_master']={'links':len(links),'unresolved':[o.Name for o in links if not o.LinkedObject],'sources_outside_copy':[o.Label for o in links if o.LinkedObject and not o.LinkedObject.Document.FileName.startswith(str(dest))]}
(r/'reports/delivery_checks.json').write_text(json.dumps(report,indent=2))
