# -*- coding: utf-8 -*-
"""최종 파서: 다중후보+검증. 자산유형별 합계RWA(c) + 총RWA + 자본비율."""
import fitz, re, json

NAMES = {
 "101":"KDB산업","102":"IBK기업","103":"NH농협","104":"Sh수협","112":"우리",
 "113":"SC제일","114":"하나","115":"KB국민","117":"신한","118":"한국씨티",
 "121":"iM뱅크(대구)","122":"BNK부산","123":"광주","124":"제주","125":"전북",
 "126":"BNK경남","127":"케이뱅크","128":"카카오뱅크","129":"토스뱅크",
}
DASH={"-","–","—","─"}
def isnum(s): return bool(re.fullmatch(r"-?\d+(\.\d+)?", s.replace(",","").strip()))
def val(s):
    s=s.strip()
    if s in DASH: return 0.0
    return float(s.replace(",","")) if isnum(s) else None

def lines_of(doc):
    out=[]
    for i in range(doc.page_count):
        page=doc[i].get_text().split("\n")
        for ln in page:
            s=ln.strip()
            if s: out.append((i,s))
    return out

def nums_after(L, idx, k=4):
    out=[]; j=idx+1
    while j<len(L) and len(out)<k:
        s=L[j][1]
        if s in DASH or isnum(s): out.append(val(s)); j+=1
        elif re.fullmatch(r"\d{1,2}", s) and not out: j+=1
        else: break
    return out
def c_col(n):
    if len(n)>=3: return n[2]
    if len(n)==2: return n[0]+n[1]
    if len(n)==1: return n[0]
    return None

def total_rwa(L):
    # OV1 페이지(신용+운영리스크) 의 총/합계 행 중 최댓값
    pages={}
    for (p,s) in L: pages.setdefault(p,[]).append(s)
    best=None
    for p,ss in pages.items():
        joined="".join(ss)
        if "운영리스크" in joined and "위험가중자산" in joined and "신용리스크" in joined:
            for k,s in enumerate(ss):
                t=s.replace(" ","")
                if t.startswith("총금액") or t.startswith("총위험가중자산") or t.startswith("합계"):
                    # 같은 페이지 라인에서 이어지는 숫자 찾기
                    for kk in range(k+1, min(k+6,len(ss))):
                        v=val(ss[kk]) if (ss[kk] in DASH or isnum(ss[kk])) else None
                        if v and v>1000:
                            if best is None or v>best: best=v
                            break
    return best

def assets(L, total):
    # 모든 '기업' 후보 중 corp<total 인 것 가운데 최댓값 선택
    cand=[]
    for i,(p,s) in enumerate(L):
        if s.replace(" ","")=="기업":
            n=nums_after(L,i,4); c=c_col(n)
            if c and c>0: cand.append((i,c))
    pick=None
    if total:
        valid=[(i,c) for (i,c) in cand if c<total*1.02]
        if valid: pick=max(valid,key=lambda x:x[1])
    if pick is None and cand:
        pick=max(cand,key=lambda x:x[1]) if not total else None
    r={"corp":None,"mort":None,"oret":None,"qrev":None,"spec":None,"credit_tot":None}
    if pick is None: return r
    i0=pick[0]; r["corp"]=pick[1]
    for i in range(i0, min(i0+55,len(L))):
        t=L[i][1].replace(" ","")
        if "주거용주택담보" in t and r["mort"] is None: r["mort"]=c_col(nums_after(L,i))
        elif t=="기타소매" and r["oret"] is None: r["oret"]=c_col(nums_after(L,i))
        elif t=="적격회전거래" and r["qrev"] is None: r["qrev"]=c_col(nums_after(L,i))
        elif t=="특수금융" and r["spec"] is None: r["spec"]=c_col(nums_after(L,i))
        elif t.startswith("합계(1+2") and r["credit_tot"] is None: r["credit_tot"]=c_col(nums_after(L,i))
    return r

def ratios(L):
    out={}; txt="\n".join(s for _,s in L)
    for key,lab in [("cet1","보통주자본비율"),("t1","기본자본비율"),("tot","총자본비율")]:
        cands=[float(m) for m in re.findall(re.escape(lab)+r"[^0-9]{0,8}(\d{1,2}\.\d{1,2})", txt)]
        cands=[c for c in cands if 7.0<=c<=45.0]
        if cands: out[key]=cands[0]
    return out

res={}
for code,name in NAMES.items():
    doc=fitz.open(f"{code}.pdf"); L=lines_of(doc)
    tr=total_rwa(L); a=assets(L,tr); rt=ratios(L)
    res[code]=dict(name=name, **a, total_rwa=tr, **rt)
    g=lambda x: f"{x:,.0f}" if isinstance(x,(int,float)) else "—"
    print(f"{name:<13} 기업 {g(a['corp']):>9} 주담 {g(a['mort']):>8} 기타소매 {g(a['oret']):>8} "
          f"특수 {g(a['spec']):>7} | 총RWA {g(tr):>10} CET1 {g(rt.get('cet1'))}")
json.dump(res, open("parsed.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("→ parsed.json")
