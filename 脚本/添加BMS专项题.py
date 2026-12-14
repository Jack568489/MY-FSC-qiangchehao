# -*- coding: utf-8 -*-
"""新增「BMS 专项」卷，写入进阶版 BMS 软硬件综合多选题（6 选 3）。

同步更新：
- 抢车号模拟器程序/题库.json、题库.js
- 抢车号题库/总题库.json、总题库.md
"""
import json
import pathlib

ROOT = pathlib.Path(r"D:\0-WorkSpace\FSC\抢车号模拟器")
PROG = ROOT / "抢车号模拟器程序"
LIB = ROOT / "抢车号题库"

PAPER_ID = "paper_33"
PAPER_NAME = "BMS 专项"
SOURCE = "BMS 专项"
GROUPS = ["电气"]

STEM = ("某电动方程式赛车电池箱 BMS 由 AFE 采样板、主控 MCU、电流传感器、"
        "绝缘监测（IMD）、主/预充继电器驱动和 CAN 通信组成。"
        "以下关于 BMS 软硬件设计的说法，正确的有：")

OPTIONS = [
    ("A", "单体采样线虚接时，AFE 可能读到 0 V 或漂移值，软件应结合采样开路检测与相邻单体、总压的合理性判断，"
          "而不是把 0 V 直接当作真实电压"),
    ("B", "SOC 估算只需安时积分，满充时清零即可，不必结合 OCV 修正或容量、温度补偿"),
    ("C", "预充阶段软件应监测母线电压上升，在规定时间内未达阈值时断开预充继电器并记录故障；预充电阻用于限制浪涌电流"),
    ("D", "单体过压保护采用 100 ms 确认时间，为简化调度，可与 1 ms 采样任务放在同一优先级、同一周期内顺次执行，"
          "即可保证确认时间准确"),
    ("E", "发生单体过压、过温等严重故障时，既要有软件判定后断开 AIR 的路径，也应有不依赖主控软件正常运行的"
          "独立保护（硬件比较、看门狗）兜底"),
    ("F", "绝缘监测（IMD）可完全依靠 BMS 主控软件的周期任务完成判断，无需独立硬件测量通道"),
]

ANSWER = ["A", "C", "E"]

QUESTION = {
    "type": "multi",
    "stem": STEM,
    "options": [{"key": k, "text": t} for k, t in OPTIONS],
    "answer": ANSWER,
}


def load_json(path):
    return json.loads(path.read_bytes().decode("utf-8"))


def dump_pretty(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2).replace("\n", "\r\n")


def dump_compact(obj):
    return "window.FSC_QUESTION_BANK = " + json.dumps(obj, ensure_ascii=False) + ";\r\n"


def main():
    # ---------- 1. 网页题库 ----------
    bank = load_json(PROG / "题库.json")
    if any(p["id"] == PAPER_ID for p in bank["papers"]):
        raise SystemExit(f"{PAPER_ID} 已存在，放弃写入")
    if any(p["name"] == PAPER_NAME for p in bank["papers"]):
        raise SystemExit(f"卷名 {PAPER_NAME} 已存在")

    bank["papers"].append({
        "id": PAPER_ID,
        "name": PAPER_NAME,
        "source": SOURCE,
        "questions": [{
            "number": 1,
            "type": QUESTION["type"],
            "stem": QUESTION["stem"],
            "options": QUESTION["options"],
            "answer": QUESTION["answer"],
            "answer_source": "BMS 设计",
            "raw_stem": QUESTION["stem"],
            "warnings": [],
            "groups": list(GROUPS),
        }],
    })
    (PROG / "题库.json").write_bytes(dump_pretty(bank).encode("utf-8"))
    (PROG / "题库.js").write_bytes(dump_compact(bank).encode("utf-8"))

    # ---------- 2. 总题库 JSON ----------
    master = load_json(LIB / "总题库.json")
    if any(q["stem"] == STEM for q in master["questions"]):
        raise SystemExit("总题库已存在同题，放弃写入")
    next_id = max(q["id"] for q in master["questions"]) + 1
    master["questions"].append({
        "id": next_id,
        "stem": STEM,
        "type": QUESTION["type"],
        "options": QUESTION["options"],
        "answer": list(ANSWER),
        "groups": list(GROUPS),
        "source": SOURCE,
    })
    master["total"] = len(master["questions"])
    (LIB / "总题库.json").write_bytes(dump_pretty(master).encode("utf-8"))

    # ---------- 3. 总题库 Markdown ----------
    md_path = LIB / "总题库.md"
    md = md_path.read_bytes().decode("utf-8")
    old_line = f"> 共 {master['total'] - 1} 道（已去重，按内容唯一）。出题以此文档为准。"
    new_line = f"> 共 {master['total']} 道（已去重，按内容唯一）。出题以此文档为准。"
    if old_line not in md:
        raise SystemExit("总题库.md 的题数行未找到，放弃写入")
    md = md.replace(old_line, new_line, 1)

    lines = [f"## {next_id}. 【多选】 {STEM}　<答案 {'、'.join(ANSWER)}>"]
    for key, text in OPTIONS:
        lines.append(f"- {key}. {text}" + (" ✓" if key in ANSWER else ""))
    lines.append(f"`分组：{'、'.join(GROUPS)}　来源：{SOURCE}`")
    md = md + "\r\n" + "\r\n".join(lines)
    md_path.write_bytes(md.encode("utf-8"))

    print("paper:", PAPER_ID, PAPER_NAME, "| papers:", len(bank["papers"]),
          "| bank questions:", sum(len(p["questions"]) for p in bank["papers"]))
    print("master total:", master["total"], "| new id:", next_id)


if __name__ == "__main__":
    main()
