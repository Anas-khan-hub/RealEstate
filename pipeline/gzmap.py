import json,re,difflib,sys
sys.path.insert(0,'work');from cities import CITIES;from names import D;from translit import tr
import os;G=os.environ.get('GZ','gz/sa/')
cities=json.load(open(G+'json/cities.json'));dists=json.load(open(G+'json/districts.json'))
GEO={f['properties']['district_id']:f['geometry'] for f in json.load(open(G+'geojson/districts.geojson'))['features']}
def N(s):
    s=str(s).strip();s=re.sub(r'^(حي|حى)\s+','',s)
    for a,b in [('أ','ا'),('إ','ا'),('آ','ا'),('ة','ه'),('ى','ي'),('ئ','ي'),('ؤ','و')]:s=s.replace(a,b)
    s=re.sub(r'\s+',' ',s).strip().rstrip('ء');s=re.sub(r'^ال','',s);return s.replace(' ال',' ')
IDX={}
for en,mj,rg in CITIES:
    ids={c['city_id'] for c in cities if N(c['name_ar']) in (N(mj),N(rg))}
    IDX[en]={N(d['name_ar']):d for d in dists if int(d['city_id']) in ids}
def look(city,ar):
    idx=IDX[city];k=N(ar);d=idx.get(k)
    if not d:
        mm=difflib.get_close_matches(k,list(idx),n=1,cutoff=0.86);d=idx[mm[0]] if mm else None
    return d
def name(city,ar):
    if ar in('أخرى','nan',''):return 'Other / unspecified','d',None
    d=look(city,ar)
    if d: return re.sub(r'\s*Dist\.?$','',d['name_en']).strip(),'g',d['district_id']
    if ar in D: return D[ar],'d',None
    return tr(ar),'t',None
def rdp(pts,eps):
    if len(pts)<3:return pts
    (x1,y1),(x2,y2)=pts[0],pts[-1];dx,dy=x2-x1,y2-y1;L=(dx*dx+dy*dy)**.5 or 1e-12
    dmax,i0=0,0
    for i,(x,y) in enumerate(pts[1:-1],1):
        dd=abs(dy*x-dx*y+x2*y1-y2*x1)/L
        if dd>dmax:dmax,i0=dd,i
    if dmax>eps:return rdp(pts[:i0+1],eps)[:-1]+rdp(pts[i0:],eps)
    return [pts[0],pts[-1]]
def poly(gid,eps=0.0006):
    g=GEO.get(int(gid))
    if not g:return None
    rings=g['coordinates'] if g['type']=='Polygon' else [p[0] for p in g['coordinates']]
    out=[]
    for r in rings[:3]:
        m=len(r)//2;s=rdp(r[:m+1],eps)[:-1]+rdp(r[m:],eps)
        if len(s)>=4: out.append([[round(x,4),round(y,4)] for x,y in s])
    return out or None
def centroid(gid):
    g=GEO.get(int(gid));r=(g['coordinates'][0] if g['type']=='Polygon' else g['coordinates'][0][0])
    return [round(sum(p[0] for p in r)/len(r),4),round(sum(p[1] for p in r)/len(r),4)]
