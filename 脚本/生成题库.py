# -*- coding: utf-8 -*-
import os, re, io, json, glob
from docx import Document
from docx.oxml.ns import qn

_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 工作区根目录
BASE = os.path.join(_HERE, "抢车号题库")
OUT_JSON = os.path.join(_HERE, "抢车号模拟器", "题库.json")
OUT_JS = os.path.join(_HERE, "抢车号模拟器", "题库.js")
OUT_REVIEW = os.path.join(_HERE, "抢车号题库", "题库审阅报告.md")

LETTERS = "ABCDEF"

def norm(s):
    t = s
    for fw, hw in zip("ＡＢＣＤＥＦ", "ABCDEF"):
        t = t.replace(fw, hw)
    for fw, hw in zip("（）【】［］", "()[][]"):
        t = t.replace(fw, hw)
    return t

def clean_ws(s):
    return re.sub(r"\s+", " ", s).strip()

# ---------- doc order blocks ----------
def iter_blocks(path):
    doc = Document(path)
    body = doc.element.body
    blocks = []
    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            full = ""
            for node in child.iter():
                if node.tag == qn("w:t"):
                    full += (node.text or "")
                elif node.tag in (qn("w:br"), qn("w:cr")):
                    full += "\n"
                elif node.tag == qn("w:tab"):
                    full += "\t"
            if full.strip():
                blocks.append(("p", full))
        elif child.tag == qn("w:tbl"):
            rows = []
            for tr in child.iter(qn("w:tr")):
                cells = []
                for tc in tr.iter(qn("w:tc")):
                    parts = []
                    for p in tc.iter(qn("w:p")):
                        ptxt = ""
                        for node in p.iter():
                            if node.tag == qn("w:t"):
                                ptxt += (node.text or "")
                            elif node.tag in (qn("w:br"), qn("w:cr")):
                                ptxt += "\n"
                        parts.append(ptxt)
                    cells.append("\n".join(parts))
                rows.append(cells)
            blocks.append(("tbl", rows))
    return blocks

def flatten_lines(path):
    blocks = iter_blocks(path)
    lines = []
    for kind, val in blocks:
        if kind == "p":
            for sub in val.split("\n"):
                if sub.strip():
                    lines.append(sub.strip())
        else:
            for row in val:
                tokens = []
                for cell in row:
                    for sub in cell.split("\n"):
                        s = sub.strip()
                        if s:
                            tokens.append(s)
                merged = []
                i = 0
                while i < len(tokens):
                    if re.fullmatch(r"[A-FＡ-Ｆ]", tokens[i]) and i + 1 < len(tokens):
                        merged.append(tokens[i] + " " + tokens[i + 1])
                        i += 2
                    else:
                        merged.append(tokens[i])
                        i += 1
                lines.extend(merged)
    return lines

# ---------- classification ----------
OPT_START = re.compile(r"^\s*([A-F])\s*[、.．)）:：]\s*(\S.*)$")
OPT_START_LOOSE = re.compile(r"^\s*([A-F])\s+(\S.*)$")

def match_option(line):
    m = OPT_START.match(line)
    if m:
        return m.group(1), m.group(2).strip()
    m = OPT_START_LOOSE.match(line)
    if m:
        return m.group(1), m.group(2).strip()
    return None

def is_question_num(line):
    m = re.match(r"^\s*(\d{1,2})\s*[.、．:：]\s*(\D.*)$", line)
    if m and 1 <= int(m.group(1)) <= 50:
        return True
    return False

def is_marker_start(line):
    s = norm(line).strip()
    return bool(re.match(r"^[\(\[【]?(?:多选|多选题|单选|单选题|不定项)[\)\]】]?", s))

def is_answer_section(line):
    s = norm(line).strip()
    return bool(re.match(r"^答\s*案\s*[:：]?\s*$", s))

# ---------- combined option split ----------
SPLIT_RE = re.compile(r"(?:(?<=^)|(?<=\s))([A-F])(?=[、.．]|\s)")

