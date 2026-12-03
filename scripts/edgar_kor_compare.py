"""EDGAR v8.0 vs EDGAR_2026_GHG: 대한민국(KOR) CO2·CH4 국가 총량 및 IPCC 2006 부문별 비교 -> reference/edgar_compare/KOR_v80_vs_2026.csv"""
import zipfile,io,openpyxl,csv,os,collections
D=os.path.join(os.path.dirname(__file__),'..','reference','edgar_compare')
F={('v80','CO2'):('v80_FT2022_GHG_IEA_EDGAR_CO2_1970_2022.zip','IEA_EDGAR_CO2_1970_2022.xlsx'),
   ('v80','CH4'):('v80_FT2022_GHG_EDGAR_CH4_1970_2022.zip','EDGAR_CH4_1970_2022.xlsx'),
   ('2026','CO2'):('EDGAR_2026_GHG_IEA_EDGAR_CO2_1970_2025.zip','IEA_EDGAR_CO2_1970_2025.xlsx'),
   ('2026','CH4'):('EDGAR_2026_GHG_EDGAR_CH4_1970_2025.zip','EDGAR_CH4_1970_2025.xlsx')}
YRS=list(range(2014,2023))
out=[]
for (ver,gas),(zf,xf) in F.items():
    wb=openpyxl.load_workbook(io.BytesIO(zipfile.ZipFile(os.path.join(D,zf)).read(xf)),read_only=True)
    sn=[s for s in wb.sheetnames if '2006' in s][0]; ws=wb[sn]
    hdr=None; agg=collections.defaultdict(lambda: collections.defaultdict(float))
    for r in ws.iter_rows(values_only=True):
        if hdr is None:
            if r and r[0]=='IPCC_annex': hdr=list(r); ci=hdr.index('Country_code_A3'); cc=[i for i,h in enumerate(hdr) if h and str(h).startswith('ipcc_code')][0]; cn=cc+1; yi={y:hdr.index(f'Y_{y}') for y in YRS}
            continue
        if r[ci]!='KOR': continue
        key=(r[cc],r[cn])
        fb=r[hdr.index('fossil_bio')] if 'fossil_bio' in hdr else ''
        for y in YRS:
            v=r[yi[y]]
            if isinstance(v,(int,float)):
                agg[key][y]+=v; agg[('TOTAL','합계')][y]+=v
                if fb=='bio': agg[('TOTAL_bio','bio')][y]+=v
    for (code,name),d in agg.items():
        out.append([ver,gas,code,name]+[round(d.get(y,0),3) for y in YRS])
    print(ver,gas,sn,{y:round(agg[('TOTAL','합계')][y]/1000,2) for y in YRS}, 'bio2020',round(agg[('TOTAL_bio','bio')][2020]/1000,2))
with open(os.path.join(D,'KOR_v80_vs_2026.csv'),'w',newline='',encoding='utf-8-sig') as fo:
    w=csv.writer(fo); w.writerow(['version','gas','ipcc2006','name']+YRS); w.writerows(out)
