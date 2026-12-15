import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from design import *
import FreeCAD as A
cat=json.loads((ROOT/'manufacturing/part_catalog.json').read_text());rec=sum([json.loads((ROOT/'reports'/f'{c}_instances.json').read_text()) for c in CONFIGS],[]);keys=sorted(set(r['part'] for r in rec if r['visible'] and r['part'] in cat));out={'parts':{},'parameter_tests':[]}
keys=sorted(set(keys+json.loads((ROOT/'manufacturing/fabrication_auxiliary.json').read_text())))
for k in keys:
 d=A.openDocument(str(ROOT/cat[k]['path']));d.recompute();b=d.getObject('Body');out['parts'][k]={'valid':b.Shape.isValid(),'solids':len(b.Shape.Solids),'unconstrained':[s.Name for s in d.Objects if s.TypeId=='Sketcher::SketchObject' and not s.FullyConstrained]}
 if k in ['MN_Shelf_Instrument','MN_Side_L']:
  for alias,delta in ([('Thickness',1),('Width',20)] if k=='MN_Shelf_Instrument' else [('Depth',10)]):
   old=d.Dims.get(alias);vol=b.Shape.Volume;d.Dims.set(alias,str(float(old)+delta));d.recompute();out['parameter_tests'].append(dict(part=k,parameter=alias,valid=b.Shape.isValid(),changed=abs(b.Shape.Volume-vol)>1));d.Dims.set(alias,str(old));d.recompute()
 A.closeDocument(d.Name)
(ROOT/'reports/source_validation.json').write_text(json.dumps(out,indent=2))
