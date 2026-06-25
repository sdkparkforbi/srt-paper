# -*- coding: utf-8 -*-
"""FISIS(2025Q4, SA014) 표준값 vs KFB 필라3 대조 + FISIS 총RWA/CET1로 재계산."""
import math, json, io

# FISIS 2025.12 (억원=원/1e8): name -> (RWA억, CET1, Tier1, Total)
FISIS={
 "KB국민":(2407399,14.91,15.35,17.28),"신한":(2301064,14.57,15.41,17.38),
 "하나":(2051350,16.42,16.60,17.62),"우리":(1861435,14.13,14.89,16.81),
 "IBK기업":(2640865,11.48,13.26,14.78),"NH농협":(1485726,15.23,16.78,18.27),
 "KDB산업":(3585085,13.40,13.40,14.24),"BNK부산":(358681,14.61,15.30,15.52),
 "BNK경남":(246840,12.86,13.67,13.83),"광주":(146805,14.92,15.60,15.72),
 "제주":(37027,13.32,16.01,16.24),"Sh수협":(210878,16.66,19.03,19.83),
}
# KFB 필라3 자산유형별 RWA(억) + 내 PDF 추출 총RWA/CET1 (대조용)
KFB={ # name: corp, oret, spec, mort, pdf_total, pdf_cet1, asof
 "신한":(985948,548219,203168,263827,2373089,14.57,"26Q1"),
 "KB국민":(978209,263138,86218,152518,2470119,14.93,"26Q1"),
 "하나":(944226,255339,145911,124334,2113624,16.43,"26Q1"),
 "우리":(742160,229403,59634,79792,1907756,14.92,"26Q1"),
 "IBK기업":(1590965,132986,101917,25713,2691312,11.51,"26Q1"),
 "NH농협":(409616,262095,40465,132151,1374044,15.85,"24H1"),
 "KDB산업":(1063867,10686,513310,423,3615000,13.76,"26Q1"),
 "BNK부산":(173225,51818,24099,16328,358118,14.75,"26Q1"),
 "BNK경남":(105763,46348,36158,12746,249726,12.75,"26Q1"),
 "광주":(55451,33493,11918,2838,145406,15.27,"26Q1"),
 "제주":(14205,11204,4934,2695,26416,12.98,"26Q1"),
 "Sh수협":(101532,18564,46119,19915,221930,15.97,"26Q1"),
}
AVGRW=dict(corp=0.75,oret=0.75,spec=1.00)
def kssfa(KA,A,D,p=1.0):
    a=-1/(p*KA);u=D-KA;l=max(A-KA,0);return (math.exp(a*u)-math.exp(a*l))/(a*(u-l))
def trw(KA,A,D):
    if D<=KA:return 12.5
    if A>=KA:return max(kssfa(KA,A,D)*12.5,0.15)
    return (KA-A)/(D-A)*12.5+(D-KA)/(D-A)*max(kssfa(KA,KA,D)*12.5,0.15)
def relief(arw,fl):
    KA=arw*0.08;EAD=1/arw;return 1-(fl*EAD*trw(KA,0,fl)+0.88*EAD*trw(KA,0.12,1.0))
R={s:{k:relief(AVGRW[k],fl) for k in AVGRW} for s,fl in [("base",0.02),("aggr",0.01)]}

out=io.open("../srt-paper/data/fisis_reconcile.txt","w",encoding="utf-8")
def w(s=""):out.write(s+"\n");print(s)
w("[대조] FISIS(2025Q4) vs 내 PDF추출 — 총RWA(조)·CET1(%)")
w(f"{'은행':<9}{'FISIS_RWA':>10}{'PDF_RWA':>9}{'ΔRWA%':>7} | {'FISIS_CET1':>10}{'PDF_CET1':>9}{'Δ%p':>6}")
w("-"*66)
rows=[];AB=AA=AT=0
for name,(frwa,fcet1,ft1,ftot) in FISIS.items():
    corp,oret,spec,mort,ptot,pcet1,asof=KFB[name]
    w(f"{name:<9}{frwa/10000:>9.1f}조{ptot/10000:>8.1f}조{(ptot-frwa)/frwa*100:>6.1f}% | "
      f"{fcet1:>9.2f}%{pcet1:>8.2f}%{pcet1-fcet1:>6.2f}")
    # 재계산: FISIS 총RWA·CET1 사용, KFB 자산RWA로 ΔRWA
    dB=corp*R['base']['corp']+oret*R['base']['oret']+spec*R['base']['spec']
    dA=corp*R['aggr']['corp']+oret*R['aggr']['oret']+spec*R['aggr']['spec']
    cetB=fcet1/100*frwa/(frwa-dB)*100; cetA=fcet1/100*frwa/(frwa-dA)*100
    rows.append(dict(name=name,fisis_rwa=frwa,fisis_cet1=fcet1,fisis_t1=ft1,fisis_tot=ftot,
        corp=corp,oret=oret,spec=spec,mort=mort,asof=asof,dB=dB,dA=dA,
        cetB=round(cetB,2),cetA=round(cetA,2),upB=round(cetB-fcet1,2),upA=round(cetA-fcet1,2),
        ratioB=round(dB/frwa,4)))
    AB+=dB;AA+=dA;AT+=frwa
rows.sort(key=lambda x:-x['dB'])
w("\n[재계산] FISIS 총RWA·CET1 기준 (주택담보 제외·기본/적극)")
w(f"{'은행':<9}{'총RWA(조)':>9}{'CET1':>6}{'ΔB(조)':>8}{'B%p':>6}{'新B':>7}{'ΔA(조)':>8}{'A%p':>6}")
w("-"*64)
for r in rows:
    w(f"{r['name']:<9}{r['fisis_rwa']/10000:>8.1f}조{r['fisis_cet1']:>6.2f}{r['dB']/10000:>7.1f}조{r['upB']:>6.2f}{r['cetB']:>7.2f}{r['dA']/10000:>7.1f}조{r['upA']:>6.2f}")
w("-"*64)
w(f"합계({len(rows)}) 총RWA {AT/10000:,.0f}조  ΔB {AB/10000:.0f}조(자본{AB*0.08/10000:.1f}조)  ΔA {AA/10000:.0f}조(자본{AA*0.08/10000:.1f}조)")
w(f"평균 CET1 상승: 기본 +{sum(r['upB'] for r in rows)/len(rows):.2f}%p, 적극 +{sum(r['upA'] for r in rows)/len(rows):.2f}%p")
json.dump({"rows":rows,"agg":dict(base=AB,aggr=AA,total=AT,n=len(rows),capB=AB*0.08,capA=AA*0.08)},
    open("../srt-paper/data/banks_results.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
out.close();print("→ saved")