def split_options(line):
    matches = list(SPLIT_RE.finditer(line))
    if len(matches) <= 1:
        return None
    segs = []
    for i, m in enumerate(matches):
        start = m.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(line)
        segs.append(line[start:end].strip())
    parsed = []
    for seg in segs:
        mm = match_option(seg)
        if not mm:
            return None
        parsed.append(mm)
    if 2 <= len(parsed) <= 6:
        return parsed
    return None

# ---------- answer extraction (per line) ----------
def bracket_pure_letters(inner):
    s = norm(inner)
    s = re.sub(r"解析[:：].*$", "", s)
    s = re.sub(r"详见.*$", "", s)
    s = re.sub(r"[多选单选单选题不定项]+", "", s)
    s = s.strip()
    if not s:
        return None
    if re.fullmatch(r"[A-Fa-f][A-Fa-f、,，\s]*", s):
        letters = re.findall(r"[A-Fa-f]", s)
        if letters:
            return [l.upper() for l in letters]
    return None

def extract_answer(line):
    """Return (answer_list_or_None, source)."""
    s = norm(line)

    # 1) star: *BC / BC* / [单选题] *B / [单选题] D*
    m = re.search(r"\*\s*([A-F][A-F、,，\s]*?)\s*$", s)
    if m:
        letters = re.findall(r"[A-F]", m.group(1))
        if letters:
            return letters, "star"
    m = re.search(r"([A-F][A-F、,，\s]{0,12}?)\s*\*\s*$", s)
    if m:
        letters = re.findall(r"[A-F]", m.group(1))
        if letters:
            return letters, "star"

    # 2) bracket (rightmost pure-letter bracket)
    best = None
    for m in re.finditer(r"[\(\[（【]\s*([^\(\)\[\]（）【】]*?)\s*[\)\]）】]", s):
        inner = m.group(1)
        letters = bracket_pure_letters(inner)
        if letters:
            best = letters
    if best is not None:
        return best, "bracket"

    # 3) trailing letters at end
    m = re.search(r"([A-Fa-f][A-Fa-f、,，\s]{0,12}?)\s*$", s)
    if m:
        letters = re.findall(r"[A-Fa-f]", m.group(1))
        if letters:
            letters = [l.upper() for l in letters]
            raw = m.group(1).strip()
            before = s[:m.start()]
            if raw in ("DC", "AC") and re.search(r"[\dVA]\s*$", before):
                return None, None
            return letters, "trailing"
    return None, None

def has_answer(line):
    ans, _ = extract_answer(line)
    return ans is not None

def detect_multi(line):
    return bool(re.search(r"多选", norm(line)))

# ---------- answer list ----------
def extract_answer_list(lines):
    for i, ln in enumerate(lines):
        if is_answer_section(ln):
            raw = []
            for ln2 in lines[i + 1:]:
                t = ln2.strip()
                if not t:
                    continue
                if is_answer_section(t):
                    break
                raw.append(t)
            return i, raw
    return None, None

def answers_from_list(raw_list, count):
    out = []
    numbered = bool(raw_list and re.match(r"^\s*\d{1,2}\s*[A-F]+", raw_list[0].strip()))
    if numbered:
        mapping = {}
        for item in raw_list:
            m = re.match(r"^\s*(\d{1,2})\s*([A-F]+)", item)
            if m:
                mapping[int(m.group(1))] = list(m.group(2))
        for i in range(1, count + 1):
            out.append(mapping.get(i, []))
    else:
        for item in raw_list[:count]:
            s = norm(item)
            s = re.sub(r"解析.*$", "", s)
            letters = re.findall(r"[A-F]", s)
            out.append(letters if letters else [])
    while len(out) < count:
        out.append([])
    return out

