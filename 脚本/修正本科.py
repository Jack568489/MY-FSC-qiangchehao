# -*- coding: utf-8 -*-
"""修正“本科大三及以下”题干表述，使其与规则原文一致。"""
import io, json

BANK_JSON = r"D:\0-WorkSpace\FSC\抢车号\抢车号模拟器\题库.json"
BANK_JS = r"D:\0-WorkSpace\FSC\抢车号\抢车号模拟器\题库.js"

b = json.load(io.open(BANK_JSON, encoding="utf-8"))
for p in b["papers"]:
    for q in p["questions"]:
        if "本科大三及以下学生人数不少于多少" in q["stem"]:
            q["stem"] = "每个车队本科大三及大三以下学生人数不少于多少？"
            q["raw_stem"] = q["stem"]
            print("修正:", p["name"], q["number"])
io.open(BANK_JSON, "w", encoding="utf-8").write(json.dumps(b, ensure_ascii=False, indent=2))
io.open(BANK_JS, "w", encoding="utf-8").write("window.FSC_QUESTION_BANK = " + json.dumps(b, ensure_ascii=False) + ";\n")
print("完成")
