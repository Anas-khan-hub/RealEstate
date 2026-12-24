# Builds econ.json for the Economy page. Hand-entered figures come from the public sources named in "src".
import gzip,csv,json,sys
HIES=sys.argv[1]; CENSUS=sys.argv[2]; OUT=sys.argv[3:]
R=['Riyadh','Makkah','Eastern','Madinah','Asir','Jazan','Qassim','Tabuk','Hail','Al-Jouf','Najran','Northern Borders','Al-Baha']
popraw={ # GASTAT census 2022 backcast, 2010..2022 (via GLMM)
'Riyadh':'6,224,033 6,551,735 6,867,853 7,294,753 7,489,799 7,933,711 8,271,126 8,275,538 8,030,674 7,979,262 8,422,408 8,175,378 8,591,748',
'Makkah':'6,350,217 6,640,252 6,910,156 7,292,178 7,428,120 7,808,136 8,076,610 8,019,757 7,715,338 7,607,556 7,982,529 7,692,188 8,021,463',
'Eastern':'3,647,910 3,833,419 4,015,832 4,256,947 4,379,894 4,636,295 4,835,564 4,853,790 4,746,614 4,740,235 4,989,327 4,879,962 5,125,254',
'Madinah':'1,621,483 1,689,249 1,755,228 1,844,577 1,888,619 1,980,839 2,050,659 2,053,943 2,009,884 2,004,830 2,096,074 2,053,240 2,137,983',
'Asir':'1,469,841 1,529,057 1,588,898 1,666,269 1,713,764 1,796,865 1,863,056 1,879,189 1,863,690 1,876,328 1,958,677 1,943,532 2,024,285',
'Jazan':'1,062,495 1,102,242 1,141,642 1,193,895 1,223,724 1,277,892 1,319,680 1,326,914 1,310,678 1,315,117 1,370,141 1,355,099 1,404,997',
'Qassim':'1,034,755 1,075,381 1,114,675 1,166,736 1,192,307 1,246,088 1,285,600 1,285,836 1,261,835 1,260,269 1,310,168 1,289,032 1,336,179',
'Tabuk':'638,270 663,804 689,921 723,408 745,148 781,281 810,586 818,980 813,992 820,568 856,497 850,859 886,036',
'Hail':'528,426 550,595 573,231 602,279 621,248 652,630 678,308 686,058 682,111 688,236 719,987 715,422 746,406',
'Al-Jouf':'444,672 461,187 477,818 499,207 512,630 535,411 553,527 558,052 554,005 557,379 579,446 574,894 595,822',
'Najran':'423,831 442,261 460,802 484,876 499,520 525,201 545,958 551,172 545,320 548,237 574,344 567,533 592,300',
'Northern Borders':'270,097 280,731 291,604 305,467 314,614 329,475 341,532 345,347 343,630 346,525 361,607 359,411 373,577',
'Al-Baha':'262,457 271,954 281,201 293,412 299,886 312,558 321,992 322,779 318,510 319,257 331,305 327,833 339,174',
'Saudi Arabia':'23,978,487 25,091,867 26,168,861 27,624,004 28,309,273 29,816,382 30,954,198 30,977,355 30,196,281 30,063,799 31,552,510 30,784,383 32,175,224'}
pop={k:[int(x.replace(',','')) for x in v.split()] for k,v in popraw.items()}
assert all(len(v)==13 for v in pop.values())
assert abs(sum(pop[r][-1] for r in R)-pop['Saudi Arabia'][-1])<5, 'regions do not add up'
p24={'Riyadh':9541926,'Makkah':8763473,'Eastern':5673507,'Madinah':2329961,'Saudi Arabia':35300280} # DataSaudi / GASTAT 2024
# Jobs: workers registered with GOSI or civil service (excl. domestic workers). Q4 2023 GASTAT register (via GLMM); Q2 2026 DataSaudi
jobs23={'Riyadh':(1724737,5483811),'Makkah':(683297,2139069),'Eastern':(704381,2173316),'Madinah':(155816,430081),'Qassim':(126583,460620),'Asir':(164309,428413),'Jazan':(84142,219093),'Hail':(54179,170843),'Najran':(52049,160238),'Tabuk':(61228,155890),'Al-Jouf':(42251,99188),'Northern Borders':(27828,70301),'Al-Baha':(33452,69113)}
jobs26={'Riyadh':7672179,'Makkah':2365304,'Eastern':2554801,'Madinah':481573}
gosi={'q':['Q4 2024','Q1 2025','Q3 2025','Q4 2025'],'Riyadh':[5.91,6.1,6.5,6.9],'Eastern':[2.34,2.4,2.5,2.5],'Makkah':[2.15,2.19,2.2,2.2]} # mn, rounded as reported (Argaam / Okaz from GASTAT)
unemp={'Riyadh':[6.7,4.2],'Makkah':[7.0,7.3],'Eastern':[6.9,5.3],'Madinah':[12.2,9.5]} # Saudis: Q3 2022 (Saudi Gazette/GASTAT), Q2 2026 (DataSaudi)
# Card (POS) spending, thousand SAR, same 4 weeks: 17 Aug-13 Sep 2025 vs 16 Aug-12 Sep 2026 (SAMA weekly reports)
pos={'Riyadh':([4904817,5479487,5172061,4653174],[5127429,5498452,5532738,4869655]),
'Jeddah':([1770840,2197411,2110203,1849001],[1797653,2113142,2142310,1887713]),
'Dammam':([671800,771708,737222,663985],[712782,764041,762417,689961]),
'Makkah':([495666,610990,583811,506112],[534036,626142,614196,535599]),
'Madinah':([491266,624301,576840,496200],[519311,618065,592464,519346]),
'Al-Khobar':([411396,441497,418241,376903],[426431,437396,427123,384685]),
'Buraidah':([318238,378787,366234,318467],[345523,392099,403310,349392]),
'Taif':([335566,412915,351487,286122],[317949,384444,361229,300817]),
'Khamis Mushait':([318806,343562,316022,273808],[312584,325788,318679,265317]),
'Tabuk':([233896,306792,290155,240233],[221884,284579,284302,233637]),
'Hail':([191082,249620,233792,199045],[201511,248640,246041,210255]),
'Abha':([220486,221073,197860,167801],[225434,215221,199180,167186]),
'Najran':([141087,183471,170235,143173],[209881,180334,178414,147712]),
'Jazan':([156259,183349,180465,151280],[154332,171328,180237,151583]),
'Al-Jubail':([155927,175763,168849,149921],[156096,168356,164934,148532]),
'Al-Hofuf':([140642,161614,161532,140153],[147130,154998,157442,138588]),
'Al-Kharj':([113927,146331,135976,115859],[122744,146385,146099,123060]),
'Yanbu':([91461,131474,122617,103187],[94121,124516,123212,104206]),
'Saudi Arabia':([13407434,15795114,14945808,13108421],[14173199,15799402,15836298,13790379])}
posout={k:{'a':round(sum(a)/1e6,3),'b':round(sum(b)/1e6,3),'yoy':round((sum(b)/sum(a)-1)*100,1)} for k,(a,b) in pos.items()}
# HIES 2023 (GASTAT, via KAPSARC open data) — region names mapped
MAP={'Riyadh':'Riyadh','Makkah':'Makkah','Eastern Province':'Eastern','Madinah':'Madinah','Asir':'Asir','Jazan':'Jazan','Qassim':'Qassim','Tabuk':'Tabuk','Hail':'Hail','Al-Jouf':'Al-Jouf','Najran':'Najran','Northern Border':'Northern Borders','Al-Baha':'Al-Baha','Total':'Saudi Arabia'}
rows=list(csv.DictReader(gzip.open(HIES,'rt',encoding='utf-8-sig')))
inc={};mix={}
for x in rows:
  if x['region']=='' and x['coicop_divisions']: x['region']='Total'
  if x['nationality_of_household_head']!='Total' or x['region'] not in MAP or x['year']!='2023':continue
  if any(x[c] for c in ('age_group','educational_level','marital_status','type_of_dwelling','type_of_ownership','household_size','income_sources')):continue
  g=MAP[x['region']];v=float(x['value']);i=x['indicator'];c=x['coicop_divisions']
  d=inc.setdefault(g,{})
  if not c:
    if i=='Average Household Monthly Disposable Income':d['hh']=round(v)
    elif i=='Average Per-Capita Monthly Disposable Income':d['pc']=round(v)
    elif i=='Average Household Monthly Consumption Expenditure':d['cons']=round(v)
    elif i=='Median Household Monthly Disposable Income':d['med']=round(v)
  elif i=='Average Household Monthly Final Monetary Consumption Expenditure':
    mix.setdefault(g,{})[c]=round(v)
