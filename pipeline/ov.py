# Time series for the Market overview page. Writes site/ov.json.
#  rent: average annual rent per lease (SAR) by city and type, REGA/Ejar. 2019-2024 from REGA city files, 2025+ from REGA district quarterlies (lease-weighted).
#  repi: GASTAT real estate price index by region (2023=100) and YoY %, via KAPSARC.
#  repis: GASTAT price index by sector (residential, commercial), national.
#  cci: GASTAT construction cost index, general (monthly), via KAPSARC.
#  mort: SAMA Table 12f, new residential mortgages to individuals: [period, contracts, SAR mn].
import pandas as pd,glob,json,sys,datetime
sys.path.insert(0,'work');from cities import CITIES
N=lambda s:str(s).strip().replace('أ','ا').replace('إ','ا').replace('ة','ه').replace('ى','ي')
TY={'شقة':'Apartment','فيلا':'Villa','محل':'Shop','مكتب':'Office'}
old=[]
for f in glob.glob('data/rega/Rental-indicators-for-*.csv'):
    d=pd.read_csv(f).iloc[:,:7];d.columns=['y','q','reg','city','type','n','avg'];old.append(d)
O=pd.concat(old);O['t']=O['type'].astype(str).str.split('-').str[0].str.strip().map(TY);O['cn']=O.city.map(N)
O['q']=O.y.astype(int).astype(str)+'Q'+O.q.astype(int).astype(str);O=O[O.t.notna()&(O.avg>0)]
new=[]
for f in glob.glob('data/rega/quarterlies/rental/*.csv'):
    d=pd.read_csv(f).iloc[:,:10];d.columns=['y','q','reg','city','dist','type','use','n','rent','rsqm'];new.append(d)
W=pd.concat(new)
for c in ['n','rent']:W[c]=pd.to_numeric(W[c].astype(str).str.replace(',',''),errors='coerce')
W['t']=W['type'].astype(str).str.strip().map(TY);W['cn']=W.city.map(N);W=W[W.t.notna()&(W.rent>0)&(W.n>0)]
W['q']=W.y.astype(int).astype(str)+'Q'+W.q.astype(int).astype(str);W['w']=W.n*W.rent
rent={}
for en,mj,rg in CITIES:
    k=N(rg);out={}
    for t in TY.values():
        a=O[(O.cn==k)&(O.t==t)].assign(w=lambda x:x.n*x.avg).groupby('q')[['w','n']].sum()
        b=W[(W.cn==k)&(W.t==t)].groupby('q')[['w','n']].sum()
        s={**{q:[r.w/r.n,int(r.n)] for q,r in a.iterrows() if r.n>0},**{q:[r.w/r.n,int(r.n)] for q,r in b.iterrows() if r.n>0}}
        out[t]=[[q,round(v[0]),v[1]] for q,v in sorted(s.items()) if v[1]>=20]
    rent[en]=out
K=pd.read_csv('data/kapsarc/KAPSARC-RE-Index-Regions-2023base.csv',sep=';');K=K[K.periodicity=='Quarterly']
K['q']=K.year.astype(str)+K.quarter.str.replace('Q','Q')
repi={}
for r,g in K.groupby('city'):
    p=g.pivot_table(index='q',columns='measure',values='value',aggfunc='first').sort_index()
    repi[r]=[[q,None if pd.isna(x.get('Index')) else round(float(x['Index']),2),None if pd.isna(x.get('YoY')) else float(x['YoY'])] for q,x in p.iterrows()]
S=pd.read_csv('data/kapsarc/KAPSARC-RE-Price-Index-2023base.csv',sep=';');S=S[(S.periodicity=='Quarterly')&(S.measure=='Index')]
S['q']=S.year.astype(str)+S.quarter
repis={k:[[q,round(float(v),2)] for q,v in S[S.sector==k].sort_values('q')[['q','value']].values] for k in ['Index number','Residential: Total','Commercial: Total'] if (S.sector==k).any()}
C=pd.read_csv('data/kapsarc/KAPSARC-Construction-Cost-Index.csv',sep=';')
cci=[[t,round(float(v),2)] for t,v in C[C.general_index_sector_and_section=='General Index'].sort_values('time_period')[['time_period','index']].values]
import csv
mort=[]
for r in csv.reader(open('data/sama/SAMA-Table-12f.csv',encoding='utf-8-sig')):
    r=r+['']*8
    try:p=float(r[0]);n=float(r[2]);v=float(r[6])
    except:continue
    d=datetime.date(1899,12,30)+datetime.timedelta(days=int(p));mort.append([d.isoformat()[:7],int(n),round(v,1)])
# keep the monthly block only (annual totals come first, dated 31 Dec), then sum complete quarters
mo=[];seen=False
for i,m in enumerate(mort):
    if i and m[0]<mort[i-1][0]:seen=True
    if seen:mo.append(m)
if not mo:mo=mort
mq={}
for m in mo:
    y,mm=m[0].split('-');q=y+'Q'+str((int(mm)-1)//3+1);a=mq.setdefault(q,[0,0,0]);a[0]+=1;a[1]+=m[1];a[2]+=m[2]
mort=[[q,a[1],round(a[2],1)] for q,a in sorted(mq.items()) if a[0]==3]
json.dump({'rent':rent,'repi':repi,'repis':repis,'cci':cci,'mort':mort},open('site/ov.json','w'),ensure_ascii=False,separators=(',',':'))
print('rent cities',len(rent),'repi regions',list(repi),'sectors',list(repis),'cci',len(cci),'mort',mort[:3],mort[-3:])
