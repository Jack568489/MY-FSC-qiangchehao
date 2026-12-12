# -*- coding: utf-8 -*-
"""把新题中“冷却系统”相关题从底盘移到电气，并校验冷却题分组。"""
import io, json, os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK_JSON = os.path.join(HERE, "抢车号模拟器", "题库.json")
BANK_JS = os.path.join(HERE, "抢车号模拟器", "题库.js")

def main():
    bank = json.load(io.open(BANK_JSON, encoding="utf-8"))
    moved = 0
    for p in bank["papers"]:
        for q in p["questions"]:
            if "冷却" in q["stem"] or "冷却" in " ".join(o["text"] for o in q["options"]):
                gs = q.get("groups", [])
                if gs and "底盘" in gs and "电气" not in gs:
                    q["groups"] = ["电气" if g == "底盘" else g for g in gs]
                    moved += 1
                    print(f"移动: {p['name']} 第{q['number']}题 -> {q['groups']}")
    with io.open(BANK_JSON, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=2)
    with io.open(BANK_JS, "w", encoding="utf-8") as f:
        f.write("window.FSC_QUESTION_BANK = " + json.dumps(bank, ensure_ascii=False) + ";\n")
    print("移动题数:", moved)

if __name__ == "__main__":
    main()
