# -*- coding: utf-8 -*-
"""把《电控新生复习题》第 6 题写入 paper_34（答案 ABC，多选）。"""
import json
import pathlib

ROOT = pathlib.Path(r"D:\0-WorkSpace\FSC\抢车号模拟器")
PROG = ROOT / "抢车号模拟器程序"
LIB = ROOT / "抢车号题库"
PAPER_ID = "paper_34"

QUESTION = {
    "type": "multi",
    "stem": "下列说法错误的是",
    "options": [
        {"key": "A", "text": "惯性开关必须是安全回路的一部分，以保证纵向撞击可以断开上述回路，且惯性开关能够在 10s 内自动复位。"},
        {"key": "B", "text": "FSEC 赛车上可能导电的部件，如完全涂层包裹的金属零件、碳纤维零件等，且在距离驱动系统的任何部件 100mm 及以内的距离，必须对 LVS 地电阻高于 100Ω。"},
        {"key": "C", "text": "在 FSEC 赛车电气系统的最高驱动电压或 220V（取最大值）测试下，回路之间电阻大于等于 500Ω/V，这不符合电气隔离条件。"},
        {"key": "D", "text": "增压发动机的进气顺序可以是：空滤 - 增压器 - 进气限流阀 - 中冷器 - 节气门 - 发动机"},
    ],
    "answer": ["A", "B", "C"],
}


def load_json(p):
    return json.loads(p.read_bytes().decode("utf-8"))


def dump_pretty(o):
    return json.dumps(o, ensure_ascii=False, indent=2).replace("\n", "\r\n")


def dump_compact(o):
    return "window.FSC_QUESTION_BANK = " + json.dumps(o, ensure_ascii=False) + ";\r\n"


def main():
    bank = load_json(PROG / "题库.json")
    paper = next((p for p in bank["papers"] if p["id"] == PAPER_ID), None)
    if paper is None:
        raise SystemExit("未找到 paper_34")

    def ck(q):
        return (q["stem"], tuple(o["text"] for o in q["options"]))
    if any(ck(q) == ck(QUESTION) for p in bank["papers"] for q in p["questions"]):
        raise SystemExit("题库已存在同题")

    nxt = max((q["number"] for q in paper["questions"]), default=0) + 1
    paper["questions"].append({
        "number": nxt,
        "type": QUESTION["type"],
        "stem": QUESTION["stem"],
        "options": QUESTION["options"],
        "answer": list(QUESTION["answer"]),
        "answer_source": "复习题",
        "raw_stem": QUESTION["stem"],
        "warnings": [],
        "groups": ["电气"],
    })
    (PROG / "题库.json").write_bytes(dump_pretty(bank).encode("utf-8"))
    (PROG / "题库.js").write_bytes(dump_compact(bank).encode("utf-8"))

    master = load_json(LIB / "总题库.json")
    if any(q["stem"] == QUESTION["stem"] and sorted(o["text"] for o in q["options"]) == sorted(o["text"] for o in QUESTION["options"])
           for q in master["questions"]):
        raise SystemExit("总题库已存在同题")
    nid = max(q["id"] for q in master["questions"]) + 1
    master["questions"].append({
        "id": nid, "stem": QUESTION["stem"], "type": QUESTION["type"],
        "options": QUESTION["options"], "answer": list(QUESTION["answer"]),
        "groups": ["电气"], "source": "电控新生复习题",
    })
    master["total"] = len(master["questions"])
    (LIB / "总题库.json").write_bytes(dump_pretty(master).encode("utf-8"))

    md_path = LIB / "总题库.md"
    md = md_path.read_bytes().decode("utf-8")
    old_line = f"> 共 {master['total'] - 1} 道（已去重，按内容唯一）。出题以此文档为准。"
    new_line = f"> 共 {master['total']} 道（已去重，按内容唯一）。出题以此文档为准。"
    if old_line not in md:
        raise SystemExit("总题库.md 题数行未找到")
    md = md.replace(old_line, new_line, 1)
    lines = [f"## {nid}. 【多选】 {QUESTION['stem']}　<答案 {'、'.join(QUESTION['answer'])}>"]
    for o in QUESTION["options"]:
        lines.append(f"- {o['key']}. {o['text']}" + (" ✓" if o["key"] in QUESTION["answer"] else ""))
    lines.append("`分组：电气　来源：电控新生复习题`")
    md = md + "\r\n" + "\r\n".join(lines)
    md_path.write_bytes(md.encode("utf-8"))

    print("paper_34 questions:", len(paper["questions"]),
          "| total:", sum(len(p["questions"]) for p in bank["papers"]),
          "| master:", master["total"], "| new id:", nid)


if __name__ == "__main__":
    main()
