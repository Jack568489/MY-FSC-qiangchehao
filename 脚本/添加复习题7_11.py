# -*- coding: utf-8 -*-
"""把《电控新生复习题》第 7、8、10、11 题写入 paper_34。"""
import json
import pathlib

ROOT = pathlib.Path(r"D:\0-WorkSpace\FSC\抢车号模拟器")
PROG = ROOT / "抢车号模拟器程序"
LIB = ROOT / "抢车号题库"
PAPER_ID = "paper_34"

QUESTIONS = [
    {
        "type": "multi",
        "stem": "以下关于电动和无人驾驶方程式赛车中“动力系统”相关装置的说法不正确的是？",
        "options": [
            {"key": "A", "text": "溢流瓶固定件与管子能持续承受至少 100℃以上的高温即可"},
            {"key": "B", "text": "超过保护罩材料要求的车身覆盖件作为动力系统保护罩的一部分"},
            {"key": "C", "text": "润滑系统的溢流瓶可由使用聚对苯二甲酸乙二醇酯材质的水瓶改装而来"},
            {"key": "D", "text": "手指护罩可以使用任何材料制成，保证 12mm（1/2 英寸）直径的物体无法通过该护罩即可"},
        ],
        "answer": ["A", "C", "D"],
    },
    {
        "type": "multi",
        "stem": "假设某车队的驱动系统的额定电压为 350V DC，电机控制器电容量为 900uF，以下哪些参数的电阻可以作车队放电回路中的放电电阻（）",
        "options": [
            {"key": "A", "text": "1 千欧，100w"},
            {"key": "B", "text": "2 千欧，75w"},
            {"key": "C", "text": "3 千欧，50w"},
            {"key": "D", "text": "4.7 千欧，50w"},
        ],
        "answer": ["B", "C"],
    },
    {
        "type": "multi",
        "stem": "以下说法错误的有（）",
        "options": [
            {"key": "A", "text": "电池箱外部前、后隔板高度 45cm，左、右隔板高度 40cm，内部可以使用高度 35cm 的隔板"},
            {"key": "B", "text": "在安全回路中，HVD 互锁的位置可以在 TSMS 和 AIRs 之间"},
            {"key": "C", "text": "在驱动系统操作时，非 ESO 队员不可以进行协助作业"},
            {"key": "D", "text": "因整车具有较好的绝缘保护，高低压系统可以通过同一个导线管或连接器"},
        ],
        "answer": ["C", "D"],
    },
    {
        "type": "single",
        "stem": "已知单体电芯额定电压 3.7V，最大电压 4.2V，重量 120g，容量为 7ah，现使用此电芯进行电池箱设计，以下电池箱串并联方式，模组数，额定电压(v)，额定能量(kwh)正确的是？",
        "options": [
            {"key": "A", "text": "1P150S、5、555、3.89"},
            {"key": "B", "text": "2P140S、6、518、7.25"},
            {"key": "C", "text": "3P120S、8、444、10.58"},
            {"key": "D", "text": "4P100S、7、370、10.36"},
        ],
        "answer": ["B"],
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
    for x in QUESTIONS:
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
        tag = "多选" if len(x["answer"]) > 1 else "单选"
        blocks.append(f"## {idx}. 【{tag}】 {x['stem']}　<答案 {'、'.join(x['answer'])}>")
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
