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
d.text((70,266), "농협은행 공시데이터 기반 바젤 SEC-SA 반사실 시뮬레이션", font=F(malgun,26), fill="#cdddf5")
d.text((70,302), "— BCBS(2026) SRT 분석보고서의 감독 시사점을 중심으로 —", font=F(malgun,22), fill="#9fb6dd")

# key result chips (mini bar chart motif)
cx, cy = 70, 400
d.text((cx, cy-34), "핵심 결과", font=F(malgunbd,24), fill="#7fd1c7")

# bars
def bar(x, h, color, label, val):
    base=560
    d.rectangle([x, base-h, x+90, base], fill=color)
    d.text((x+45, base-h-26), val, font=F(malgunbd,20), fill="#ffffff", anchor="mm")
    d.text((x+45, base+20), label, font=F(malgun,18), fill="#cdddf5", anchor="mm")

bar(90, 120, "#3f7fd6", "기업", "+29.9%")
bar(230, 36, "#b3261e", "주택담보", "▼9.1%")
bar(370, 120, "#3f7fd6", "기타소매", "+29.9%")
bar(510, 58, "#1aa394", "특수금융", "+14.3%")

# right info panel
px=720
d.rounded_rectangle([px,380,1150,575], radius=18, fill="#1b3a72", outline="#2f5596", width=2)
d.text((px+28,405), "CET1  15.85% → 18.5%", font=F(malgunbd,30), fill="#7fd1c7")
d.text((px+28,452), "(+2.7%p, 주택담보 제외 적용)", font=F(malgun,20), fill="#cdddf5")
d.line([(px+28,492),(1122,492)], fill="#2f5596", width=1)
d.text((px+28,505), "ΔRWA 약 19.8조원 · 절감자본 약 3.7조원", font=F(malgun,21), fill="#e8eefb")
d.text((px+28,538), "기업대출 중심 SRT가 경제적", font=F(malgunbd,21), fill="#ffd479")

img.save("assets/thumbnail.png","PNG")
print("saved assets/thumbnail.png", img.size)
