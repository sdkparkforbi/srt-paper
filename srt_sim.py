# -*- coding: utf-8 -*-
"""
SRT 자본경감 파일럿 시뮬레이션 (BCBS SEC-SA 방법론 적용)
- 데이터: 농협은행 2024년 6월말 통일경영공시(필라3) 실측치
- 방법: 바젤 유동화 표준방법(SEC-SA, SSFA) 으로 합성 SRT 후 잔존 트렌치 RWA 산출
"""
import math, io, json

# ---- 1) 실측 데이터 (농협은행 2024.6월말, 단위: 억원) ----
TOTAL_RWA = 1_374_044          # OV1 총 위험가중자산
CET1_RATIO = 0.1585            # 보통주자본비율
TIER1_RATIO = 0.1702
TOTAL_RATIO = 0.1865
CET1_CAP = CET1_RATIO * TOTAL_RWA
TOTAL_CAP = TOTAL_RATIO * TOTAL_RWA

# 자산유형별 신용리스크 RWA (가)-3 표 실측치, + 가정 평균위험가중치(avgRW)
# avgRW 는 CR4/CR6 의 EAD 셀로 추후 대체 (현재는 한국 IRB 통상치로 캘리브레이션)
ASSETS = {
    "기업(corporate)":          dict(rwa=409_616, avgrw=0.75),
    "소매-주택담보(mortgage)":  dict(rwa=132_151, avgrw=0.35),
    "소매-기타(other retail)":  dict(rwa=234_450, avgrw=0.75),
    "특수금융(real estate)":    dict(rwa=40_465,  avgrw=1.00),
}

# ---- 2) SEC-SA (SSFA) ----
P_SA = 1.0      # 비STC 유동화의 감독조정계수 p
RW_FLOOR = 0.15 # 위험가중치 하한 15%

def k_ssfa(K_A, A, D, p=P_SA):
    a = -1.0 / (p * K_A)
    u = D - K_A
    l = max(A - K_A, 0.0)
    return (math.exp(a*u) - math.exp(a*l)) / (a * (u - l))

def tranche_rw(K_A, A, D, p=P_SA):
    """SEC-SA 트렌치 위험가중치(소수)."""
    if D <= K_A:                       # 전부 K_A 이하 → 자본차감
        return 12.5
    if A >= K_A:                       # 전부 K_A 초과
        return max(k_ssfa(K_A, A, D, p) * 12.5, RW_FLOOR)
    # 걸침: 이하부분 1250%, 초과부분 SSFA 가중평균
    below = (K_A - A) / (D - A) * 12.5
    above = (D - K_A) / (D - A) * max(k_ssfa(K_A, K_A, D, p) * 12.5, RW_FLOOR)
    return below + above

# ---- 3) SRT 구조 (트렌치 부착/분리점, 풀 대비 비율) ----
# BCBS 기준: 우선손실 1-2%, 메자닌 10-15%, 선순위 80-90%
SCN = {
    "기본(메자닌 이전, 우선손실 2% 보유)": dict(fl=(0.0,0.02), mezz=(0.02,0.12), sen=(0.12,1.0)),
    "적극(우선손실 1% 보유)":             dict(fl=(0.0,0.01), mezz=(0.01,0.12), sen=(0.12,1.0)),
}

def simulate(rwa, avgrw, struct):
    EAD = rwa / avgrw
    K_A = avgrw * 0.08                 # 풀 소요자본율 = 평균RW × 8%
    fl, mezz, sen = struct["fl"], struct["mezz"], struct["sen"]
    # 잔존: 우선손실(보유, 1250%) + 선순위(보유, SEC-SA). 메자닌은 투자자 이전 → 0
    rwa_fl  = (fl[1]-fl[0]) * EAD * tranche_rw(K_A, fl[0], fl[1])
    rwa_sen = (sen[1]-sen[0]) * EAD * tranche_rw(K_A, sen[0], sen[1])
    rwa_post = rwa_fl + rwa_sen
    d_rwa = rwa - rwa_post
    return dict(EAD=EAD, K_A=K_A, rwa_pre=rwa, rwa_post=rwa_post,
                d_rwa=d_rwa, relief=d_rwa/rwa,
                rw_senior=tranche_rw(K_A, sen[0], sen[1]))

