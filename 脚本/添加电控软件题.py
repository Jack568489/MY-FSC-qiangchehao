# -*- coding: utf-8 -*-
"""把「电控软件专项」6 道单选题追加进题库。

同步更新：
- 抢车号模拟器程序/题库.json（格式化 JSON，网页数据的源）
- 抢车号模拟器程序/题库.js（window.FSC_QUESTION_BANK，压缩 JSON）
- 抢车号题库/总题库.json（扁平总库）
- 抢车号题库/总题库.md（人读总库）
"""
import json
import pathlib

ROOT = pathlib.Path(r"D:\0-WorkSpace\FSC\抢车号模拟器")
PROG = ROOT / "抢车号模拟器程序"
LIB = ROOT / "抢车号题库"

PAPER_ID = "paper_32"
PAPER_NAME = "电控软件专项"
SOURCE = "电控软件专项"
GROUPS = ["电气"]

QUESTIONS = [
    {
        "type": "single",
        "stem": "关于嵌入式 C 中的 volatile 关键字，下列说法正确的是：",
        "options": [
            ("A", "被 volatile 修饰的变量一定具有原子性"),
            ("B", "volatile 可以替代互斥锁或临界区保护"),
            ("C", "volatile 可防止编译器省略对变量的读写，常用于硬件寄存器或中断共享变量，但不能保证原子性"),
            ("D", "volatile 只能修饰全局变量"),
        ],
        "answer": ["C"],
    },
    {
        "type": "single",
        "stem": "某关键转矩指令报文周期为 10 ms，VCU 周期检查其接收状态。以下处理策略最合理的是：",
        "options": [
            ("A", "任意一帧未按时到达，就立即进入永久故障"),
            ("B", "使用目标报文的接收事件刷新计时器；超过规定阈值仍未收到时，确认通信故障，并进入预先定义的降级或安全状态"),
            ("C", "只要收到任意 CAN 报文，就刷新该转矩指令的超时计时器"),
            ("D", "通信中断后一直保持最后一次转矩指令，直到通信恢复"),
        ],
        "answer": ["B"],
    },
    {
        "type": "single",
        "stem": "VCU 包含 INIT、READY、DRIVE、FAULT 四种状态。以下设计最不合理的是：",
        "options": [
            ("A", "状态变量出现非法值时，进入故障处理并禁止驱动转矩"),
            ("B", "严重故障消失后，无论其他条件如何都自动恢复到 DRIVE"),
            ("C", "记录状态跳转及跳转原因，便于测试和故障追踪"),
            ("D", "严重故障可以打断正常状态跳转，并具有较高的处理优先级"),
        ],
        "answer": ["B"],
    },
    {
        "type": "single",
        "stem": "两路加速踏板信号均已归一化为 0～1000。判定规则：任一路信号超出 0～1000 判为不合理；两路信号差值不大于 100 判为合理；差值大于 100 判为不合理。以下哪组判定全部正确？",
        "options": [
            ("A", "(0, 100) 合理；(0, 101) 不合理；(1000, 900) 合理"),
            ("B", "(0, 101) 合理；(1000, 1000) 合理；(1001, 1000) 不合理"),
            ("C", "(100, 250) 合理；(500, 500) 合理；(0, 0) 合理"),
            ("D", "(1000, 1000) 合理；(1001, 1000) 合理；(900, 1000) 不合理"),
        ],
        "answer": ["A"],
    },
    {
        "type": "single",
        "stem": "当总线上短时间出现大量 CAN 报文时，1 ms 电流环任务出现明显抖动，偶尔发生超时。以下排查和改进方案最合理的是：",
        "options": [
            ("A", "在 CAN 中断中完成全部协议解析和数据记录，减少任务间通信"),
            ("B", "直接屏蔽电流环超时检测，避免控制器报出任务超时"),
            ("C", "不测量执行情况，直接大幅提高所有任务的运行周期"),
            ("D", "测量任务执行时间、抖动和中断占用，缩短 CAN 中断，通过队列移交协议处理，并检查任务优先级和队列积压"),
        ],
        "answer": ["D"],
    },
    {
        "type": "single",
        "stem": "关于 VCU 转矩仲裁与故障处理，以下方案最合理的是：",
        "options": [
            ("A", "驾驶员转矩请求始终具有最高优先级，故障仅用于仪表提示"),
            ("B", "关键 CAN 报文超时后保持最后一次转矩请求，故障消失后自动恢复驱动"),
            ("C", "对输入无效、高压未就绪和严重故障定义明确的安全输出；故障恢复需要满足规定条件，避免故障抖动导致反复切入驱动"),
            ("D", "加速和制动同时有效时，始终叠加驱动转矩与制动请求，不需要额外处理"),
        ],
        "answer": ["C"],
    },
]


