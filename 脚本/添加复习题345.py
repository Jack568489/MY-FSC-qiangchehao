# -*- coding: utf-8 -*-
"""把《电控新生复习题》第 3、4、5 题（截图题原文）写入 paper_34。"""
import json
import pathlib

ROOT = pathlib.Path(r"D:\0-WorkSpace\FSC\抢车号模拟器")
PROG = ROOT / "抢车号模拟器程序"
LIB = ROOT / "抢车号题库"
PAPER_ID = "paper_34"

QUESTIONS = [
    {
        "type": "single",
        "stem": "当赛车在待驶状态下，ESO 必须能在____s 内移除 HVD。",
        "options": [
            {"key": "A", "text": "5s"},
            {"key": "B", "text": "10s"},
            {"key": "C", "text": "15s"},
            {"key": "D", "text": "20s"},
        ],
        "answer": ["B"],
    },
    {
        "type": "single",
        "stem": "已知某队驱动系统最大电压为 590V，预充电阻为 750Ω，总线电容为 0.3mF，AIR- 和预充继电器闭合后，经过多长时间电压上升到最低标准并闭合 AIR+？",
        "options": [
            {"key": "A", "text": "0.67s"},
            {"key": "B", "text": "0.52s"},
            {"key": "C", "text": "0.32s"},
            {"key": "D", "text": "0.89s"},
        ],
        "answer": ["A"],
    },
    {
        "type": "single",
        "stem": "下列关于动力系统设计正确的一项是",
        "options": [
            {"key": "A", "text": "电动机、电池或者高压电子设备仅可以使用水、油或水箱保护剂作冷却液，严禁使用其他任何添加剂"},
            {"key": "B", "text": "溢流罐必须能够贮存沸水而不变形，位于防火墙之后、车手肩膀高度以下，使用塑料扎带或其他固定件牢固安装在底盘上"},
            {"key": "C", "text": "所有当发动机运转而车辆保持静止时旋转的任何零部件必须使用手指护罩遮挡，手指护罩可以使用碳纤维材料"},
            {"key": "D", "text": "牵引电机必须有一个外壳或独立的防护罩，防护罩由 1.5mm 无孔铝合金 6061-T6 或同等材料制成"},
        ],
        "answer": ["C"],
    },
]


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
    for x in QUESTIONS:
        if any(ck(q) == ck(x) for p in bank["papers"] for q in p["questions"]):
            raise SystemExit(f"题库已存在同题：{x['stem'][:20]}")

    nxt = max((q["number"] for q in paper["questions"]), default=0)
    for i, x in enumerate(QUESTIONS):
        nxt += 1
        paper["questions"].append({
            "number": nxt,
            "type": x["type"],
            "stem": x["stem"],
            "options": x["options"],
            "answer": list(x["answer"]),
            "answer_source": "复习题",
            "raw_stem": x["stem"],
            "warnings": [],
            "groups": ["电气"],
        })
    (PROG / "题库.json").write_bytes(dump_pretty(bank).encode("utf-8"))
    (PROG / "题库.js").write_bytes(dump_compact(bank).encode("utf-8"))

    master = load_json(LIB / "总题库.json")
    if any(q["stem"] in [x["stem"] for x in QUESTIONS] for q in master["questions"]):
        raise SystemExit("总题库已存在同题")
    nid = max(q["id"] for q in master["questions"])
    for x in QUESTIONS:
        nid += 1
        master["questions"].append({
            "id": nid, "stem": x["stem"], "type": x["type"], "options": x["options"],
            "answer": list(x["answer"]), "groups": ["电气"], "source": "电控新生复习题",
        })
    master["total"] = len(master["questions"])
    (LIB / "总题库.json").write_bytes(dump_pretty(master).encode("utf-8"))

    md_path = LIB / "总题库.md"
    md = md_path.read_bytes().decode("utf-8")
    old_line = f"> 共 {master['total'] - len(QUESTIONS)} 道（已去重，按内容唯一）。出题以此文档为准。"
    new_line = f"> 共 {master['total']} 道（已去重，按内容唯一）。出题以此文档为准。"
    if old_line not in md:
        raise SystemExit("总题库.md 题数行未找到")
    md = md.replace(old_line, new_line, 1)
    start = master["total"] - len(QUESTIONS) + 1
    blocks = []
    for k, x in enumerate(QUESTIONS):
        idx = start + k
        blocks.append(f"## {idx}. 【单选】 {x['stem']}　<答案 {'、'.join(x['answer'])}>")
        for o in x["options"]:
            blocks.append(f"- {o['key']}. {o['text']}" + (" ✓" if o["key"] in x["answer"] else ""))
        blocks.append("`分组：电气　来源：电控新生复习题`")
    md = md + "\r\n" + "\r\n\r\n".join(blocks)
    md_path.write_bytes(md.encode("utf-8"))

    print("paper_34 questions:", len(paper["questions"]),
          "| total:", sum(len(p["questions"]) for p in bank["papers"]),
          "| master:", master["total"])


if __name__ == "__main__":
    main()
