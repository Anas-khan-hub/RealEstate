# District price trends: quarterly median SAR/sqm (residential and commercial) for every district in the site's district tables.
# Writes site/dtrend.json as {city: {district_ar: [[quarter, resi_median, resi_n, comm_median, comm_n], ...]}}.
# A median is only shown when it rests on at least MIN_N single-property sales.
import pandas as pd,json,sys
sys.path.insert(0,'work');from cities import CITIES
MIN_N=5
df=pd.read_pickle('work/moj.pkl');df=df[df.price>0]
CLS={'سكني':'R','تجاري':'C'}
df['u']=df.cls.map(CLS);df['ppsm']=df.price/df.area
df=df[(df.n==1)&df.area.between(30,200000)&df.ppsm.between(20,80000)&df.u.notna()&(df.q>='2020Q1')]
site=json.load(open('site/data3.json'))
keep={c['name']:{d[1] for d in c['districts']} for c in site['cities']}
out={}
for en,mj,rg in CITIES:
    c=df[(df.city==mj)&df.district.isin(keep.get(en,set()))]
    g=c.groupby(['district','q','u']).ppsm.agg(['median','size']).reset_index()
    cd={}
    for k,x in g.groupby('district'):
        rows={}
        for _,r in x.iterrows():
            row=rows.setdefault(r.q,[r.q,None,0,None,0]);i=1 if r.u=='R' else 3
            row[i+1]=int(r['size']);row[i]=round(float(r['median'])) if r['size']>=MIN_N else None
        s=[rows[q] for q in sorted(rows) if rows[q][1] is not None or rows[q][3] is not None]
        if len(s)>=2:cd[k]=s
    out[en]=cd;print(en,len(cd),'districts with a trend')
json.dump(out,open('site/dtrend.json','w'),ensure_ascii=False,separators=(',',':'))
