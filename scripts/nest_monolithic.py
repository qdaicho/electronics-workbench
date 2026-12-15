from collections import Counter
import json,csv
from design import ROOT
cat=json.loads((ROOT/'manufacturing/part_catalog.json').read_text());rec=json.loads((ROOT/'reports/Modular_Lab_instances.json').read_text());qty=Counter(r['part'] for r in rec if r['visible'] and r['group']!='Existing_Desk')
W,H,G=1219,2438,10;free={18:[],24:[]};rows=[]
def new(t):free[t].append([(10,10,W-20,H-20)]);return len(free[t])-1
def put(t,sn,k,i,w,h,x,y,rot):
 pw,ph=w+G,h+G;out=[]
 for fx,fy,fw,fh in free[t][sn]:
  if x>=fx+fw or x+pw<=fx or y>=fy+fh or y+ph<=fy:out.append((fx,fy,fw,fh));continue
  if x>fx:out.append((fx,fy,x-fx,fh))
  if x+pw<fx+fw:out.append((x+pw,fy,fx+fw-x-pw,fh))
  if y>fy:out.append((fx,fy,fw,y-fy))
  if y+ph<fy+fh:out.append((fx,y+ph,fw,fy+fh-y-ph))
 out=list(set(out));free[t][sn]=[a for a in out if not any(a!=b and a[0]>=b[0] and a[1]>=b[1] and a[0]+a[2]<=b[0]+b[2] and a[1]+a[3]<=b[1]+b[3] for b in out)]
 rows.append(dict(stock=f'{t}mm_4x8',sheet=sn+1,part=k,instance=i,x_mm=x,y_mm=y,width_mm=w,height_mm=h,rotate90=rot))
for k in ['MN_Side_L','MN_Side_R','MN_Top']:
 p=cat[k];w,h=p['width'],p['depth'];rot=w>h;w,h=(h,w) if rot else (w,h);sn=new(18);put(18,sn,k,0,w,h,10,10,rot)
others=[]
for k,q in qty.items():
 if k in ['MN_Side_L','MN_Side_R','MN_Top','MN_Back'] or k not in cat or cat[k]['material'] not in ['plywood','shell','peg']:continue
 p=cat[k];t=18 if p['thickness']==11 else p['thickness'];assert t in [18,24],(k,t)
 for i in range(q):others.append((k,i,t,p['width'],p['depth']))
for k,i,t,w,h in sorted(others,key=lambda v:(-max(v[3:]),-v[3]*v[4])):
 rot=w>h;w,h=(h,w) if rot else (w,h);options=[]
 for sn,rects in enumerate(free[t]):
  for x,y,fw,fh in rects:
   if w<=fw and h<=fh:options.append(((min(fw-w,fh-h),max(fw-w,fh-h),sn),sn,x,y))
 if options:_,sn,x,y=min(options)
 else:sn=new(t);x=y=10
 assert w<=W-20 and h<=H-20,(k,w,h)
 put(t,sn,k,i,w,h,x,y,rot)
p=cat['MN_Back'];rows.append(dict(stock='18mm_5x5',sheet=1,part='MN_Back',instance=0,x_mm=4,y_mm=4,width_mm=p['width'],height_mm=p['depth'],rotate90=False))
for stock,sn in sorted(set((r['stock'],r['sheet']) for r in rows)):
 rr=[r for r in rows if (r['stock'],r['sheet'])==(stock,sn)];ww,hh,margin=(1524,1524,4) if stock.endswith('5x5') else (W,H,10)
 for i,a in enumerate(rr):
  assert a['x_mm']>=margin and a['y_mm']>=margin and a['x_mm']+a['width_mm']<=ww-margin and a['y_mm']+a['height_mm']<=hh-margin,a
  for b in rr[i+1:]:assert a['x_mm']+a['width_mm']+9.99<=b['x_mm'] or b['x_mm']+b['width_mm']+9.99<=a['x_mm'] or a['y_mm']+a['height_mm']+9.99<=b['y_mm'] or b['y_mm']+b['height_mm']+9.99<=a['y_mm'],(a,b)
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ww} {hh}"><rect width="{ww}" height="{hh}" fill="#fff8eb" stroke="black"/>'
 for a in rr:svg+=f'<rect x="{a["x_mm"]}" y="{a["y_mm"]}" width="{a["width_mm"]}" height="{a["height_mm"]}" fill="#d6b98d" stroke="#345"/><text x="{a["x_mm"]+3}" y="{a["y_mm"]+15}" font-size="12">{a["part"]} #{a["instance"]+1}</text>'
 (ROOT/'manufacturing/nesting'/f'plywood_{stock}_sheet_{sn}.svg').write_text(svg+'</svg>')
with (ROOT/'manufacturing/nesting/placements.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
report=dict(sheets={'18mm_4x8':len(free[18]),'18mm_5x5':1,'24mm_4x8':len(free[24])},total_sheets=sum(map(len,free.values()))+1,parts=len(rows),bounds_and_spacing_passed=True,stock_dimensions_mm={'4x8':[W,H],'5x5':[1524,1524]},margins_mm={'4x8':10,'5x5':4},notes='Full-height monolithic back requires square stock. Tight4 mm edge margin: verify actual usable sheet size, cutter clearance and hold-down. All shelves are single24 mm blanks.11 mm spacers faced from18 mm offcuts. Retained PC/printer wood included.')
(ROOT/'reports/nesting_validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