def load_json(path):
    return json.loads(path.read_bytes().decode("utf-8"))


def dump_pretty(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2).replace("\n", "\r\n")


def dump_compact(obj):
    return "window.FSC_QUESTION_BANK = " + json.dumps(obj, ensure_ascii=False) + ";\r\n"


def to_bank_question(number, q):
    return {
        "number": number,
        "type": q["type"],
        "stem": q["stem"],
        "options": [{"key": k, "text": t} for k, t in q["options"]],
        "answer": list(q["answer"]),
        "answer_source": "电控软件",
        "raw_stem": q["stem"],
        "warnings": [],
        "groups": list(GROUPS),
    }


def markdown_block(index, q):
    answer_txt = "、".join(q["answer"])
    lines = [f"## {index}. 【单选】 {q['stem']}　<答案 {answer_txt}>"]
    for key, text in q["options"]:
        mark = " ✓" if key in q["answer"] else ""
        lines.append(f"- {key}. {text}{mark}")
    lines.append(f"`分组：{'、'.join(GROUPS)}　来源：{SOURCE}`")
    return "\r\n".join(lines)


def main():
    # ---------- 1. 网页题库 JSON + JS ----------
    bank = load_json(PROG / "题库.json")
    papers = bank["papers"]
    if any(p["id"] == PAPER_ID for p in papers):
        raise SystemExit(f"{PAPER_ID} 已存在，放弃写入以免重复")
    if any(p["name"] == PAPER_NAME for p in papers):
        raise SystemExit(f"卷名 {PAPER_NAME} 已存在")

    new_paper = {
        "id": PAPER_ID,
        "name": PAPER_NAME,
        "source": SOURCE,
        "questions": [to_bank_question(i + 1, q) for i, q in enumerate(QUESTIONS)],
    }
    papers.append(new_paper)

    (PROG / "题库.json").write_bytes(dump_pretty(bank).encode("utf-8"))
    (PROG / "题库.js").write_bytes(dump_compact(bank).encode("utf-8"))

    # ---------- 2. 总题库 JSON ----------
    md_bank = load_json(LIB / "总题库.json")
    next_id = max(item["id"] for item in md_bank["questions"]) + 1
    existing_stems = {item["stem"] for item in md_bank["questions"]}
    for i, q in enumerate(QUESTIONS):
        if q["stem"] in existing_stems:
            raise SystemExit(f"总库已存在同题：{q['stem']}")
        md_bank["questions"].append({
            "id": next_id + i,
            "stem": q["stem"],
            "type": q["type"],
            "options": [{"key": k, "text": t} for k, t in q["options"]],
            "answer": list(q["answer"]),
            "groups": list(GROUPS),
            "source": SOURCE,
        })
    md_bank["total"] = len(md_bank["questions"])
    (LIB / "总题库.json").write_bytes(dump_pretty(md_bank).encode("utf-8"))

    # ---------- 3. 总题库 Markdown ----------
    md_path = LIB / "总题库.md"
    text = md_path.read_bytes().decode("utf-8")
    old_total = len(md_bank["questions"]) - len(QUESTIONS)
    old_line = f"> 共 {old_total} 道（已去重，按内容唯一）。出题以此文档为准。"
    new_line = f"> 共 {md_bank['total']} 道（已去重，按内容唯一）。出题以此文档为准。"
    if old_line not in text:
        raise SystemExit("总题库.md 的题数行未找到，放弃写入")
    text = text.replace(old_line, new_line, 1)

    blocks = [markdown_block(next_id + i, q) for i, q in enumerate(QUESTIONS)]
    text = text + "\r\n" + "\r\n\r\n".join(blocks)
    md_path.write_bytes(text.encode("utf-8"))

    print("paper:", PAPER_ID, PAPER_NAME, "questions:", len(new_paper["questions"]))
    print("bank papers:", len(papers), "bank questions:", sum(len(p["questions"]) for p in papers))
    print("master total:", md_bank["total"], "ids:", next_id, "-", next_id + len(QUESTIONS) - 1)


if __name__ == "__main__":
    main()
