from pathlib import Path
import hashlib,json,zipfile
from design import ROOT
files=sorted(p for p in ROOT.rglob('*') if p.is_file() and 'development_history' not in p.parts and '__pycache__' not in p.parts and p.suffix not in ['.FCBak','.pyc'] and p.name!='manifest.json')
manifest={str(p.relative_to(ROOT)):dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in files}
(ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2))
with zipfile.ZipFile(ROOT.parent/'electronics_workbench_monolithic.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in files+[ROOT/'manifest.json']:z.write(p,p.relative_to(ROOT.parent))
print('Packaged',len(files)+1,'files;',round((ROOT.parent/'electronics_workbench_monolithic.zip').stat().st_size/1e6,2),'MB')