# ---------- parse paper ----------
def parse_paper(path):
    lines = flatten_lines(path)
    if not lines:
        return []

    ans_idx, ans_list = extract_answer_list(lines)
    # lines before the answer section are content; lines in/after answer section are answer list
    content_end = ans_idx if ans_idx is not None else len(lines)

    # skip title = first content line only if it looks like a paper title
    def is_title(line):
        s = norm(line).strip()
        if re.match(r"^(电车抢车号)?模拟\s*\d+", s):
            return True
        if re.match(r"^电车模拟\s*\d+", s):
            return True
        if re.match(r"^.*模拟卷\s*\d*", s):
            return True
        return False
    start = 0
    if content_end > 0 and is_title(lines[0]):
        start = 1

    questions = []  # list of dict: stem_lines, opts(list of (letter,text,lettered))
    cur = None

    def flush():
        nonlocal cur
        if cur:
            questions.append(cur)
            cur = None

    for i in range(start, content_end):
        line = lines[i]
        t = norm(line)
        if is_answer_section(t):
            flush()
            continue

        opt = match_option(t)
        is_num = is_question_num(t)
        is_mark = is_marker_start(t)
        ans, _ = extract_answer(line)

        # decide if this line is a question start
        if is_num or is_mark or (ans is not None and opt is None):
            flush()
            cur = {"stem": [line], "opts": [], "answer_found": ans is not None}
            continue

        if cur is None:
            # stray text before first question (shouldn't happen after title skip)
            cur = {"stem": [line], "opts": [], "answer_found": False}
            continue

        if opt is not None:
            # check combined
            comb = split_options(t)
            if comb:
                for letter, txt in comb:
                    cur["opts"].append((letter, txt, True))
            else:
                cur["opts"].append((opt[0], opt[1], True))
            continue

        # plain line (no letter, no answer, no marker)
        if not cur["answer_found"]:
            # could be stem continuation or start of options; if line has answer, it's stem
            a2, _ = extract_answer(line)
            if a2 is not None:
                cur["stem"].append(line)
                cur["answer_found"] = True
            else:
                cur["stem"].append(line)
        else:
            # answer already found -> unlettered option
            cur["opts"].append((None, line, False))

    flush()

    # merge dangling stem-fragments (no answer + no options) into the following question
    fixed = []
    for q in questions:
        a_now, _ = extract_answer(" ".join(q["stem"]))
        if fixed and not fixed[-1]["answer_ok"] and not fixed[-1]["opts"]:
            fixed[-1]["stem"].extend(q["stem"])
            fixed[-1]["opts"].extend(q["opts"])
            a2, _ = extract_answer(" ".join(fixed[-1]["stem"]))
            fixed[-1]["answer_ok"] = a2 is not None
        else:
            q["answer_ok"] = a_now is not None
            fixed.append(q)
    questions = fixed

    # map unlettered options to letters
    paper_qs = []
    for qi, q in enumerate(questions):
        stem = " ".join(q["stem"])
        ans, src = extract_answer(stem)
        if ans is None:
            # try to find answer in any stem line (already joined, but re-check trailing)
            ans, src = extract_answer(stem)
        multi = detect_multi(stem)

        # assign letters to unlettered options
        used_letters = set()
        opts = []
        next_letter = 0
        for letter, txt, lettered in q["opts"]:
            if lettered:
                if letter not in used_letters:
                    used_letters.add(letter)
                    opts.append((letter, clean_ws(txt)))
                else:
                    # duplicate letter -> treat as unlettered
                    letter = None
            if not lettered or letter is None:
                # assign next unused letter
                while next_letter < len(LETTERS) and LETTERS[next_letter] in used_letters:
                    next_letter += 1
                if next_letter < len(LETTERS):
                    l = LETTERS[next_letter]
                    used_letters.add(l)
                    opts.append((l, clean_ws(txt)))
                    next_letter += 1
                else:
                    opts.append(("?", clean_ws(txt)))

        # sort options by letter A-F
        order = {l: i for i, l in enumerate(LETTERS)}
        opts.sort(key=lambda x: order.get(x[0], 99))

        warnings = []
        if ans is None or not ans:
            ans = []
            src = "none"
            warnings.append("no-answer")
        else:
            aa = []
            for a in ans:
                if a not in aa:
                    aa.append(a)
            ans = aa

        if multi or len(ans) >= 2:
            multi = True

        # strip markers/leading number from stem for display
        stem_clean = norm(stem)
        stem_clean = re.sub(r"^\s*\d{1,2}\s*[.、．:：]\s*", "", stem_clean)
        stem_clean = re.sub(r"^\s*[\(\[（【]?(?:多选|多选题|单选|单选题|不定项)[\)\]）】]?\s*", "", stem_clean)
        # remove answer bracket from stem end for clean display
        stem_clean = re.sub(r"[\(\[（【]\s*[A-F][A-F、,，\s]*\s*[\)\]）】]\s*(?:[\(\[（【]?多选[\)\]）】]?)?\s*[。.：:]*\s*$", "", stem_clean)
        stem_clean = re.sub(r"[\(\[（【]\s*[A-F][A-F、,，\s]*\s*解析.*?[\)\]）】]\s*$", "", stem_clean)
        stem_clean = re.sub(r"\*\s*[A-F][A-F、,，\s]*\s*$", "", stem_clean)
        stem_clean = re.sub(r"[A-F][A-F、,，\s]{0,12}?\s*\*\s*$", "", stem_clean)
        stem_clean = re.sub(r"\s+$", "", stem_clean).strip()

        paper_qs.append({
            "number": qi + 1,
            "type": "multi" if multi else "single",
            "stem": clean_ws(stem_clean),
            "options": [{"key": l, "text": t} for l, t in opts],
            "answer": ans,
            "answer_source": src,
            "raw_stem": clean_ws(stem),
            "warnings": warnings,
        })

    # apply answer list
    if ans_list is not None and paper_qs:
        list_ans = answers_from_list(ans_list, len(paper_qs))
        used = False
        for q, la in zip(paper_qs, list_ans):
            if (not q["answer"]) and la:
                q["answer"] = la
                q["answer_source"] = "list"
                q["warnings"] = [w for w in q["warnings"] if w != "no-answer"]
                used = True
        if used:
            for q in paper_qs:
                q["list_used"] = True

    return paper_qs

