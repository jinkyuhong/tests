"""지역 인벤토리(GIR, 기체 분리 추정)와 대기 역산(대시보드) 시도별 2020년 비교 그림"""
import csv, os, sys, numpy as np, matplotlib as mpl, matplotlib.pyplot as plt
from matplotlib import font_manager as fm
try: fm.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'); mpl.rcParams['font.family']=['Noto Sans CJK JP','DejaVu Sans']
except Exception: mpl.rcParams['font.family']=['AppleGothic','DejaVu Sans']
mpl.rcParams['mathtext.default']='regular'; mpl.rcParams['axes.unicode_minus']=False
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
src=sys.argv[1] if len(sys.argv)>1 else f'{B}/reports/regional_compare/sido_gir_vs_inversion.csv'
out=sys.argv[2] if len(sys.argv)>2 else f'{B}/reports/regional_compare'
rows=[r for r in csv.DictReader(open(src,encoding='utf-8-sig')) if not r['sido'].startswith('#') and r['year']=='2020']
rows.sort(key=lambda r:float(r['GIR_CO2_est_Gg']))
y=np.arange(len(rows)); h=0.38; navy='#1F4E79'; gray='#8C8C8C'
fig,ax=plt.subplots(1,2,figsize=(10,6),sharey=True)
for a,(gk,ik,t,u) in zip(ax,[('GIR_CO2_est_Gg','inversion_CO2_Gg','(a) CO$_2$, 2020','Mt CO$_2$ yr$^{-1}$'),('GIR_CH4_est_GgCO2eq','inversion_CH4_GgCO2eq','(b) CH$_4$, 2020','Mt CO$_2$ eq yr$^{-1}$')]):
    a.barh(y+h/2,[float(r[ik])/1e3 for r in rows],h,color=navy,edgecolor='k',lw=0.4,label='대기 역산(자료동화 후)')
    a.barh(y-h/2,[float(r[gk])/1e3 for r in rows],h,color=gray,edgecolor='k',lw=0.4,label='지역 인벤토리(GIR, 기체 분리 추정)')
    a.set_title(t,loc='left',fontsize=13); a.set_xlabel(u); a.grid(axis='x',color='#e5e5e5'); a.set_axisbelow(True)
    a.spines[['top','right']].set_visible(False); a.tick_params(length=0)
ax[0].set_yticks(y); ax[0].set_yticklabels([r['sido'] for r in rows])
h_,l_=ax[0].get_legend_handles_labels(); fig.legend(h_,l_,loc='lower center',ncol=2,frameon=False,fontsize=11)
fig.tight_layout(rect=(0,0.07,1,1)); os.makedirs(out,exist_ok=True); fig.savefig(f'{out}/sido_gir_vs_inversion_2020.png',dpi=200)