GRP={'Shops (food, clothes, furniture)':['Food and beverages','Clothing and footwear','Furnishings, household equipment and routine household maintenance','Tobacco'],
 'Housing and utilities':['Housing, water, electricity, gas and other fuels'],
 'Cars and transport':['Transport'],
 'Eating out and hotels':['Restaurants and accommodation services'],
 'Other services':['Education services','Health','Information and communication','Insurance and financial services','Personal care, social protection and miscellaneous goods and services','Recreation, sport and culture']}
mixg={g:[sum(m.get(c,0) for c in cs) for cs in GRP.values()] for g,m in mix.items()}
for g in list(inc)+list(mixg): assert g in inc and g in mixg and 'hh' in inc[g], g

# Census 2022 households by region (GASTAT), with average household size (10+ counted as 11)
AR={'الرياض':'Riyadh','مكة المكرمة':'Makkah','المنطقة الشرقية':'Eastern','المدينة المنورة':'Madinah','عسير':'Asir','جازان':'Jazan','القصيم':'Qassim','تبوك':'Tabuk','حائل':'Hail','الجوف':'Al-Jouf','نجران':'Najran','الحدود الشمالية':'Northern Borders','الباحة':'Al-Baha'}
hh={}
for x in csv.DictReader(open(CENSUS,encoding='utf-8-sig')):
  g=AR[x['المنطقة']];n=int(x['الأسر']);sz=11 if x['حجم السكن']=='10+' else int(x['حجم السكن']);v=hh.setdefault(g,[0,0,0]);v[0]+=n;v[1]+=n*sz
  if x['الجنسية']=='سعودي':v[2]+=n
T=[sum(v[i] for v in hh.values()) for i in range(3)];hh['Saudi Arabia']=T
hh={g:[v[0],round(v[1]/v[0],2),v[2]] for g,v in hh.items()}
out={'hh':hh,'R':R,'years':list(range(2010,2023)),'pop':pop,'p24':p24,'jobs23':jobs23,'jobs26':jobs26,'gosi':gosi,'unemp':unemp,'pos':posout,'inc':inc,'mixk':list(GRP),'mix':mixg,
 'natinc':[['2013',10723],['2018',11984],['2023',11839]]}
for o in OUT: json.dump(out,open(o,'w'),separators=(',',':'))
print(json.dumps(posout)[:900]);print(inc['Riyadh'],mixg['Riyadh'],inc['Saudi Arabia'])
