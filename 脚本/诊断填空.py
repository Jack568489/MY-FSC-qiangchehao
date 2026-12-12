# -*- coding: utf-8 -*-
"""诊断：找出“填空式”题干（无问号、结尾悬空或含下划线）。"""
import io, json, re

BANK = r"D:\0-WorkSpace\FSC\抢车号\抢车号模拟器\题库.json"
b = json.load(io.open(BANK, encoding="utf-8"))

# 填空式结尾：以“为/是/不得/不超过/不大于/不小于/不少于/至少/大于/小于/等于/多少”等结尾，且结尾无“？”
END = re.compile(r"(为|是|不得|不超过|不大于|不小于|不少于|至少|大于|小于|等于|多少|之内|以内|以上|以下|不低于|不高于|不得少于|不得大于|不得小于|不得超过|不得低于|不得高于)$")

hits = []
for p in b["papers"]:
    for q in p["questions"]:
        s = q["stem"].strip()
        if "____" in s:
            hits.append(("下划线", p["name"], q["number"], s[:50]))
        elif not s.endswith("？") and not s.endswith("?") and END.search(s):
            hits.append(("悬空结尾", p["name"], q["number"], s[:50]))

print("填空式候选:", len(hits))
for t, name, num, stem in hits:
    print(f"  [{t}] {name} 第{num}题: {stem}")
