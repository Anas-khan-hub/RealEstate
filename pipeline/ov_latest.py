# Refresh ov.json price indices, construction cost and mortgages to the latest public releases.
import pandas as pd,json,sys
D='/tmp/srd/kapsarc/ods/'
K=pd.read_csv(D+'real-estate-indices-by-regions-2023-100.csv.gz');K=K[K.periodicity=='Quarterly'].copy()
K['q']=K.year.astype(str)+K.quarter;K['city']=K.city.replace({'Index Numbers':'Total'})
repi={}
for r,g in K.groupby('city'):
    p=g.pivot_table(index='q',columns='measure',values='value',aggfunc='first').sort_index()
    repi[r]=[[q,None if pd.isna(x.get('Index')) else round(float(x['Index']),2),None if pd.isna(x.get('YoY')) else float(x['YoY'])] for q,x in p.iterrows()]
def put(reg,q,yoy=None,idx=None):
    s=repi[reg];d={x[0]:x for x in s};ly=str(int(q[:4])-1)+q[4:]
    if idx is None and yoy is not None and ly in d and d[ly][1]:idx=round(d[ly][1]*(1+yoy/100),2)
    d[q]=[q,idx,yoy];repi[reg]=[d[k] for k in sorted(d)]
# GASTAT REPI releases: Q2 2026 (20 Jul) national +1.3%; Q3 2026 (20 Oct) national 105.1, +1.2%, regions named in the release
put('Total','2026Q2',1.3);put('Total','2026Q3',1.2,105.1)
for reg,y in [('Riyadh',4.6),('Northern Borders',12.0),('Madinah',0.3),('Aseer',-4.3),('Hail',-3.8),('Eastern Province',-3.7),('Al Jouf',-2.8)]:put(reg,'2026Q3',y)
S=pd.read_csv(D+'real-estate-price-index-by-sector-2023-100.csv.gz');S=S[(S.periodicity=='Quarterly')&(S.measure=='Index')].copy();S['q']=S.year.astype(str)+S.quarter
repis={k:[[q,round(float(v),2)] for q,v in S[S.sector==k].sort_values('q')[['q','value']].values] for k in ['Index number','Residential: Total','Commercial: Total']}
def sput(k,q,v):
    d=dict(map(tuple,repis[k]));d[q]=round(v,2);repis[k]=[[a,d[a]] for a in sorted(d)]
g=lambda k,q:dict(map(tuple,repis[k]))[q]
sput('Index number','2026Q2',g('Index number','2025Q2')*1.013);sput('Index number','2026Q3',105.1)
sput('Residential: Total','2026Q2',g('Residential: Total','2025Q2')*1.026);sput('Residential: Total','2026Q3',g('Residential: Total','2025Q3')*1.023)
c3=g('Commercial: Total','2025Q3')*0.98;sput('Commercial: Total','2026Q3',c3);sput('Commercial: Total','2026Q2',c3/0.997)
C=pd.read_csv(D+'construction-cost-indices-by-sector.csv.gz');C=C[(C.sector=='General Index')&(C.section=='General Index')]
cci=[[t,round(float(v),2)] for t,v in C.sort_values('date')[['date','value']].values]
cci+= [['2026-06',104.0],['2026-07',104.0],['2026-08',104.0],['2026-09',104.0],['2026-10',104.1],['2026-11',104.1]]
for f in sys.argv[1:]:
    o=json.load(open(f));o['repi']=repi;o['repis']=repis;o['cci']=cci
    m={x[0]:x for x in o['mort']}
    # SAMA Table 12f (Jan–Feb) + SAMA monthly data via Argaam (Mar–Sep); bank loans to individuals, SAR mn, excl. interest
    m['2026Q1']=['2026Q1',9005+8353+6400,round(6189+5371+4187,1)]
    m['2026Q2']=['2026Q2',None,round(6320+4370+5700,1)]
    m['2026Q3']=['2026Q3',None,round(5870+5870+5530,1)]
    o['mort']=[m[k] for k in sorted(m)]
    json.dump(o,open(f,'w'),ensure_ascii=False,separators=(',',':'))
print(repi['Total'][-5:],repi['Riyadh'][-4:]);print({k:v[-4:] for k,v in repis.items()});print(cci[-3:])
