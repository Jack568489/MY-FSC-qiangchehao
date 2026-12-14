# -*- coding: utf-8 -*-
"""新增 19 道「空套」专项题（纯空套标签），使空套组从 11 道扩充到 30 道。

考点均来自 2026 规则 T9（车身与空气动力学装置）及 T4.22.2 / D13.1.4 等，
并避开题库已有考点（200N/25mm/5mm、5mm/3mm 圆角、700/250mm 长度、1200/500mm 高度、角度/位置调整等）。
"""
import json
import pathlib

ROOT = pathlib.Path(r"D:\0-WorkSpace\FSC\抢车号模拟器")
PROG = ROOT / "抢车号模拟器程序"
LIB = ROOT / "抢车号题库"

PAPER_ID = "paper_35"
PAPER_NAME = "空套专项"
SOURCE = "空套专项"

Q = [
    ("single", "关于空气动力学装置的定义，以下说法正确的是：",
     ["空气动力学装置仅指安装在赛车尾部的尾翼",
      "空气动力学装置是安装在赛车上用来引导车身气流、从而增加下压力并/或降低阻力的特殊结构，包括但不限于翼片、扩散器、分离器、端板等",
      "常规设计的车身或鼻锥一律视为空气动力学装置",
      "只有能产生下压力的部件才属于空气动力学装置"], ["B"]),
    ("single", "关于空气动力学装置的驱动方式，以下说法正确的是：",
     ["允许使用电动装置主动调节翼片角度",
      "禁止使用有动力驱动的可以控制空气流动的装置，专为散热的风扇除外",
      "允许使用动力地面效应装置",
      "允许使用风扇直接为空气动力学装置供能"], ["B"]),
    ("multi", "以下哪些结构属于规则定义的空气动力学装置？",
     ["翼片", "扩散器", "分离器", "制动盘"], ["A", "B", "C"]),
    ("single", "车身前部所有可能触碰车外人员身体的边缘（如车鼻等）的圆角半径不得小于：",
     ["3mm", "5mm", "38mm", "45mm"], ["C"]),
    ("single", "车鼻等车身前部边缘圆角的圆心角至少为：",
     ["30°", "45°", "60°", "90°"], ["B"]),
    ("single", "关于车身开口，以下说法正确的是：",
     ["从赛车最前端到主防滚架之间允许有任意开口",
      "除了驾驶舱必须开口以外，从赛车最前端到主防滚架（或防火墙）之间不允许车身上有深入驾驶舱的开口，允许在前悬架的零件处有微小的开口",
      "车身不允许任何开口",
      "前悬架零件处也不允许开口"], ["B"]),
    ("single", "空气动力学装置的尺寸边界测量时，测量条件为：",
     ["车轮转向任意方向、车内有车手",
      "车轮指向前方、车内没有车手",
      "车轮指向前方、车内有车手",
      "车轮转到最大角度、车内没有车手"], ["B"]),
    ("single", "关于头枕平面的规定，以下说法正确的是：",
     ["头枕平面包含头枕衬垫",
      "头枕可调时应调整至最靠后位置，空气动力学装置（不包括底板）不可超过头枕支撑正面最后位置所在的竖直平面",
      "底板也必须满足头枕平面的限制",
      "头枕平面是头枕最靠前位置的竖直平面"], ["B"]),
    ("single", "从俯视图看，在前轮中心轴线以后、后轮中心轴线以前的区间，空气动力学装置的宽度不得超过：",
     ["通过轮心高度处前轮轮胎最外侧且与底盘中心线平行的竖直平面",
      "通过轮心高度处前轮轮胎最外侧与后轮轮胎最外侧连线的竖直平面",
      "通过轮心高度处后轮轮胎最内侧的竖直平面",
      "车身中心线"], ["B"]),
    ("single", "从俯视图看，在后轮中心轴线以后，空气动力学装置的宽度不得超过：",
     ["通过轮心高度处后轮轮胎最外侧且与底盘中心线平行的竖直平面",
      "通过轮心高度处后轮轮胎最内侧且与底盘中心线平行的竖直平面",
      "通过轮心高度处前轮轮胎最外侧的竖直平面",
      "无限制"], ["B"]),
    ("single", "在前轮中心轴线以前、通过轮心高度处的前轮轮胎最内侧以外围成的区域，空气动力学装置不得高于地面：",
     ["250mm", "500mm", "1200mm", "无限制"], ["A"]),
    ("single", "车身部件在满足以下哪组条件时，其高度不受限制？",
     ["位于前后轴中心线的横向垂直面之间，且在两侧距中心线 400mm 的竖直平面之内",
      "位于前翼区域",
      "位于车尾任意位置",
      "位于车身两侧任意位置"], ["A"]),
    ("single", "空气动力学装置的技术检查中，裁判可以：",
     ["只能在指定位置单向推动",
      "在任何位置向任何方向推动进行检查",
      "只能在静态下检查，不能施加力",
      "只能在赛道行驶中检查"], ["B"]),
    ("single", "若赛道上赛车空气动力学套件出现肉眼可见的大幅度、失控的运动，裁判将：",
     ["出示黑旗示意该赛车中止比赛，直到所有问题得到妥善修复",
      "允许其继续比赛",
      "出示黄旗",
      "直接取消其比赛成绩"], ["A"]),
    ("single", "有定风翼的赛车在推行时，要求：",
     ["由一名车队成员单独推行",
      "必须有两名车队成员分别伴随在其两侧行走",
      "无需特别要求",
      "只能使用推车推行"], ["B"]),
    ("single", "关于前翼和前翼固定装置的安装，以下说法正确的是：",
     ["前翼和前翼固定装置必须能够完全移到防侵平板的后方，且连接点位于防侵平板后方",
      "前翼固定装置应位于防侵平板前方",
      "前翼安装点应位于防侵平板前方",
      "前翼可以任意安装"], ["A"]),
    ("multi", "所有空气动力学装置必须满足以下哪些要求？",
     ["固定装置在静态条件下提供足够的刚性",
      "当车辆移动时不会过度振荡或移动",
      "必须使用液压驱动",
      "必须使用金属材料"], ["A", "B"]),
    ("single", "关于除朝前可能接触行人的定风翼以外的其他可能被人碰到的定风翼边缘，以下说法正确的是：",
     ["可以做成任意锋利的边缘",
      "不能太锋利",
      "必须倒 38mm 圆角",
      "必须倒 5mm 圆角"], ["B"]),
    ("single", "关于车身与空气动力学装置的界定，以下说法正确的是：",
     ["常规设计的车身或鼻锥不视为空气动力学装置，但如果被设计成或可能因空气动力效应产生气动效应，则应视为空气动力学装置",
      "所有车身部件一律视为空气动力学装置",
      "鼻锥即使有气动效应也不算空气动力学装置",
      "车身部件一律不算空气动力学装置"], ["A"]),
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
    for typ, stem, opts, ans in Q:
        obj = {"stem": stem, "options": [{"key": "ABCD"[i], "text": t} for i, t in enumerate(opts)]}
        if any(ck(x) == ck(obj) for p in bank["papers"] for x in p["questions"]):
            raise SystemExit(f"题库已存在同题：{stem[:20]}")

    questions = []
    for i, (typ, stem, opts, ans) in enumerate(Q):
        questions.append({
            "number": i + 1,
            "type": typ,
            "stem": stem,
            "options": [{"key": "ABCD"[k], "text": t} for k, t in enumerate(opts)],
            "answer": list(ans),
            "answer_source": "2026规则",
            "raw_stem": stem,
            "warnings": [],
            "groups": ["空套"],
        })
    bank["papers"].append({"id": PAPER_ID, "name": PAPER_NAME, "source": SOURCE, "questions": questions})
    (PROG / "题库.json").write_bytes(dump_pretty(bank).encode("utf-8"))
    (PROG / "题库.js").write_bytes(dump_compact(bank).encode("utf-8"))

    master = load_json(LIB / "总题库.json")
    stems = [x[1] for x in Q]
    if any(q["stem"] in stems for q in master["questions"]):
        raise SystemExit("总题库已存在同题")
    nid = max(q["id"] for q in master["questions"])
    for typ, stem, opts, ans in Q:
        nid += 1
        master["questions"].append({
            "id": nid, "stem": stem, "type": typ,
            "options": [{"key": "ABCD"[k], "text": t} for k, t in enumerate(opts)],
            "answer": list(ans), "groups": ["空套"], "source": PAPER_NAME,
        })
    master["total"] = len(master["questions"])
    (LIB / "总题库.json").write_bytes(dump_pretty(master).encode("utf-8"))

    md_path = LIB / "总题库.md"
    md = md_path.read_bytes().decode("utf-8")
    old_line = f"> 共 {master['total'] - len(Q)} 道（已去重，按内容唯一）。出题以此文档为准。"
    new_line = f"> 共 {master['total']} 道（已去重，按内容唯一）。出题以此文档为准。"
    if old_line not in md:
        raise SystemExit("总题库.md 题数行未找到")
    md = md.replace(old_line, new_line, 1)
    start = master["total"] - len(Q) + 1
    blocks = []
    for k, (typ, stem, opts, ans) in enumerate(Q):
        idx = start + k
        tag = "多选" if len(ans) > 1 else "单选"
        blocks.append(f"## {idx}. 【{tag}】 {stem}　<答案 {'、'.join(ans)}>")
        for j, t in enumerate(opts):
            key = "ABCD"[j]
            blocks.append(f"- {key}. {t}" + (" ✓" if key in ans else ""))
        blocks.append(f"`分组：空套　来源：{PAPER_NAME}`")
    md = md + "\r\n" + "\r\n\r\n".join(blocks)
    md_path.write_bytes(md.encode("utf-8"))

    print("paper_35 questions:", len(questions), "| papers:", len(bank["papers"]),
          "| total:", sum(len(p["questions"]) for p in bank["papers"]),
          "| master:", master["total"])


if __name__ == "__main__":
    main()
