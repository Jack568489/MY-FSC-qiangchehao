# -*- coding: utf-8 -*-
"""修正模拟18 第3题：移除数据记录仪“安装时间”说法。"""
import io, json, os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK_JSON = os.path.join(HERE, "抢车号模拟器", "题库.json")
BANK_JS = os.path.join(HERE, "抢车号模拟器", "题库.js")

def main():
    bank = json.load(io.open(BANK_JSON, encoding="utf-8"))
    for p in bank["papers"]:
        for q in p["questions"]:
            if q["stem"] == "错误的是" and len(q["answer"]) == 2:
                has_dl = any("数据记录器" in o["text"] and "25分钟" in o["text"] for o in q["options"])
                if has_dl:
                    for o in q["options"]:
                        if "数据记录器" in o["text"] and "25分钟" in o["text"]:
                            o["text"] = "数据记录器必须位于易于获取的位置"
                            print(f"修正: {p['name']} 第{q['number']}题 选项{o['key']}")
                    # 移除该选项对应的答案字母（A），保留 D
                    removed = [k for o in q["options"] for k in [o["key"]] if o["key"] in q["answer"] and o["key"] not in [x["key"] for x in q["options"]]]
                    # 重新计算：答案只保留仍为错误选项的字母
                    q["answer"] = [o["key"] for o in q["options"] if o["key"] in q["answer"] and "数据记录器" not in o["text"]]
                    # 更简单：把答案里的 A 去掉
                    q["answer"] = [a for a in q["answer"] if a != "A"]
                    print(f"  答案调整为: {q['answer']}")
    with io.open(BANK_JSON, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=2)
    with io.open(BANK_JS, "w", encoding="utf-8") as f:
        f.write("window.FSC_QUESTION_BANK = " + json.dumps(bank, ensure_ascii=False) + ";\n")
    print("已更新。")

if __name__ == "__main__":
    main()
