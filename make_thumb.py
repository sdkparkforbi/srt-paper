# -*- coding: utf-8 -*-
"""논문용 썸네일(1200x630) — 학술 working paper 표지 스타일 (카카오톡 미리보기용)."""
from PIL import Image, ImageDraw, ImageFont
import math

W, H = 1200, 630
img = Image.new("RGB", (W, H), "#16305c")
d = ImageDraw.Draw(img)

# gradient background (navy -> deep teal)
top=(29,59,110); bot=(16,48,92)
for y in range(H):
    t=y/H
    d.line([(0,y),(W,y)], fill=(int(top[0]+(bot[0]-top[0])*t),
                                 int(top[1]+(bot[1]-top[1])*t),
                                 int(top[2]+(bot[2]-top[2])*t)))

# subtle grid / data motif (faint)
for x in range(0, W, 60):
    d.line([(x,0),(x,H)], fill=(255,255,255,8) if False else (28,56,104))

malgunbd="C:/Windows/Fonts/malgunbd.ttf"
malgun ="C:/Windows/Fonts/malgun.ttf"
def F(p,s): return ImageFont.truetype(p,s)

# accent bar
d.rectangle([0,0,14,H], fill="#b3261e")

# kicker
d.text((70,72), "WORKING PAPER · 연구 드래프트 v1.0 · 2026", font=F(malgunbd,22), fill="#9fc0ee")

# title (multi-line)
d.text((70,120), "중요위험이전(SRT) 합성증권화의", font=F(malgunbd,52), fill="#ffffff")
d.text((70,184), "국내 은행 자본경감 효과", font=F(malgunbd,52), fill="#ffffff")

# subtitle
d.text((70,266), "국내 11개 은행 공시 기반 바젤 SEC-SA counterfactual 시뮬레이션", font=F(malgun,26), fill="#cdddf5")
d.text((70,302), "— BCBS(2026) SRT 분석보고서의 감독 시사점을 중심으로 —", font=F(malgun,22), fill="#9fb6dd")

# key result chips (per-bank CET1 uplift mini bars)
cx, cy = 70, 400
d.text((cx, cy-34), "은행별 CET1 상승폭 (11개 은행)", font=F(malgunbd,22), fill="#7fd1c7")

def bar(x, pct, color, label):
    base=560; h=pct*22
    d.rectangle([x, base-h, x+44, base], fill=color)
    d.text((x+22, base-h-20), f"+{pct}", font=F(malgunbd,15), fill="#ffffff", anchor="mm")
    d.text((x+22, base+18), label, font=F(malgun,14), fill="#cdddf5", anchor="mm")

data=[("제주",5.95,"#3f7fd6"),("수협",3.78,"#1aa394"),("신한",3.77,"#1aa394"),
      ("하나",3.59,"#1aa394"),("부산",3.63,"#1aa394"),("농협",2.80,"#3f7fd6"),
      ("우리",2.77,"#3f7fd6"),("KB",2.74,"#3f7fd6"),("KDB",1.69,"#94a3b8")]
for i,(lab,p,c) in enumerate(data):
    bar(90+i*64, p, c, lab)

# right info panel
px=735
d.rounded_rectangle([px,388,1150,575], radius=18, fill="#1b3a72", outline="#2f5596", width=2)
d.text((px+26,406), "합산 ΔRWA  약 235조원", font=F(malgunbd,27), fill="#7fd1c7")
d.text((px+26,448), "절감 요구자본  약 19조원", font=F(malgunbd,24), fill="#ffd479")
d.line([(px+26,486),(1128,486)], fill="#2f5596", width=1)
d.text((px+26,498), "CET1  +1.7 ~ +6.0%p (평균 +3.4%p)", font=F(malgun,20), fill="#e8eefb")
d.text((px+26,530), "주택담보 제외·기업대출 중심이 경제적", font=F(malgun,19), fill="#cdddf5")

img.save("assets/thumbnail.png","PNG")
print("saved assets/thumbnail.png", img.size)
