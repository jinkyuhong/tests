"""GIR 지역 온실가스 인벤토리(CO2eq, 부문별)를 국가 인벤토리의 부문별 기체 비율로 CO2·CH4로 나눔 → 대기 역산(대시보드)과 비교
입력: reference/gir/regional_csv/*.csv (extract_gir_regional.py), reference/gir/national_1990_2024/*06지침*.xlsx, data/sido_data.json
출력: reports/regional_compare/sido_gir_vs_inversion.csv
가정: 같은 부문 안의 기체 구성(CO2·CH4·N2O·F-gas 비율)은 지역과 관계없이 국가 값과 같음. 직접배출, 수송은 VKT 기준, LULUCF 제외."""
import csv, glob, json, os, re, openpyxl, collections
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
YRS=list(range(2015,2021))
# 지역 통계의 말단 부문(세부 항목)
SECT=[('에너지','A. 연료연소','1.'),('에너지','A. 연료연소','2.'),('에너지','A. 연료연소','3.'),('에너지','A. 연료연소','4.'),('에너지','A. 연료연소','5.'),
      ('에너지','B. 탈루','1.'),('에너지','B. 탈루','2.'),
      ('산업공정','','A.'),('산업공정','','B.'),('산업공정','','C.'),('산업공정','','D.'),('산업공정','','E.'),('산업공정','','F.'),('산업공정','','G.'),
      ('농업','','A.'),('농업','','B.'),('농업','','C.'),('농업','','D.'),('농업','','E.'),('농업','','F.'),('농업','','G.'),('농업','','H.'),
      ('폐기물','','A.'),('폐기물','','B.'),('폐기물','','C.'),('폐기물','','D.')]
def norm(s): return re.sub(r'\s+','',str(s))
# ── 국가 인벤토리: 시트별 같은 행 구조 → 부문별 기체 비율
f=[x for x in glob.glob(f'{B}/reference/gir/national_1990_2024/*.xlsx') if '06' in x][0]
wb=openpyxl.load_workbook(f,read_only=True,data_only=True)
def table(sn):
    rows=list(wb[sn].iter_rows(values_only=True)); lab=lambda r: next((str(x) for x in r if x is not None),'')
    h=[r for r in rows if '연도' in lab(r)][0]; yi={y:h.index(y) for y in YRS}
    return [(lab(r),{y:(r[yi[y]] if isinstance(r[yi[y]],(int,float)) else 0.0) for y in YRS}) for r in rows]
T={g:table(g) for g in ['온실가스','CO2','CH4','N2O']}
SEC_HEAD={'에너지':'1.에너지','산업공정':'2.산업공정','농업':'3.농업','폐기물':'5.폐기물'}
def find_rows(tab):
    idx={}; L=[l for l,_ in tab]
    for sec,sub,code in SECT:
        i=next(k for k,l in enumerate(L) if norm(l).startswith(SEC_HEAD[sec]))
        if sub: i=next(k for k in range(i,len(L)) if norm(L[k]).startswith(norm(sub)))
        j=next(k for k in range(i+1,len(L)) if L[k]==L[k].lstrip() and norm(L[k]).startswith(code))
        idx[(sec,sub,code)]=j
    return idx
frac={}
for key,j in find_rows(T['온실가스']).items():
    for g in ['CO2','CH4']:
        jj=find_rows(T[g])[key]
        frac[(key,g)]={y:(T[g][jj][1][y]/T['온실가스'][j][1][y] if T['온실가스'][j][1][y] else 0.0) for y in YRS}
# ── 지역 통계(직접, VKT 기준) 말단 부문 값
def leaves(rows):        # rows: [(항목, {y:v})] 순서대로
    out={}; sec=None; sub=''
    for item,v in rows:
        n=norm(item)
        if n in('에너지','산업공정및제품생산','농업','LULUCF','폐기물'): sec={'산업공정및제품생산':'산업공정'}.get(n,n); sub=''; continue
        if sec=='에너지' and n.startswith(('A.연료연소','B.탈루')): sub='A. 연료연소' if n.startswith('A.') else 'B. 탈루'; continue
        m=re.match(r'^([A-Z1-9]\.)',n)
        if m and sec in SEC_HEAD: out[(sec,sub if sec=='에너지' else '',m.group(1))]=v
    return out
D=json.load(open(f'{B}/data/sido_data.json',encoding='utf-8'))
res=[]
for s_i,s in enumerate(D['sido']):
    rows=[]
    for r in csv.DictReader(open(f'{B}/reference/gir/regional_csv/{s["short"]}.csv',encoding='utf-8-sig')):
        if r['기초']=='광역' and r['구분']=='직접': rows.append((r['항목'],{y:float(r[str(y)] or 0) for y in YRS}))
    lv=leaves(rows); tot={r[0]:r[1] for r in rows}
    for y in YRS:
        co2=sum(lv[k][y]*frac[(k,'CO2')][y] for k in lv if (k,'CO2') in frac)
        ch4=sum(lv[k][y]*frac[(k,'CH4')][y] for k in lv if (k,'CH4') in frac)
        q=D['quarterly'][str(y)]
        inv_co2=sum(q['co2']['emis'][k][s_i] for k in range(4))/4/1e3; inv_ch4=sum(q['ch4']['emis'][k][s_i] for k in range(4))/4*28/1e3
        res.append([s['short'],s['code'],y,round(tot['총배출량'][y],1),round(co2,1),round(ch4,1),round(inv_co2,1),round(inv_ch4,1)])
os.makedirs(f'{B}/reports/regional_compare',exist_ok=True)
with open(f'{B}/reports/regional_compare/sido_gir_vs_inversion.csv','w',newline='',encoding='utf-8-sig') as fo:
    w=csv.writer(fo); w.writerow(['sido','code','year','GIR_direct_total_GgCO2eq','GIR_CO2_est_Gg','GIR_CH4_est_GgCO2eq','inversion_CO2_Gg','inversion_CH4_GgCO2eq']); w.writerows(res)
    w.writerow(['# GIR 2025 지역 온실가스 인벤토리(직접배출, 수송 VKT 기준, LULUCF 제외)를 2026년 국가 인벤토리의 부문별 기체 비율로 CO2·CH4 추정. 역산 = 대시보드 시도 값(연평균, CH4 GWP 28)'])
tot=collections.defaultdict(lambda:[0]*5)
for r in res:
    t=tot[r[2]]; 
    for k,v in enumerate(r[3:]): t[k]+=v
for y in YRS: print(y,'GIR total %.1f | CO2 est %.1f | CH4 est %.1f | inv CO2 %.1f | inv CH4 %.1f'%tuple(x/1e3 for x in tot[y]))
for r in res:
    if r[2]==2020: print(r)
