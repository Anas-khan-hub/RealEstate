import pandas as pd,numpy as np,json,glob,sys
sys.path.insert(0,'work'); from names import D; from cities import CITIES; from translit import tr
import gzmap
df=pd.read_pickle('work/moj.pkl'); df=df[df.price>0]
CLS={'سكني':'R','تجاري':'C','زراعي':'A','صناعي':'I'}
df['u']=df.cls.map(CLS).fillna('O'); df['ppsm']=df.price/df.area
df['ok']=(df.n==1)&df.area.between(30,200000)&df.ppsm.between(20,80000)
import os
if os.environ.get('CUR'):
    CUR=os.environ['CUR'].split(',')
else:
    _q=sorted(df.q.dropna().unique());CUR=_q[-3:]
PRV=[str(int(q[:4])-1)+q[4:] for q in CUR]
print('current quarters',CUR,'previous',PRV)
a=pd.read_pickle('work/rega_sales.pkl')
T={'أرض':'Land','قطعة أرض-سكنى':'Land','قطعة أرض-تجارى':'Land','فيلا':'Villa','شقة':'Apartment','دور':'Floor','دوبلكس':'Duplex'}
a['t']=a.type.map(T);a.loc[a.type=='قطعة أرض-سكنى','use']='سكني';a.loc[a.type=='قطعة أرض-تجارى','use']='تجاري'
a['q']=a.year.astype(int).astype(str)+'Q'+a.qn.astype(int).astype(str)
rs=[]
for f in glob.glob('data/rega/quarterlies/rental/*.csv'):
    d=pd.read_csv(f);d=d.iloc[:,:10];d.columns=['year','qn','region','city','dist','type','use','deals','rent','rentsqm'];rs.append(d)
R=pd.concat(rs)
for c in ['city','dist','type']:R[c]=R[c].astype(str).str.strip()
for c in ['deals','rent','rentsqm']:R[c]=pd.to_numeric(R[c].astype(str).str.replace(',',''),errors='coerce')
R['q']=R.year.astype(int).astype(str)+'Q'+R.qn.astype(int).astype(str)
RT={'شقة':'Apartment','فيلا':'Villa','دور':'Floor','دوبلاكس':'Duplex','استديو':'Studio'}
R['t']=R.type.map(RT);R=R[R.t.notna()&(R.rentsqm>0)]
R['w']=R.deals*R.rentsqm
N=lambda s:str(s).strip().replace('أ','ا').replace('إ','ا').replace('ة','ه').replace('ى','ي')
a['cn']=a.city.map(N);R['cn']=R.city.map(N)
out={'cities':[],'deals':[],'meta':{'cur':None,'prv':None}};GEOS={}
def med(s): return float(s.median()) if len(s)>=10 else None
for en,mj,rg in CITIES:
    c=df[df.city==mj]
    q=c.groupby('q').agg(deals=('price','size'),value=('price','sum'))
    for u in 'RC': q['m'+u]=c[c.ok&(c.u==u)].groupby('q').ppsm.median()
    q=q[q.index>='2020Q1']
    cc=c[c.q.isin(CUR)];pp=c[c.q.isin(PRV)]
    city={'name':en,'ar':mj,'q':[[k,int(r.deals),float(r.value),None if pd.isna(r.mR) else round(r.mR),None if pd.isna(r.mC) else round(r.mC)] for k,r in q.iterrows()],
      'deals':len(cc),'value':float(cc.price.sum()),'deals_prev':len(pp),'value_prev':float(pp.price.sum()),
      'mR':med(cc[cc.ok&(cc.u=='R')].ppsm),'mR0':med(pp[pp.ok&(pp.u=='R')].ppsm),'mC':med(cc[cc.ok&(cc.u=='C')].ppsm),'mC0':med(pp[pp.ok&(pp.u=='C')].ppsm)}
    b=c[c.q.isin(CUR)].price;city['buckets']=pd.cut(b,[0,5e5,1e6,2e6,5e6,2e7,1e13],labels=['<0.5M','0.5–1M','1–2M','2–5M','5–20M','20M+']).value_counts().sort_index().astype(int).to_dict()
    city['mix']=cc.groupby('u').price.agg(['size','sum']).reset_index().values.tolist()
    # REGA
    ra=a[(a.cn==N(rg))]
    city['rq']=[[k,int(v['count']),float(v['value'])] for k,v in ra.groupby('q')[['count','value']].sum().iterrows()]
    tt=ra[ra.t.notna()&(ra.use=='سكني')&(ra.area>0)&(ra.q>=PRV[-1])].groupby(['q','t'])[['count','value','area']].sum().reset_index()
    city['types']=[[r.q,r.t,int(r['count']),round(r.value/r.area)] for _,r in tt.iterrows()]
    rr=R[R.cn==N(rg)];rc=rr.groupby(['q','t']).agg(n=('deals','sum'),w=('w','sum')).reset_index()
    city['rent']=[[r.q,r.t,int(r.n),round(r.w/r.n)] for _,r in rc.iterrows()]
    lat=rr[(rr.q==rr.q.max())&(rr.t=='Apartment')].groupby('dist').agg(n=('deals','sum'),w=('w','sum'))
    rentd={k:round(v.w/v.n) for k,v in lat.iterrows() if v.n>=10}
    # districts
    ds=[]
    for k,g in c.groupby('district'):
        gc=g[g.q.isin(CUR)];gp=g[g.q.isin(PRV)]
        if len(gc)<12 or k in('nan',''):continue
        sp=g[g.ok&(g.u=='R')&(g.q>='2022Q1')].groupby('q').ppsm.agg(['median','size']);sp=sp[sp['size']>=6]['median']
        en_,src_,gid_=gzmap.name(en,k);ds.append([en_,k,len(gc),round(float(gc.price.sum())),med(gc[gc.ok&(gc.u=='R')].ppsm),med(gp[gp.ok&(gp.u=='R')].ppsm),med(gc[gc.ok&(gc.u=='C')].ppsm),rentd.get(k),[round(x) for x in sp.values],src_,gid_,len(gc[gc.ok&(gc.u=='R')]),gzmap.centroid(gid_) if gid_ else None])
    city['districts']=ds
    rec=c[c.q.isin(CUR[-2:])].sort_values('price',ascending=False).head(250)
    out['deals']+=[[x.date.strftime('%Y-%m-%d'),en,gzmap.name(en,x.district)[0],x.district,x.u,round(x.price),round(x.area),int(x.n) if x.n==x.n else 1] for x in rec.itertuples()]
    geo=[]
    for d_ in ds:
        if d_[10]:
            pg=gzmap.poly(d_[10])
            if pg: geo.append([d_[1],pg])
    known={d_[10] for d_ in ds if d_[10]}
    for k_,dd_ in gzmap.IDX[en].items():
        if dd_['district_id'] not in known:
            pg=gzmap.poly(dd_['district_id'],0.0009)
            if pg: geo.append([None,pg])
    GEOS[en]=geo
    out['cities'].append(city)
    print(en,len(ds),city['deals'],city['mR'],len(city['types']),len(city['rent']),len(rentd))
out['meta']={'cur':CUR,'prv':PRV}
s=json.dumps(out,separators=(',',':'),ensure_ascii=False,default=lambda o:None if o!=o else o)
s=s.replace('NaN','null');open('site/data3.json','w').write(s);print(len(s)//1024,'KB')
g=json.dumps(GEOS,separators=(',',':'),ensure_ascii=False);open('site/geo.json','w').write(g);print('geo',len(g)//1024,'KB')
