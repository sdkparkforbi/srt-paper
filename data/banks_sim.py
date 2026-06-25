# -*- coding: utf-8 -*-
"""다은행 SRT 자본경감 시뮬레이션 (BCBS SEC-SA). 검증된 공시 실측치 사용."""
import math, json, io

# 검증된 은행별 공시 실측치 (자산유형별 신용RWA, 총RWA, CET1%) — 단위 억원
# 출처: 각 은행 KFB 통일경영공시(2026 1분기); 농협은 2024 상반기(2026 표가 이미지)
BANKS = [
 # name, corp, mort, other_retail, specialized, total_rwa, cet1, asof
 ("KB국민",   978209, 152518, 263138,  86218, 2470119, 14.93, "2026Q1"),
 ("신한",     985948, 263827, 548219, 203168, 2373089, 14.57, "2026Q1"),
 ("하나",     944226, 124334, 255339, 145911, 2113624, 16.43, "2026Q1"),
 ("우리",     742160,  79792, 229403,  59634, 1907756, 14.92, "2026Q1"),
 ("NH농협",   409616, 132151, 262095,  40465, 1374044, 15.85, "2024H1"),
 ("KDB산업", 1063867,    423,  10686, 513310, 3615000, 13.76, "2026Q1"),
 ("Sh수협",   101532,  19915,  18564,  46119,  221930, 15.97, "2026Q1"),
 ("BNK부산",  173225,  16328,  51818,  24099,  358118, 14.75, "2026Q1"),
 ("BNK경남",  105763,  12746,  46348,  36158,  249726, 12.75, "2026Q1"),
 ("광주",      55451,   2838,  33493,  11918,  145406, 15.27, "2026Q1"),
 ("제주",      14205,   2695,  11204,   4934,   26416, 12.98, "2026Q1"),
]
AVGRW = dict(corp=0.75, mort=0.35, oret=0.75, spec=1.00)

P_SA, RW_FLOOR = 1.0, 0.15
def k_ssfa(K_A,A,D,p=P_SA):
    a=-1.0/(p*K_A); u=D-K_A; l=max(A-K_A,0.0)
    return (math.exp(a*u)-math.exp(a*l))/(a*(u-l))
def tranche_rw(K_A,A,D):
    if D<=K_A: return 12.5
    if A>=K_A: return max(k_ssfa(K_A,A,D)*12.5, RW_FLOOR)
    below=(K_A-A)/(D-A)*12.5
    above=(D-K_A)/(D-A)*max(k_ssfa(K_A,K_A,D)*12.5,RW_FLOOR)
    return below+above

# 기본 시나리오: 우선손실 2% 보유, 메자닌[2%,12%] 이전, 선순위[12%,100%] 보유
FL=(0.0,0.02); SEN=(0.12,1.0)
def relief_frac(avgrw):
    K_A=avgrw*0.08; EAD=1.0/avgrw  # RWA정규화: 사전RWA=1 → EAD=1/avgrw
    pre=1.0
    post=(FL[1]-FL[0])*EAD*tranche_rw(K_A,*FL)+(SEN[1]-SEN[0])*EAD*tranche_rw(K_A,*SEN)
    return (pre-post)/pre

R = {k: relief_frac(v) for k,v in AVGRW.items()}

out=io.open("banks_results.txt","w",encoding="utf-8");
def w(s=""): out.write(s+"\n"); print(s)
w("자산군별 경감률(구조 고정): " + ", ".join(f"{k} {R[k]:.1%}" for k in R))
w("="*108)
w(f"{'은행':<9}{'총RWA':>10}{'CET1':>7}{'기업ΔRWA':>10}{'기타소매Δ':>10}{'특수Δ':>9}"
  f"{'대상ΔRWA':>10}{'ΔRWA/총':>8}{'신CET1':>8}{'+%p':>7}")
w("-"*108)
rows=[]
for name,corp,mort,oret,spec,total,cet1,asof in BANKS:
    d_corp=corp*R["corp"]; d_oret=oret*R["oret"]; d_spec=spec*R["spec"]  # 주택담보 제외(비경제적)
    d=d_corp+d_oret+d_spec
    new_total=total-d
    cet1_cap=cet1/100*total
    new_cet1=cet1_cap/new_total*100
    rows.append(dict(name=name,total=total,cet1=cet1,d_corp=d_corp,d_oret=d_oret,d_spec=d_spec,
                     d=d,ratio=d/total,new_cet1=new_cet1,uplift=new_cet1-cet1,
                     cap8=d*0.08,asof=asof,corp=corp,mort=mort,oret=oret,spec=spec))
    w(f"{name:<9}{total:>10,.0f}{cet1:>7.2f}{d_corp:>10,.0f}{d_oret:>10,.0f}{d_spec:>9,.0f}"
      f"{d:>10,.0f}{d/total:>8.1%}{new_cet1:>8.2f}{new_cet1-cet1:>7.2f}")
agg_d=sum(r["d"] for r in rows); agg_total=sum(r["total"] for r in rows)
w("-"*108)
w(f"{'합계/평균':<9}{agg_total:>10,.0f}{'':>7}{'':>10}{'':>10}{'':>9}{agg_d:>10,.0f}{agg_d/agg_total:>8.1%}")
w(f"\n총 {len(rows)}개 은행 · 대상 ΔRWA 합계 {agg_d:,.0f}억원 (약 {agg_d/10000:.1f}조원)")
w(f"절감 요구자본(8% 기준) 합계 약 {agg_d*0.08/10000:.1f}조원")
json.dump({"relief":R,"banks":rows}, open("banks_results.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
out.close(); print("\n→ banks_results.json")
