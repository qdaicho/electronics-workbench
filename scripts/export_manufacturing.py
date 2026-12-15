"""Export exact closed 2D cutting contours; millimetres, no tool compensation or G-code."""
import json,csv,math
from collections import Counter
from design import *
def csvfile(path,rows,fields):
 with open(path,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def contours(p):
 if "actual_contours" in p:return p["actual_contours"]
 w,d=p['width'],p['depth']; seg=[]
 pts=[(0,0),(w,0),(0,d)] if p['triangle'] else [(0,0),(w,0),(w,d),(0,d)]
 for a,b in zip(pts,pts[1:]+pts[:1]):seg.append(('LINE',*a,*b))
 for x1,y1,x2,y2 in p.get('windows',[]):
  seg.extend([('LINE',x1,y1,x2,y1),('LINE',x2,y1,x2,y2),('LINE',x2,y2,x1,y2),('LINE',x1,y2,x1,y1)])
 for x,y,r in p['holes']:seg.append(('CIRCLE',x,y,r))
 for x,y,sw,sl in p['slots']:
  r=sw/2;q=(sl-sw)/2
  seg.extend([('LINE',x-r,y-q,x-r,y+q),('ARC',x,y+q,r,0,180),('LINE',x+r,y+q,x+r,y-q),('ARC',x,y-q,r,180,360)])
 return seg

def dxf(p):
 out=['0','SECTION','2','HEADER','9','$INSUNITS','70','4','0','ENDSEC','0','SECTION','2','ENTITIES']
 for s in contours(p):
  typ=s[0];out+=['0',typ,'8','CUT']
  if typ=='LINE':
   for code,v in zip([10,20,11,21],s[1:]):out += [str(code),str(v)]
  else:
   for code,v in zip([10,20,40,50,51],s[1:]):out += [str(code),str(v)]
 out+=['0','ENDSEC','0','EOF'];return '\n'.join(out)+'\n'
def svg(p,label=''):
 w,d=p['width'],p['depth'];sh=[]
 for s in contours(p):
  if s[0]=='LINE':sh.append(f'<path d="M{s[1]},{s[2]} L{s[3]},{s[4]}"/>')
  elif s[0]=='CIRCLE':sh.append(f'<circle cx="{s[1]}" cy="{s[2]}" r="{s[3]}"/>')
  else:
   _,x,y,r,a,b=s;xa=x+r*math.cos(math.radians(a));ya=y+r*math.sin(math.radians(a));xb=x+r*math.cos(math.radians(b));yb=y+r*math.sin(math.radians(b));sh.append(f'<path d="M{xa},{ya} A{r},{r} 0 {1 if (b-a)%360>180 else 0} 1 {xb},{yb}"/>')
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{d}mm" viewBox="0 0 {w} {d}"><title>{label}; mm; contour centerlines</title><g transform="translate(0,{d}) scale(1,-1)" fill="none" stroke="black" stroke-width="0.15">'+''.join(sh)+'</g></svg>'
def run():
 import runpy
 runpy.run_path(str(ROOT/'scripts/export_monolithic.py'),run_name='__main__')
if __name__=='__main__':run()
