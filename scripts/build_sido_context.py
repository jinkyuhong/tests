"""시도별 맥락 지표 표: 역산(대시보드) CO2·CH4·NEE + GIR 지역 인벤토리 + GRDP·1인당 GRDP(국가데이터처 2024 지역소득 잠정 보도자료 부록)
출력: reference/sido_context.csv"""
import json,csv,glob,re,os
B=os.path.join(os.path.dirname(__file__),'..')
d=json.load(open(f'{B}/data/sido_data.json'))
names=[s['short'] for s in d['sido']]
txt=open('/tmp/grdp.txt',encoding='utf-8').read().splitlines()
def table(start_pat, n=18):
    i=[k for k,l in enumerate(txt) if start_pat in l][-1]
    out={}
    for l in txt[i:i+40]:
        m=re.match(r'\s*(\S+)\s+([\d,\s]+)$',l)
        if m and m.group(1) in names+['전국']:
            v=[float(x.replace(',','')) for x in m.group(2).split()]
            if len(v)==7: out[m.group(1)]=dict(zip(range(2018,2025),v))
        if len(out)==18: break
    return out
grdp=table('1. 지역내총생산 금액')      # 십억원
pc=table('○ 1인당 지역내총생산(명목)')  # 만원
gir={}
for f in glob.glob(f'{B}/reference/gir/regional_csv/*.csv'):
    for r in csv.DictReader(open(f,encoding='utf-8-sig')):
        if r['기초']=='광역':
            gir.setdefault(r['광역'],{})[(r['구분'],r['항목'])]={y:float(r[str(y)] or 0)/1000 for y in range(2010,2024)}
rows=[]
for y in (2018,2019,2020):
    q=d['quarterly'][str(y)]
    for i,n in enumerate(names):
        co2=sum(q['co2']['emis'][k][i] for k in range(4))/4/1e6
        ch4=sum(q['ch4']['emis'][k][i] for k in range(4))/4/1e3
        nee=sum(q['co2']['nee'][k][i] for k in range(4))/4/1e6
        pop=grdp[n][y]*1e9/(pc[n][y]*1e4)/1e4   # 만 명
        g=gir[n]
        rows.append(dict(연도=y,시도=n,역산_CO2_Mt=round(co2,2),역산_CH4_kt=round(ch4,1),역산_NEE_Mt=round(nee,2),
            GIR_직접총배출_MtCO2eq=round(g[('직접','총배출량')][y],2),GIR_직접순배출_MtCO2eq=round(g[('직접','순배출량')][y],2),
            GIR_에너지_Mt=round(g[('직접','에너지')][y],2),GIR_산림지_Mt=round(g[('직접','A. 산림지')][y],2),GIR_간접배출_Mt=round(g[('간접','간접배출량 합계')][y],2),
            GRDP_조원=round(grdp[n][y]/1000,2),일인당GRDP_만원=pc[n][y],추계인구_만명=round(pop,1),
            역산_1인당CO2_t=round(co2*1e6/(pop*1e4),1),GIR_1인당직접_t=round(g[('직접','총배출량')][y]*1e6/(pop*1e4),1),
            역산_CO2원단위_t_per_억원=round(co2*1e6/(grdp[n][y]*1e9/1e8),1)))
with open(f'{B}/reference/sido_context.csv','w',newline='',encoding='utf-8-sig') as fo:
    w=csv.DictWriter(fo,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows:
    if r['연도']==2020: print(r)
print('pop sum 2020',sum(r['추계인구_만명'] for r in rows if r['연도']==2020))
