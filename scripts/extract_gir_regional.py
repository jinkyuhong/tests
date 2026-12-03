"""GIR 2025 지역 온실가스 인벤토리(2010-2023) xlsx -> 긴 형식 CSV (직접배출 부문별 + 간접 합계, VKT 기준)
usage: python3 extract_gir_regional.py <xlsx> [...]  -> reference/gir/regional_csv/<시도>.csv"""
import sys, os, csv, openpyxl
out=os.path.join(os.path.dirname(__file__),'..','reference','gir','regional_csv'); os.makedirs(out,exist_ok=True)
for f in sys.argv[1:]:
    wb=openpyxl.load_workbook(f,read_only=True,data_only=True)
    rows_out=[]
    for sn in wb.sheetnames:
        if not sn.endswith('(vkt)'): continue
        ws=wb[sn]
        for r in ws.iter_rows(min_row=7,max_row=49,max_col=35,values_only=True):
            if r[0] is not None and r[1] is not None:
                rows_out.append(['직접',r[1],r[2],str(r[0]).strip()]+[r[k] for k in range(3,17)])
            if r[18] is not None and r[19] is not None:
                rows_out.append(['간접',r[19],r[20],str(r[18]).strip()]+[r[k] for k in range(21,35)])
    # 광역 값이 비어 있으면(수식 캐시 없음) 기초 합으로 채움
    num=lambda x: x if isinstance(x,(int,float)) else None
    for r in rows_out:
        if r[2]=='광역':
            for k in range(4,18):
                if num(r[k]) is None:
                    r[k]=sum(num(q[k]) or 0 for q in rows_out if q[2]!='광역' and q[0]==r[0] and q[3]==r[3])
    sido=rows_out[0][1]
    with open(os.path.join(out,f'{sido}.csv'),'w',newline='',encoding='utf-8-sig') as fo:
        w=csv.writer(fo); w.writerow(['구분','광역','기초','항목']+list(range(2010,2024))); w.writerows(rows_out)
    print(sido,len(rows_out),flush=True)
