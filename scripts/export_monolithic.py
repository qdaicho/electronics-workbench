import sys,json,csv,runpy
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from design import ROOT,CONFIGS
import FreeCAD as A,Part
from export_manufacturing import dxf,svg
for script in ['export_exact_profiles.py','export_pockets.py']:
 runpy.run_path(str(ROOT/'scripts'/script),run_name='__main__')
cat=json.loads((ROOT/'manufacturing/part_catalog.json').read_text())
used=set()
for c in CONFIGS:
 records=json.loads((ROOT/'reports'/f'{c}_instances.json').read_text());counts=Counter(r['part'] for r in records if r['visible']);used.update(counts)
 with (ROOT/'manufacturing'/f'{c}_BOM.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['part','quantity','material','blank_width_mm','blank_depth_mm','thickness_mm','source'])
  for k,q in sorted(counts.items()):
   p=cat.get(k,{});w.writerow([k,q,p.get('material','purchased reference'),p.get('width',''),p.get('depth',''),p.get('thickness',''),p.get('path','assembly source')])
 if c=='Modular_Lab':default=counts
with (ROOT/'manufacturing/plywood_cut_list.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['part','quantity','blank_width_mm','blank_depth_mm','thickness_mm'])
 for k in sorted(used):
  p=cat.get(k,{})
  if p.get('material') in ['plywood','shell','peg']:
   w.writerow([k,default.get(k,0),p['width'],p['depth'],p['thickness']])
   assert p.get('actual_contours'),k
   (ROOT/'manufacturing/dxf'/f'{k}.dxf').write_text(dxf(p));(ROOT/'manufacturing/svg'/f'{k}.svg').write_text(svg(p,k))
metal=[('MN_PostBacker',4,'40 x 3 flat','140','Two9 mm bores; purchased or drilled flat backing plate'),('MN_UboltPlate',8,'64 x 50 x 3 plate','50','Two9 mm bores40 mm apart; prefer matched purchased U-bolt backing plates')]
with (ROOT/'manufacturing/metal_cut_list.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['part','quantity','stock','cut_length_mm','process']);w.writerows(metal)
for k,*_ in metal:
 d=A.openDocument(str(ROOT/cat[k]['path']));Part.export([d.Body],str(ROOT/'manufacturing/step'/f'{k}.step'));A.closeDocument(d.Name)
# Count only actual modeled structural material, not equipment reservation boxes.
d=A.openDocument(str(ROOT/'freecad/Electronics_Workbench_Assembly.FCStd'));wood=steel=0
for row in json.loads((ROOT/'reports/Modular_Lab_instances.json').read_text()):
 if not row['visible'] or row['group'] in ['Existing_Desk','PC_Station','Printer_Station','Filing_Cabinet']:continue
 k=row['part'];p=cat.get(k,{});v=d.getObject(row['name']).Shape.Volume
 if p.get('material') in ['plywood','shell','peg']:wood+=v
 if (p.get('material')=='hardware' and k!='VP_CNC_Mat') or k.startswith(('REF_Lean','REF_Mono')) or k=='REF_AntiTipPin':steel+=v
(ROOT/'reports/material_mass.json').write_text(json.dumps({'main_rack_plywood_kg_at_650':wood*650e-9,'main_rack_modeled_steel_kg_at_7850':steel*7850e-9,'excludes':'desk, equipment, rubber CNC mat, bins, PC/printer stations, unmodeled hardware; nominal threadless hardware geometry'},indent=2))
for doc in list(A.listDocuments().values()):A.closeDocument(doc.Name)
print('MONOLITHIC EXPORTS COMPLETE')
