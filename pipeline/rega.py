import pandas as pd,glob,re
def norm(f):
    d=pd.read_csv(f,header=0); cols=[c.strip().lstrip('﻿') for c in d.columns]
    d.columns=range(len(cols))
    m={}
    for i,c in enumerate(cols):
        if c=='السنة': m['year']=i
        elif c=='الربع' and 'qn' not in m: m['qn']=i
        elif c=='المدينة': m['city']=i
        elif c=='الحي': m['dist']=i
        elif c in('نوع العقار','النوع'): m['type']=i
        elif c in('تصنيف العقار','الاستخدام'): m['use']=i
        elif c.startswith('عدد'): m['count']=i
        elif c.startswith('مجموع سعر') or c.startswith('قيمة') or c.startswith('مجموع قيم'): m['value']=i
        elif c.startswith('المساحة') or c.startswith('مجموع المساحات'): m['area']=i
        elif c.startswith('متوسط سعر'): m['avg']=i
    o=pd.DataFrame({k:d[v] for k,v in m.items()})
    for k in ['city','dist','type','use']:
        if k in o: o[k]=o[k].astype(str).str.strip()
    for k in ['count','value','area','avg']:
        o[k]=pd.to_numeric(o[k].astype(str).str.replace(',',''),errors='coerce')
    o['file']=f.split('/')[-1]
    return o
a=pd.concat([norm(f) for f in glob.glob('data/rega/quarterlies/sales/*.csv')],ignore_index=True)
print(a.groupby('file').qn.first().head(3)); print(a.qn.unique()[:20])
a.to_pickle('work/rega_sales.pkl')
r=a[a.city=='الرياض']
print(r.groupby(['year','qn'])['count'].sum())
print(r.type.value_counts().head(20)); print(r.use.value_counts())