# ---- 4) 실행 ----
results = {}
for scn_name, struct in SCN.items():
    rows = []
    tot_pre = tot_post = 0
    for asset, p in ASSETS.items():
        r = simulate(p["rwa"], p["avgrw"], struct)
        rows.append((asset, p["avgrw"], r))
        tot_pre += r["rwa_pre"]; tot_post += r["rwa_post"]
    results[scn_name] = dict(rows=rows, tot_pre=tot_pre, tot_post=tot_post,
                             d_rwa=tot_pre-tot_post)

out = io.open("sim_results.txt", "w", encoding="utf-8")
def w(s=""): out.write(s+"\n"); print(s)

w("="*78)
w("SRT 자본경감 파일럿 — 농협은행 2024.6월말 (BCBS SEC-SA 적용)")
w(f"총 RWA {TOTAL_RWA:,}억 | CET1 {CET1_RATIO:.2%} | 총자본 {TOTAL_RATIO:.2%}")
w("="*78)

for scn_name, res in results.items():
    w(f"\n■ 시나리오: {scn_name}")
    w(f"{'자산유형':<22}{'avgRW':>7}{'사전RWA':>11}{'사후RWA':>11}{'ΔRWA':>10}{'경감률':>8}{'선순위RW':>9}")
    for asset, avgrw, r in res["rows"]:
        w(f"{asset:<22}{avgrw:>6.0%}{r['rwa_pre']:>11,.0f}{r['rwa_post']:>11,.0f}"
          f"{r['d_rwa']:>10,.0f}{r['relief']:>8.1%}{r['rw_senior']:>9.1%}")
    d = res["d_rwa"]
    new_total = TOTAL_RWA - d
    new_cet1 = CET1_CAP / new_total
    cap_freed_8 = d * 0.08
    cap_freed_tot = d * TOTAL_RATIO
    new_rwa_cap = d                    # 절감된 RWA = 추가 RWA 여력
    new_lending = d / 0.75             # 기업대출(avgRW 75%) 재투입 가정 시 명목 대출여력
    w(f"  ─ 대상자산 합계: 사전 {res['tot_pre']:,.0f}억 → 사후 {res['tot_post']:,.0f}억, "
      f"ΔRWA {d:,.0f}억 ({d/res['tot_pre']:.1%})")
    w(f"  ─ 은행 총 RWA: {TOTAL_RWA:,}억 → {new_total:,.0f}억")
    w(f"  ─ CET1비율: {CET1_RATIO:.2%} → {new_cet1:.2%} (+{(new_cet1-CET1_RATIO)*100:.2f}%p)")
    w(f"  ─ 절감 요구자본: 최저 8% 기준 {cap_freed_8:,.0f}억 / 총자본비율 기준 {cap_freed_tot:,.0f}억")
    w(f"  ─ 추가 RWA 여력 {new_rwa_cap:,.0f}억 → 기업대출 재투입 시 명목 대출여력 약 {new_lending:,.0f}억")

# JSON 저장 (HTML 임베드용)
js = {}
for scn_name, res in results.items():
    d = res["d_rwa"]; new_total = TOTAL_RWA - d
    js[scn_name] = dict(
        rows=[dict(asset=a, avgrw=avgrw, rwa_pre=r["rwa_pre"], rwa_post=r["rwa_post"],
                   d_rwa=r["d_rwa"], relief=r["relief"], rw_senior=r["rw_senior"])
              for a, avgrw, r in res["rows"]],
        tot_pre=res["tot_pre"], tot_post=res["tot_post"], d_rwa=d,
        new_total=new_total, new_cet1=CET1_CAP/new_total,
        cap_freed_8=d*0.08, cap_freed_tot=d*TOTAL_RATIO,
        new_rwa_cap=d, new_lending=d/0.75)
io.open("sim_results.json","w",encoding="utf-8").write(json.dumps(js, ensure_ascii=False, indent=2))
out.close()
print("\n[saved] sim_results.txt, sim_results.json")
