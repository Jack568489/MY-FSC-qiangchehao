# -*- coding: utf-8 -*-
"""删除油车（内燃机车/燃油车）相关题目。"""
import io, json, os, re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK_JSON = os.path.join(HERE, "抢车号模拟器", "题库.json")
BANK_JS = os.path.join(HERE, "抢车号模拟器", "题库.js")

# 油车专属关键词（命中即删除）
OIL_KEYWORDS = [
    "发动机", "燃油", "汽油", "甲醇", "燃料", "排气", "进气", "限流器", "节气门",
    "润滑", "熄火", "噪音", "混合动力", "内燃", "加油", "油箱", "油管", "火花塞",
    "喷油", "化油器", "油泵", "油轨", "化油", "怠速", "点火",
]

def main():
    bank = json.load(io.open(BANK_JSON, encoding="utf-8"))
    removed = []
    total_before = 0
    for p in bank["papers"]:
        kept = []
        for q in p["questions"]:
            total_before += 1
            text = q["stem"] + " " + " ".join(o["text"] for o in q["options"])
            if any(kw in text for kw in OIL_KEYWORDS):
                removed.append((p["name"], q["number"], q["stem"][:40]))
                continue
            kept.append(q)
        for i, q in enumerate(kept):
            q["number"] = i + 1
        p["questions"] = kept

    total_after = sum(len(p["questions"]) for p in bank["papers"])
    print(f"删除油车相关题: {len(removed)} 道（{total_before} -> {total_after}）")
    for name, num, stem in removed:
        print(f"  - {name} 第{num}题: {stem}")

    with io.open(BANK_JSON, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=2)
    with io.open(BANK_JS, "w", encoding="utf-8") as f:
        f.write("window.FSC_QUESTION_BANK = " + json.dumps(bank, ensure_ascii=False) + ";\n")
    print("已更新题库。")

if __name__ == "__main__":
    main()
