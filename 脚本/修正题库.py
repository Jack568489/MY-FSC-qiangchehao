# -*- coding: utf-8 -*-
"""按 2026 新规则修正现有题库中答案失效的题目。"""
import io, json, os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 工作区根目录
BANK_JSON = os.path.join(HERE, "抢车号模拟器", "题库.json")
BANK_JS = os.path.join(HERE, "抢车号模拟器", "题库.js")

# 修正项: (卷名, 题号, 选项字母, 旧文本片段, 新文本片段)
FIXES = [
    ("电车抢车号模拟18", 7, "B", "不得超过 24 人", "不得超过 29 人"),
    ("电车抢车号模拟12 ", 13, "D", "隔离距离至少为30mm", "隔离距离至少为20mm"),
]

def extra_fixes(bank):
    """修复历史解析遗留：模拟11 第7题多余选项E、第8题题干断裂。"""
    for p in bank["papers"]:
        if p["name"].strip() == "电车抢车号模拟11":
            q7 = next((q for q in p["questions"] if q["number"] == 7), None)
            q8 = next((q for q in p["questions"] if q["number"] == 8), None)
            if q7:
                q7["options"] = [o for o in q7["options"] if o["key"] != "E"]
            if q8 and q8["stem"] == "mmC":
                q8["stem"] = "无线电信号收发器的位置应该在车手--侧，前--环，且离地高度不得超过-- mm"
                q8["raw_stem"] = q8["stem"]
    return bank

def main():
    bank = json.load(io.open(BANK_JSON, encoding="utf-8"))
    applied = 0
    for p in bank["papers"]:
        for q in p["questions"]:
            for fname, qnum, okey, old, new in FIXES:
                if p["name"].strip() == fname.strip() and q["number"] == qnum:
                    for o in q["options"]:
                        if o["key"] == okey and old in o["text"]:
                            o["text"] = o["text"].replace(old, new)
                            applied += 1
                            print(f"修正: {fname} 第{qnum}题 选项{okey}: {old} -> {new}")
    bank = extra_fixes(bank)
    with io.open(BANK_JSON, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=2)
    with io.open(BANK_JS, "w", encoding="utf-8") as f:
        f.write("window.FSC_QUESTION_BANK = " + json.dumps(bank, ensure_ascii=False) + ";\n")
    print("题库已更新。")

if __name__ == "__main__":
    main()
