# -*- coding: utf-8 -*-
"""还原数据记录仪相关题目。"""
import io, json, os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK_JSON = os.path.join(HERE, "抢车号模拟器", "题库.json")
BANK_JS = os.path.join(HERE, "抢车号模拟器", "题库.js")

DL_QUESTION = {
    "type": "single",
    "stem": "数据记录器必须能在多少分钟内被安装、移出以及更换在一辆比赛状态的赛车上？",
    "options": [
        {"key": "A", "text": "10分钟"},
        {"key": "B", "text": "15分钟"},
        {"key": "C", "text": "20分钟"},
        {"key": "D", "text": "25分钟"},
    ],
    "answer": ["B"],
    "answer_source": "2026规则",
    "raw_stem": "数据记录器必须能在多少分钟内被安装、移出以及更换在一辆比赛状态的赛车上？",
    "warnings": [],
    "groups": ["电控组"],
}

def main():
    bank = json.load(io.open(BANK_JSON, encoding="utf-8"))

    # 1) 在“2026规则新题50道”中，把数据记录仪题插回到 TSMP 题之后
    for p in bank["papers"]:
        if p["name"] == "2026规则新题50道":
            if not any("数据记录器必须能在多少分钟" in q["stem"] for q in p["questions"]):
                idx = None
                for i, q in enumerate(p["questions"]):
                    if "驱动系统测量点" in q["stem"] or "香蕉插座" in q["stem"]:
                        idx = i
                        break
                if idx is None:
                    idx = len(p["questions"]) - 1
                p["questions"].insert(idx + 1, dict(DL_QUESTION))
                print("已加回数据记录仪题（插入位置", idx + 2, "）")

    # 2) 还原模拟18 第3题
    for p in bank["papers"]:
        for q in p["questions"]:
            if q["stem"] == "错误的是" and any("数据记录器必须位于易于获取的位置" in o["text"] and "25分钟" not in o["text"] for o in q["options"]):
                for o in q["options"]:
                    if o["key"] == "A" and o["text"] == "数据记录器必须位于易于获取的位置":
                        o["text"] = "数据记录器必须位于易于获取的位置，以便在25分钟内被安装，移出以及更换在一辆比赛状态的赛车上。"
                if "A" not in q["answer"]:
                    q["answer"] = ["A", "D"]
                    print(f"已还原 {p['name']} 第{q['number']}题：选项A、答案{q['answer']}")

    # 3) 重新编号
    for p in bank["papers"]:
        for i, q in enumerate(p["questions"]):
            q["number"] = i + 1

    total = sum(len(p["questions"]) for p in bank["papers"])
    print("总题数:", total)

    with io.open(BANK_JSON, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=2)
    with io.open(BANK_JS, "w", encoding="utf-8") as f:
        f.write("window.FSC_QUESTION_BANK = " + json.dumps(bank, ensure_ascii=False) + ";\n")
    print("已更新。")

if __name__ == "__main__":
    main()
