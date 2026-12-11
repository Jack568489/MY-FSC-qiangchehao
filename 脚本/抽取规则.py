# -*- coding: utf-8 -*-
import io, os
from pypdf import PdfReader

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF = os.path.join(BASE, "抢车号题库", "2026中国大学生方程式系列赛事规则（最终版）(1).pdf")
OUT = os.path.join(BASE, "抢车号题库", "_规则原文.txt")

reader = PdfReader(PDF)
lines = []
for i, page in enumerate(reader.pages):
    try:
        t = page.extract_text() or ""
    except Exception as e:
        t = f"[err {e}]"
    lines.append(f"\n===== PAGE {i+1} =====\n")
    lines.append(t)
with io.open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("pages:", len(reader.pages), "->", OUT)
