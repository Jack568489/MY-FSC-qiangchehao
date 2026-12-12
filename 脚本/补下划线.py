# -*- coding: utf-8 -*-
"""给“填空式”题干末尾补上下划线 ____（已在题中的不重复加）。"""
import io, json

BANK_JSON = r"D:\0-WorkSpace\FSC\抢车号\抢车号模拟器\题库.json"
BANK_JS = r"D:\0-WorkSpace\FSC\抢车号\抢车号模拟器\题库.js"

FILL_END = ("为", "是", "不得超过", "不少于", "不低于", "不大于", "不小于", "不得大于",
            "不得小于", "不得低于", "不得高于", "至少为", "至少", "大于", "小于",
            "等于", "以内", "以上", "以下", "之内", "不超过", "为多少", "是多少")
EXCLUDE_START = ("下列", "以下", "下面", "关于")
EXCLUDE_CONTAINS = ("说法", "正确的是", "错误的是", "满足", "符合")

b = json.load(io.open(BANK_JSON, encoding="utf-8"))
added = []
for p in b["papers"]:
    for q in p["questions"]:
        s = q["stem"].strip()
        if "____" in s or "＿" in s:
            continue  # 已有下划线
        if s.endswith("？") or s.endswith("?"):
            continue
        if any(s.startswith(x) for x in EXCLUDE_START) or any(x in s for x in EXCLUDE_CONTAINS):
            continue
        if s.endswith(FILL_END):
            q["stem"] = s + "____"
            q["raw_stem"] = q["stem"]
            added.append((p["name"], q["number"], s[:36]))

print("补下划线题数:", len(added))
for name, num, stem in added:
    print(f"  {name} 第{num}题: {stem}____")

io.open(BANK_JSON, "w", encoding="utf-8").write(json.dumps(b, ensure_ascii=False, indent=2))
io.open(BANK_JS, "w", encoding="utf-8").write("window.FSC_QUESTION_BANK = " + json.dumps(b, ensure_ascii=False) + ";\n")
print("完成")
