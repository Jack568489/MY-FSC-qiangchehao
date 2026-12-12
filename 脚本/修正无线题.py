# -*- coding: utf-8 -*-
"""修正无线通讯题，并扫描新题题干是否有明显残缺。"""
import io, json, os, re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK_JSON = os.path.join(HERE, "抢车号模拟器", "题库.json")
BANK_JS = os.path.join(HERE, "抢车号模拟器", "题库.js")

def main():
    bank = json.load(io.open(BANK_JSON, encoding="utf-8"))
    fixed = 0
    for p in bank["papers"]:
        for q in p["questions"]:
            if "无线电信号收发器在动态赛越过后禁止做什么" in q["stem"]:
                q["stem"] = "无人车在动态赛中越过起跑线后至越过终点线之前，禁止通过无线通信方式做什么？"
                q["raw_stem"] = q["stem"]
                for o in q["options"]:
                    if o["key"] == "C":
                        o["text"] = "更改参数、发送命令或进行软件更改"
                fixed += 1
                print(f"修正: {p['name']} 第{q['number']}题")
    print("修正题数:", fixed)

    # 扫描新题（组别专项新题）题干里可能残缺的模式
    suspicious = ["越过后", "为多少？？", "  ？", "，，", "。。", "什么？？"]
    for p in bank["papers"]:
        if p["name"] != "组别专项新题":
            continue
        for q in p["questions"]:
            for s in suspicious:
                if s in q["stem"]:
                    print(f"疑似残缺 [{q['groups'][0]}] {q['stem'][:40]}")

    with io.open(BANK_JSON, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=2)
    with io.open(BANK_JS, "w", encoding="utf-8") as f:
        f.write("window.FSC_QUESTION_BANK = " + json.dumps(bank, ensure_ascii=False) + ";\n")
    print("已更新。")

if __name__ == "__main__":
    main()
