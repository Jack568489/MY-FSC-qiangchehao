# -*- coding: utf-8 -*-
"""修复题干开头残留的“题]”“题）”“题】”等（多选题/单选题标记未删干净）。"""
import io, json, os, re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK_JSON = os.path.join(HERE, "抢车号模拟器", "题库.json")
BANK_JS = os.path.join(HERE, "抢车号模拟器", "题库.js")

def main():
    bank = json.load(io.open(BANK_JSON, encoding="utf-8"))
    n = 0
    for p in bank["papers"]:
        for q in p["questions"]:
            for field in ("stem", "raw_stem"):
                s = q.get(field, "")
                ns = re.sub(r"^\s*题[\]）】]\s*", "", s)
                if ns != s:
                    q[field] = ns
                    n += 1
    with io.open(BANK_JSON, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=2)
    with io.open(BANK_JS, "w", encoding="utf-8") as f:
        f.write("window.FSC_QUESTION_BANK = " + json.dumps(bank, ensure_ascii=False) + ";\n")
    print("修复字段数:", n)

if __name__ == "__main__":
    main()
