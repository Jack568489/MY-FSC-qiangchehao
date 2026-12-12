# -*- coding: utf-8 -*-
"""从总题库精确重建：删除真正油车题，恢复被误删的电车/通用题。"""
import io, json, os, re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER = os.path.join(HERE, "抢车号题库", "总题库.json")
BANK_JSON = os.path.join(HERE, "抢车号模拟器", "题库.json")
BANK_JS = os.path.join(HERE, "抢车号模拟器", "题库.js")

# 油车专属关键词（精确，避免“燃料电池”“水泵润滑剂”误伤）
OIL = [
    "发动机", "燃油", "汽油", "甲醇", "排气", "进气", "限流器", "节气门",
    "润滑系统", "熄火", "噪音", "混合动力", "内燃", "加油", "油箱", "油管",
    "火花塞", "喷油", "化油器", "油泵", "油轨", "怠速", "点火", "喷射",
]

def is_oil(q):
    text = q["stem"] + " " + " ".join(o["text"] for o in q["options"])
    return any(kw in text for kw in OIL)

def main():
    master = json.load(io.open(MASTER, encoding="utf-8"))
    qs = master["questions"]
    kept = [q for q in qs if not is_oil(q)]
    removed = [q for q in qs if is_oil(q)]
    print(f"总题库 {len(qs)} -> 保留 {len(kept)}，删除油车 {len(removed)} 道")

    # 按 source 分组重建 papers
    from collections import OrderedDict
    papers = OrderedDict()
    for q in kept:
        src = q.get("source", "未分类")
        papers.setdefault(src, []).append(q)

    bank = {"papers": []}
    for name, qlist in papers.items():
        questions = []
        for i, q in enumerate(qlist):
            questions.append({
                "number": i + 1,
                "type": q.get("type", "single"),
                "stem": q["stem"],
                "options": q["options"],
                "answer": q["answer"],
                "answer_source": "2026规则",
                "raw_stem": q["stem"],
                "warnings": [],
                "groups": q.get("groups", []),
            })
        bank["papers"].append({
            "id": "paper_%02d" % (len(bank["papers"]) + 1),
            "name": name,
            "source": name,
            "questions": questions,
        })

    total = sum(len(p["questions"]) for p in bank["papers"])
    print("重建后总题数:", total)

    with io.open(BANK_JSON, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=2)
    with io.open(BANK_JS, "w", encoding="utf-8") as f:
        f.write("window.FSC_QUESTION_BANK = " + json.dumps(bank, ensure_ascii=False) + ";\n")
    print("已更新题库。")

if __name__ == "__main__":
    main()