def _q(num, stem, opts, ans, multi):
    return {
        "number": num,
        "type": "multi" if multi else "single",
        "stem": stem,
        "options": [{"key": k, "text": t} for k, t in opts],
        "answer": ans,
        "answer_source": "manual",
        "raw_stem": stem,
        "warnings": [],
    }

def build_manual_papers():
    papers = {}

    papers["电车抢车号模拟7(这套题目和选项有问题）.docx"] = [
        _q(1, "以下正确的是", [("A", "制动踏板必须设计承受2500N的力而不损坏制动系统和踏板机构。"), ("B", "电动机、电池或高压电子设备可以使用水或油作为冷却液，必要时可以使用乙二醇防冻剂。"), ("C", "传动链的防护罩宽度至少为链条最宽处宽度的三倍。"), ("D", "AMS的电池单体电压测量输入端和AMS从板的供电端所能承受的电压不可低于驱动系统最高压。")], ["C"], False),
        _q(2, "下面错误的是", [("A", "至少需要两个独立的传感器作为加速踏板位置传感器。"), ("B", "传感器上必须采用一个不可拆卸的连接器进行电气连接。"), ("C", "非必要情况下控制系统不能置于电池箱中，AIR，高压DC/DC转换器，AMS,IMD,BSPD与冷却风扇除外。"), ("D", "所有与外部的链接不包括电气隔离。")], ["B", "D"], True),
        _q(3, "下列说法正确的是", [("A", "传感器必须采用一个独立可拆卸的连接器进行电气连接"), ("B", "所有连接至驱动系统的PCB板输入口都必须能承受驱动系统最高电压"), ("C", "HVD被断开，放电回路依旧能为中间回路的电容放电"), ("D", "急停开关，制动超行程开关，驱动系统主开关可以通过次级回路驱动AIR开关")], ["A", "B", "C"], True),
        _q(4, "以下不符合规则的是", [("A", "赛车在没有车手时，扩散器的最小离地间隙为30mm"), ("B", "从垂直车轮上方看，前后车轮上半部分（上半180°）不允许被遮挡"), ("C", "位于前轮正前方的前翼端板距离地面最大高度为30cm"), ("D", "位于前轮正前方的前翼端板距前轮的最短水平距离为70mm")], ["A", "C", "D"], True),
        _q(5, "空套位置要求有", [("A", "当车内没有车手时，任何位于前后车轮轮轴中心线上的两个竖直横截面之间的空气动力学装置或其他车体，都不得高于地面500mm"), ("B", "车内有车手时，尾翼或空气动力学装置（包括端板）的任何部分都不能高于地面1.2m"), ("C", "从俯视图看，任何空套不可以超出前轮前端700mm"), ("D", "从俯视图看，任何空套不可以超出后轮后端250mm")], ["C", "D"], True),
        _q(6, "以下关于车架结构说法正确的是", [("A", "方向盘在任何转角下的最高点都必须低于前环最高点"), ("B", "主环斜撑和主环的连接点应尽量接近主环顶端，连接点低于主环顶端的距离不得超过 160mm"), ("C", "如果前环在垂直方向上向后倾斜超过了 5°，在前环后方必须用另外的斜撑支撑"), ("D", "前环斜撑可以弯曲")], ["A", "B"], True),
        _q(7, "下列关于缓冲组件的说法正确的是", [("A", "缓冲结构沿赛车前后方向至少长 250mm"), ("B", "如果缓冲组件是通过螺栓连接至前隔板，那么必须大于或和前隔板的外轮廓尺寸完全相同。"), ("C", "能量吸收值，平均减速度值和最高减速度值必须附在缓冲结构测试报告模板中"), ("D", "所有要提交的文本、图纸和实验数据等都可以包括在多个文件中")], ["B", "C"], True),
        _q(8, "在动态赛事中，高速避障Tmin=73.5s，耐久Tmin=1267.7s，均包括罚时。某队在高速避障的比赛中的最快圈速为82.3s，撞锥桶一次，耐久比赛总时间为1951s，未服从旗帜一次，该队在高速避障和耐久赛中一共获得多少分？", [("A", "141.2"), ("B", "130.2"), ("C", "150.2"), ("D", "145.2")], ["A"], False),
        _q(9, "正确的是", [("A", "电池箱中第一个和最后一个电池组的两极必须可以分离"), ("B", "BSPD不可以包含在电池箱中"), ("C", "电池箱内使用的紧固件必须是电气绝缘材料制成。"), ("D", "预充电电路可以不受安全回路控制。")], ["A", "B"], True),
        _q(10, "正确的是", [("A", "AMS可以监控电池箱内任意30%数量电池的温度。"), ("B", "只有通过检查并封存的电池箱才允许被使用"), ("C", "电池箱操作时必须佩戴绝缘眼镜，眼镜形式不限。"), ("D", "电池箱作业时，必须有一名不参与作业的队员在场。")], ["B", "D"], True),
        _q(11, "错误的是", [("A", "充电只能在指定区域进行"), ("B", "电池箱运输必须使用电池箱手推车。"), ("C", "可用任何类型的电池作为能量存储装置"), ("D", "如需使用备用电池，则其尺寸、重量及类型必须要和赛车上所用电池相同")], ["C"], False),
    ]

    papers["电车抢车号模拟9.docx"] = [
        _q(1, "以下说法错误的是", [("A", "空气动力学装置结构的安装装置在任何条件都不属于空气动力学装置；"), ("B", "任何空气动力学装置都不可以超出前轮胎前端 27.6 英寸；"), ("C", "任何空气动力学装置都不可以超出后轮胎后端 250mm（9.8 英寸）；"), ("D", "在赛车内没有车手的情况下测量，从侧视图看，尾翼或空气动力学装置（包括端板）的任何部 分，都不能高于地面 1.2m。")], ["A"], False),
        _q(2, "成本报告豁免条目包括以下哪几项", [("A", "灭火器及灭火系统"), ("B", "终饰工序"), ("C", "数据采集系统"), ("D", "推车杆及举升")], ["A", "B", "C"], True),
        _q(3, "转向系统的自由行程不得超过", [("A", "5°"), ("B", "6°"), ("C", "7°"), ("D", "8°")], ["C"], False),
        _q(4, "传动带的防护罩材料下列满足要求的是", [("A", "2.66mm（0.105 英寸）的钢板"), ("B", "3.0mm（0.120 英寸）的 6061-T6铝合金"), ("C", "2.66mm（0.105 英寸）的6061-T6铝合金"), ("D", "3.0mm（0.120 英寸）的钢板")], ["B"], False),
        _q(5, "低压电池必须有短路保护，并且不超过", [("A", "50mm"), ("B", "100mm"), ("C", "200mm"), ("D", "300mm")], ["B"], False),
        _q(6, "耐久赛中车队选择从干胎换为雨胎，换胎时间为120s，该车队完成这项比赛的总时间为1450s，则该车队耐久赛的最终总用时为", [("A", "1500s"), ("B", "1600s"), ("C", "1450s"), ("D", "1570s")], ["C"], False),
        _q(7, "举升点的外观颜色为", [("A", "桔色"), ("B", "红色"), ("C", "蓝色"), ("D", "绿色")], ["A"], False),
        _q(8, "关于制动卡钳的固定与防松正确的是", [("A", "用内六角螺栓固定，尼龙防松螺母防松。"), ("B", "用沉头螺栓固定，双耳止动垫片防松。"), ("C", "用内六角打孔螺栓固定，正确安装预紧线防松。"), ("D", "用圆头螺栓固定，双耳止动垫片防松。")], ["C"], False),
        _q(9, "商业报告项目中，陈述问题的时间限制在____分钟以内，回答问题的时间限制在____分钟以内", [("A", "5，5"), ("B", "10，10"), ("C", "12，5"), ("D", "10，10")], ["C"], False),
        _q(10, "商业报告的评价将从以下几个方面进行：（1）内容 （2）时间限制 （3）呈示者的衣着 （4）组织结构 （5）辅助图表", [("A", "（1）（2）（3）"), ("B", "（1）（3）（4）"), ("C", "（1）（4）（5）"), ("D", "（2）（4）（5）")], ["C"], False),
        _q(11, "以下不属于基本结构的是", [("A", "防滚架"), ("B", "防撞块"), ("C", "前隔板"), ("D", "侧边防撞结构")], ["B"], False),
        _q(12, "以下各项说法正确的是", [("A", "车队造成的超额成本错误不会进一步处罚。"), ("B", "工艺因数是修正不同操作的标准成本，单体壳的工艺因数为150。"), ("C", "车队删减或增添的成本将按其删减或增添原价格计入总成本中。"), ("D", "固定成本项目，如工具，不需要换算为可变成本列入成本报告中。")], ["A"], False),
    ]
    return papers


