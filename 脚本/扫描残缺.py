# -*- coding: utf-8 -*-
"""扫描并修复题干残缺（过短题干，如“电压的”“mmC”等碎片）。"""
import io, json, os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK_JSON = os.path.join(HERE, "抢车号模拟器", "题库.json")
BANK_JS = os.path.join(HERE, "抢车号模拟器", "题库.js")

def main():
    bank = json.load(io.open(BANK_JSON, encoding="utf-8"))
    short = []
    for p in bank["papers"]:
        for q in p["questions"]:
            if len(q["stem"]) <= 8:
                short.append((p["name"], q["number"], q["stem"], "、".join(q["answer"])))
    print("过短题干(<=8字):", len(short))
    for name, num, stem, ans in short:
        print(f"  [{name}] 第{num}题 答案={ans} 题干={stem}")

if __name__ == "__main__":
    main()
