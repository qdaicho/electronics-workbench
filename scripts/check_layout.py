"""Check changed interfaces and usable rectangle on each saved layout."""
import FreeCAD as A, Part,sys,json,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from design import ROOT,CONFIGS
sys.path.append(A.getResourceDir()+'Mod/Assembly')
import Assembly,JointObject
results={};cache={}
for c in CONFIGS:
 d=A.openDocument(str(ROOT/'freecad/configurations'/(c+'.FCStd')));d.recompute()
 rows=json.loads((ROOT/'reports'/(c+'_instances.json')).read_text())
 items=[(r,d.getObject(r['name']).Shape) for r in rows if r['visible']]
 def changed(r):
  return r['group'].startswith('Cassette_') or r['part'].startswith(('MN_Clamp','MN_LegPad','MN_Ubolt','REF_MonoU'))
 def overlaps(a,b):
  return all(min(getattr(a,i+'Max'),getattr(b,i+'Max'))-max(getattr(a,i+'Min'),getattr(b,i+'Min'))>.001 for i in 'XYZ')
 hits=[];tested=0
 for (r,a),(s,b) in itertools.combinations(items,2):
  if not(changed(r) or changed(s)) or not overlaps(a.BoundBox,b.BoundBox):continue
  key=tuple((x['part'],tuple(x['pos'])) for x in (r,s))
  if key not in cache:cache[key]=a.common(b).Volume
  tested+=1
  if cache[key]>1:hits.append([r['label'],s['label'],cache[key]])
 clear=Part.makeBox(1430,700,304.8,A.Vector(47,0,749.3))
 intrusions=[r['label'] for r,a in items if overlaps(a.BoundBox,clear.BoundBox) and a.common(clear).Volume>1]
 results[c]=dict(changed_pairs_with_overlapping_bounds=tested,interferences_over_1mm3=hits,clear_1430x700x304_8_intrusions=intrusions,bin_count=sum(r['part']=='REF_Component_Bin' for r,a in items),optional_instrument_spaces=sum('optional clearance' in r['label'] for r,a in items))
 (ROOT/'reports/layout.json').write_text(json.dumps(results,indent=2))
 A.closeDocument(d.Name)
