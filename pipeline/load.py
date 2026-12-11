import pandas as pd, glob, re, os
files=sorted(glob.glob('data/moj/sales/MOJ-Sales-20*.csv*'))
dfs=[]
for f in files:
    d=pd.read_csv(f,dtype=str)
    d.columns=[c.strip().lstrip('﻿') for c in d.columns]
    if 'رقم مرجعي' in d.columns:  # 2023Q1 schema
        d=pd.DataFrame({'region':d['المنطقة'],'city':d['المدينة'],'district':d['الحي'].str.replace('حي/','',regex=False),
          'ref':d['رقم مرجعي'],'date':d['التاريخ'],'cls':d['تصنيف العقار'],'ptype':d['نوع العقار'],'n':d['عدد العقارات'],
          'price':d['السعر بالريال السعودي'],'area':d['المساحة']})
    else:
        dist=d['المدينة / الحي'].fillna('')
        d=pd.DataFrame({'region':d['المنطقة'],'city':d['المدينة'],'district':dist.str.split('/',n=1).str[-1],
          'ref':d['الرقم المرجعي للصفقة'],'date':d['تاريخ الصفقة ميلادي'],'cls':d['تصنيف العقار'],'ptype':None,'n':d['عدد العقارات'],
          'price':d['السعر'],'area':d['المساحة']})
    d['file']=os.path.basename(f)
    m=re.search(r'(20\d\d)-Q([1-4])',f)
    if m:
        qq=pd.to_datetime(d['date'].astype(str).str.strip(),format='mixed',errors='coerce').dt.to_period('Q').astype(str)
        share=(qq==m.group(1)+'Q'+m.group(2)).mean()
        if share<0.5:
            print('SKIPPED',os.path.basename(f),'- only',round(share*100),'% of rows are dated in its own quarter (looks like a duplicate of another file)');continue
    dfs.append(d)
df=pd.concat(dfs,ignore_index=True)
for c in ['price','area','n']:
    df[c]=pd.to_numeric(df[c].astype(str).str.replace(',','').str.strip(),errors='coerce')
df['date']=pd.to_datetime(df['date'].str.strip(),format='mixed',errors='coerce')
for c in ['region','city','district','cls']:
    df[c]=df[c].astype(str).str.strip()
df['q']=df['date'].dt.to_period('Q').astype(str)
b=len(df);df=df.drop_duplicates(subset=['ref','date','price','area']);print('removed duplicates',b-len(df))
df.to_pickle('work/moj.pkl')
print(df.shape); print(df['q'].value_counts().sort_index()); print(df['cls'].value_counts()); print(df.date.isna().sum())
