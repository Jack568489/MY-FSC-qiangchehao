# -*- coding: utf-8 -*-
"""找出题库中重复的题目（按题干+选项内容判重）。"""
import io, json, os, re
from collections import defaultdict

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK_JSON = os.path.join(HERE, "抢车号模拟器", "题库.json")

def norm(s):
    s = re.sub(r"\s+", "", s)
    for fw, hw in zip("ＡＢＣＤＥＦ", "ABCDEF"):
        s = s.replace(fw, hw)
    for fw, hw in zip("，。（）【】？：；、", ",.()[]?:;,"):
        s = s.replace(fw, hw)
    return s

def key_of(q):
    stem = norm(q["stem"])
    opts = "|".join(sorted(norm(o["text"]) for o in q["options"]))
    return stem + "||" + opts

def main():
    bank = json.load(io.open(BANK_JSON, encoding="utf-8"))
    groups = defaultdict(list)
    for p in bank["papers"]:
        for q in p["questions"]:
            groups[key_of(q)].append((p["name"], q["number"], q["stem"][:40], "、".join(q["answer"])))

    dups = {k: v for k, v in groups.items() if len(v) > 1}
    print("重复题目组数:", len(dups))
    print("重复涉及题目条数:", sum(len(v) for v in dups.values()))
    print()
    for k, v in sorted(dups.items(), key=lambda x: -len(x[1])):
        print(f"--- 重复 {len(v)} 次 ---")
        for name, num, stem, ans in v:
            print(f"    [{name}] 第{num}题 答案={ans}  {stem}")
    print()
    print("总题目条数:", sum(len(p['questions']) for p in bank['papers']))
    print("去重后题目数:", sum(len(p['questions']) for p in bank['papers']) - sum(len(v)-1 for v in dups.values()))

if __name__ == "__main__":
    main()
