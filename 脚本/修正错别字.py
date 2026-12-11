# -*- coding: utf-8 -*-
"""修正错别字/语句不通顺处（已知、小于多少时、额定容量）。"""
import io, json, os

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
                ns = s.replace("以知", "已知").replace("额定流量", "额定容量")
                ns = ns.replace("小于 时", "小于多少时").replace("小于  时", "小于多少时")
                if ns != s:
                    q[field] = ns
                    n += 1
    with io.open(BANK_JSON, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=2)
    with io.open(BANK_JS, "w", encoding="utf-8") as f:
        f.write("window.FSC_QUESTION_BANK = " + json.dumps(bank, ensure_ascii=False) + ";\n")
    print("修正字段数:", n)

if __name__ == "__main__":
    main()
