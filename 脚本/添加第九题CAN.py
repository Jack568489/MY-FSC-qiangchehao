# -*- coding: utf-8 -*-
"""把《电控新生复习题》第 9 题（CAN 报文解析）写入 paper_34。

答案：X=0xF，Y=0xD（完整报文 5D C4 61 60 86 AF 11 9F）。
"""
import json
import pathlib

ROOT = pathlib.Path(r"D:\0-WorkSpace\FSC\抢车号模拟器")
PROG = ROOT / "抢车号模拟器程序"
LIB = ROOT / "抢车号题库"

PAPER_ID = "paper_34"

STEM = ("某车队仪表接收来自 VCU 整理发送的 CAN 报文用于显示，其数据定义如下（小端模式，ID=0x277，周期 20 ms）："
        "蓄电池电压(起始位53/长度11/比例0.01/偏移0/V)；"
        "动力电池电压(40/13/0.1/0/V)；"
        "电机转速(24/16/0.5/-10000/r/min)；"
        "电池电流(10/14/0.1/-500/A)；"
        "刹车指示(4/6/1/0，0xC未踩、0x5已踩)；"
        "转速红区标志(2/2/1/0，0x00<3000转、0x01 3000~5000转、0x02 5000~7000转、0x03>7000转)；"
        "超功率标志(0/2/1/0，0x00<50kW、0x01 50~70kW、0x02 70~80kW、0x03>80kW)。"
        "已知某时刻车手踩下刹车时，低压蓄电池电压为 12.72 V，此时刻该报文数据内容为 5(Y) C4 61 60 86 AF 11 9(X)，"
        "则 X、Y 的实际数值分别为（ ）。（16 进制）")

QUESTION = {
    "type": "single",
    "stem": STEM,
    "options": [
        {"key": "A", "text": "X=0xE，Y=0xC"},
        {"key": "B", "text": "X=0xF，Y=0xD"},
        {"key": "C", "text": "X=0x9，Y=0xE"},
        {"key": "D", "text": "X=0x6，Y=0x8"},
    ],
    "answer": ["B"],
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
    question = {
        "number": nxt,
        "type": QUESTION["type"],
        "stem": QUESTION["stem"],
        "options": QUESTION["options"],
        "answer": list(QUESTION["answer"]),
        "answer_source": "复习题",
        "raw_stem": QUESTION["stem"],
        "warnings": [],
        "groups": ["电气"],
    }
    paper["questions"].append(question)
    (PROG / "题库.json").write_bytes(dump_pretty(bank).encode("utf-8"))
    (PROG / "题库.js").write_bytes(dump_compact(bank).encode("utf-8"))

    master = load_json(LIB / "总题库.json")
    if any(q["stem"] == QUESTION["stem"] for q in master["questions"]):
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
    lines = [f"## {nid}. 【单选】 {QUESTION['stem']}　<答案 {'、'.join(QUESTION['answer'])}>"]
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
