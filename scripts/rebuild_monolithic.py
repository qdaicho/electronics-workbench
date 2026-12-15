import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from design import *
from build_assembly import build
for c in CONFIGS:build(c)
build("Modular_Lab",ROOT/"freecad/Electronics_Workbench_Assembly.FCStd")
print("MONOLITHIC ASSEMBLIES COMPLETE")