def main():
    files = sorted(glob.glob(os.path.join(BASE, "*.docx")))
    manual = build_manual_papers()
    overrides = {
        ("模拟28 翻新卷.docx", 8): {"answer": ["E"]},
    }
    papers = []
    for f in files:
        name = os.path.basename(f)
        if name in manual:
            qs = manual[name]
        else:
            qs = parse_paper(f)
        for q in qs:
            key = (name, q["number"])
            if key in overrides:
                q.update(overrides[key])
        papers.append({
            "id": "paper_%02d" % (len(papers) + 1),
            "name": re.sub(r"\.docx$", "", name),
            "source": name,
            "questions": qs,
        })
        warn = sum(1 for q in qs if q["warnings"])
        noans = sum(1 for q in qs if not q["answer"])
        print(f"{name}: {len(qs)} qs, warnings={warn}, no-answer={noans}")

    total = sum(len(p["questions"]) for p in papers)
    print(f"TOTAL {total}")

    with io.open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"papers": papers}, f, ensure_ascii=False, indent=2)
    js = "window.FSC_QUESTION_BANK = " + json.dumps({"papers": papers}, ensure_ascii=False) + ";\n"
    with io.open(OUT_JS, "w", encoding="utf-8") as f:
        f.write(js)

    lines = ["# 题库解析审阅报告\n"]
    for p in papers:
        lines.append(f"\n## {p['name']}  ({len(p['questions'])} 题)\n")
        for q in p["questions"]:
            ans = "".join(q["answer"]) if q["answer"] else "?"
            flags = " ".join(q["warnings"]) if q["warnings"] else ""
            lines.append(f"\n### {q['number']} [{q['type']}] 答案={ans} ({q['answer_source']})" + (f" ⚠{flags}" if flags else ""))
            lines.append(f"- 题干: {q['stem']}")
            for o in q["options"]:
                lines.append(f"  - {o['key']}. {o['text']}")
            if not q["options"]:
                lines.append("  - (无选项)")
    with io.open(OUT_REVIEW, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("done")

if __name__ == "__main__":
    main()
