# -*- coding: utf-8 -*-
"""把《电控新生复习题（答案版）》去重后需保留的题写入题库（paper_34）。

保留口径：仅当与现题库“几乎一模一样”才跳过，其余保留。
最终保留：
- 第 22 题（驾驶舱熄火按钮，单选）
- 第 31 题（正确的是，多选；与题库仅选项 D 30mm/20mm 不同）

其余文字题与题库几乎一模一样（含仅错别字“以知/已知”、全角/半角标点差异）均跳过；
第 3–11 题题干是截图、第 39 题文档截断，无法可靠转录，未入库。
"""
import json
import pathlib

ROOT = pathlib.Path(r"D:\0-WorkSpace\FSC\抢车号模拟器")
PROG = ROOT / "抢车号模拟器程序"
LIB = ROOT / "抢车号题库"

PAPER_ID = "paper_34"
PAPER_NAME = "电控新生复习题"
SOURCE = "电控新生复习题（答案版）"

QUESTIONS = [
    {
        "type": "single",
        "stem": "一个熄火按钮必须作为驾驶舱熄火按钮。不符合驾驶舱熄火按钮的要求是",
        "options": [
            {"key": "A", "text": "在按钮附近必须贴有一个蓝底白边红色闪电的三角形国际电气标志"},
            {"key": "B", "text": "最大直径为 24 毫米"},
            {"key": "C", "text": "必须安装在车手系紧安全带时仍然可轻易碰到的位置"},
            {"key": "D", "text": "安装在车手处于紧急状况下或慌乱下也能易于操控的位置"},
        ],
        "answer": ["B"],
    },
    {
        "type": "multi",
        "stem": "正确的是：",
        "options": [
            {"key": "A", "text": "LVS 接地测量点应为蓝色且带有“GND”的标记"},
            {"key": "B", "text": "电机能对加速踏板信号做出响应的状态即视为进入待驶状态"},
            {"key": "C", "text": "当电池箱被移除时，放电电路不能继续为中间回路的电容放电"},
            {"key": "D", "text": "当驱动系统电压为265V DC时，驱动系统和低压系统同时存在于一个壳体中的隔离距离至少为30mm"},
        ],
        "answer": ["B", "D"],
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
    if any(p["id"] == PAPER_ID for p in bank["papers"]):
        raise SystemExit(f"{PAPER_ID} 已存在")
    if any(p["name"] == PAPER_NAME for p in bank["papers"]):
        raise SystemExit(f"卷名 {PAPER_NAME} 已存在")

    def ck(q):
        return (q["stem"], tuple(o["text"] for o in q["options"]))
    if any(ck(q) == ck(x) for p in bank["papers"] for q in p["questions"] for x in QUESTIONS):
        raise SystemExit("题库已存在同题")

    questions = [{
        "number": i + 1,
        "type": q["type"],
        "stem": q["stem"],
        "options": q["options"],
        "answer": list(q["answer"]),
        "answer_source": "复习题",
        "raw_stem": q["stem"],
        "warnings": [],
        "groups": ["电气"],
    } for i, q in enumerate(QUESTIONS)]

    bank["papers"].append({"id": PAPER_ID, "name": PAPER_NAME, "source": SOURCE, "questions": questions})
    (PROG / "题库.json").write_bytes(dump_pretty(bank).encode("utf-8"))
    (PROG / "题库.js").write_bytes(dump_compact(bank).encode("utf-8"))

    master = load_json(LIB / "总题库.json")
    if any(q["stem"] in [x["stem"] for x in QUESTIONS] for q in master["questions"]):
        raise SystemExit("总题库已存在同题")
    nid = max(q["id"] for q in master["questions"]) + 1
    for q in QUESTIONS:
        master["questions"].append({
            "id": nid, "stem": q["stem"], "type": q["type"], "options": q["options"],
            "answer": list(q["answer"]), "groups": ["电气"], "source": PAPER_NAME,
        })
        nid += 1
    master["total"] = len(master["questions"])
    (LIB / "总题库.json").write_bytes(dump_pretty(master).encode("utf-8"))

    md_path = LIB / "总题库.md"
    md = md_path.read_bytes().decode("utf-8")
    old_line = f"> 共 {master['total'] - len(QUESTIONS)} 道（已去重，按内容唯一）。出题以此文档为准。"
    new_line = f"> 共 {master['total']} 道（已去重，按内容唯一）。出题以此文档为准。"
    if old_line not in md:
        raise SystemExit("总题库.md 题数行未找到")
    md = md.replace(old_line, new_line, 1)
    for q in QUESTIONS:
        nid -= 0
    # 重新按顺序写 markdown
    start = master["total"] - len(QUESTIONS) + 1
    blocks = []
    for k, q in enumerate(QUESTIONS):
        idx = start + k
        blocks.append(f"## {idx}. 【{'多选' if len(q['answer']) > 1 else '单选'}】 {q['stem']}　<答案 {'、'.join(q['answer'])}>")
        for o in q["options"]:
            blocks.append(f"- {o['key']}. {o['text']}" + (" ✓" if o["key"] in q["answer"] else ""))
        blocks.append(f"`分组：电气　来源：{PAPER_NAME}`")
    md = md + "\r\n" + "\r\n\r\n".join(blocks)
    md_path.write_bytes(md.encode("utf-8"))

    print("paper_34 questions:", len(questions), "| total:", sum(len(p["questions"]) for p in bank["papers"]),
          "| master:", master["total"])


if __name__ == "__main__":
    main()
