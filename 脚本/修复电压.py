# -*- coding: utf-8 -*-
"""修复模拟20：删除误吸进上一题的半句选项E、删除“电压的”碎片题。"""
import io, json, os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK_JSON = os.path.join(HERE, "抢车号模拟器", "题库.json")
BANK_JS = os.path.join(HERE, "抢车号模拟器", "题库.js")

def main():
    bank = json.load(io.open(BANK_JSON, encoding="utf-8"))
    for p in bank["papers"]:
        if p["name"].strip() != "电车抢车号模拟20":
            continue
        # 删除被误吸的半句选项E
        for q in p["questions"]:
            if q["stem"] == "下列说法正确的是":
                q["options"] = [o for o in q["options"] if o["key"] != "E"]
                print("移除模拟20选项E:", q["options"][-1]["key"] if q["options"] else "空")
        # 删除“电压的”碎片题
        before = len(p["questions"])
        p["questions"] = [q for q in p["questions"] if q["stem"] != "电压的"]
        if len(p["questions"]) != before:
            print(f"删除碎片题：{before} -> {len(p['questions'])}")
        for i, q in enumerate(p["questions"]):
            q["number"] = i + 1
    with io.open(BANK_JSON, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=2)
    with io.open(BANK_JS, "w", encoding="utf-8") as f:
        f.write("window.FSC_QUESTION_BANK = " + json.dumps(bank, ensure_ascii=False) + ";\n")
    print("完成")

if __name__ == "__main__":
    main()
