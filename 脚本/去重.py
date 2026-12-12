# -*- coding: utf-8 -*-
"""全局去重：按题干+选项内容判重，保留首个出现；生成总题库文档。"""
import io, json, os, re
from collections import OrderedDict

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK_JSON = os.path.join(HERE, "抢车号模拟器", "题库.json")
BANK_JS = os.path.join(HERE, "抢车号模拟器", "题库.js")
MASTER_MD = os.path.join(HERE, "抢车号题库", "总题库.md")
MASTER_JSON = os.path.join(HERE, "抢车号题库", "总题库.json")

def norm(s):
    s = re.sub(r"\s+", "", s)
    for fw, hw in zip("ＡＢＣＤＥＦ", "ABCDEF"):
        s = s.replace(fw, hw)
    for fw, hw in zip("，。（）【】？：；、", ",.()[]?:;,"):
        s = s.replace(fw, hw)
    return s

def content_key(q):
    stem = norm(q["stem"])
    opts = "|".join(sorted(norm(o["text"]) for o in q["options"]))
    return stem + "||" + opts

def main():
    bank = json.load(io.open(BANK_JSON, encoding="utf-8"))
    seen = set()
    removed = []
    total_before = 0

    for p in bank["papers"]:
        kept = []
        for q in p["questions"]:
            total_before += 1
            k = content_key(q)
            if k in seen:
                removed.append((p["name"], q["number"], q["stem"][:40]))
                continue
            seen.add(k)
            kept.append(q)
        for i, q in enumerate(kept):
            q["number"] = i + 1
        p["questions"] = kept

    total_after = sum(len(p["questions"]) for p in bank["papers"])
    print(f"去重前 {total_before} 条 -> 去重后 {total_after} 条，删除 {len(removed)} 条重复")

    # 重新按固定顺序编号，生成扁平总题库
    master = []
    for p in bank["papers"]:
        for q in p["questions"]:
            master.append({
                "id": len(master) + 1,
                "stem": q["stem"],
                "type": q["type"],
                "options": q["options"],
                "answer": q["answer"],
                "groups": q.get("groups", []),
                "source": p["name"],
            })

    # 写题库
    with io.open(BANK_JSON, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=2)
    with io.open(BANK_JS, "w", encoding="utf-8") as f:
        f.write("window.FSC_QUESTION_BANK = " + json.dumps(bank, ensure_ascii=False) + ";\n")

    # 写总题库 json
    with io.open(MASTER_JSON, "w", encoding="utf-8") as f:
        json.dump({"total": len(master), "questions": master}, f, ensure_ascii=False, indent=2)

    # 写总题库 markdown（单文档）
    md = ["# FSC 抢车号 总题库\n", f"> 共 {len(master)} 道（已去重，按内容唯一）。出题以此文档为准。\n"]
    for q in master:
        tag = "【多选】" if q["type"] == "multi" else "【单选】"
        ans = "、".join(q["answer"])
        grp = "、".join(q["groups"]) if q["groups"] else "未分组"
        md.append(f"\n## {q['id']}. {tag} {q['stem']}　<答案 {ans}>")
        for o in q["options"]:
            mark = " ✓" if o["key"] in q["answer"] else ""
            md.append(f"- {o['key']}. {o['text']}{mark}")
        md.append(f"`分组：{grp}　来源：{q['source']}`")
    with io.open(MASTER_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    print("已生成:", MASTER_MD, MASTER_JSON)
    print("题库已更新:", BANK_JSON, BANK_JS)

if __name__ == "__main__":
    main()
