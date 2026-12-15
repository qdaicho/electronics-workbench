import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from design import *
from build_assembly import build
import FreeCAD as A
d=A.newDocument("Printer")
o=d.addObject("Part::Box","Envelope");o.Label="Flashforge Adventurer 5M chassis";o.Length=363;o.Width=402;o.Height=448;d.recompute();d.saveAs(str(ROOT/"freecad/equipment/Printer.FCStd"));A.closeDocument(d.Name)
for c in CONFIGS:build(c)
build("Modular_Lab",ROOT/"freecad/Electronics_Workbench_Assembly.FCStd")
print("MONOLITHIC ASSEMBLIES COMPLETE")
