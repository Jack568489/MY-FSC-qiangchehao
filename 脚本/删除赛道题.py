# -*- coding: utf-8 -*-
"""删除赛道设计类题目（发夹弯、赛道几何尺寸等）。"""
import io, json, os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK_JSON = os.path.join(HERE, "抢车号模拟器", "题库.json")
BANK_JS = os.path.join(HERE, "抢车号模拟器", "题库.js")

# 题干命中这些关键词的题目将被删除（赛道设计/几何）
PATTERNS = ["发夹弯", "直线加速测试赛道", "8字绕环测试两个圆心", "内圆直径为14.25m"]

def main():
    bank = json.load(io.open(BANK_JSON, encoding="utf-8"))
    removed = []
    for p in bank["papers"]:
        kept = []
        for q in p["questions"]:
            if any(kw in q["stem"] for kw in PATTERNS):
                removed.append((p["name"], q["number"], q["stem"][:40]))
            else:
                kept.append(q)
        # 重新编号
        for i, q in enumerate(kept):
            q["number"] = i + 1
        p["questions"] = kept

    total = sum(len(p["questions"]) for p in bank["papers"])
    print("删除题目数:", len(removed))
    for name, num, stem in removed:
        print(f"  - {name} 原第{num}题: {stem}")
    print("删除后总题数:", total)

    with io.open(BANK_JSON, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=2)
    with io.open(BANK_JS, "w", encoding="utf-8") as f:
        f.write("window.FSC_QUESTION_BANK = " + json.dumps(bank, ensure_ascii=False) + ";\n")
    print("已更新题库。")

if __name__ == "__main__":
    main()
