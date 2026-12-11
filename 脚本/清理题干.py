# -*- coding: utf-8 -*-
"""清理题干末尾残留的答案（尾随字母/括号），保证题干不直接显示答案。"""
import io, json, os, re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 工作区根目录
BANK_JSON = os.path.join(HERE, "抢车号模拟器", "题库.json")
BANK_JS = os.path.join(HERE, "抢车号模拟器", "题库.js")

def norm(s):
    for fw, hw in zip("ＡＢＣＤＥＦ", "ABCDEF"):
        s = s.replace(fw, hw)
    for fw, hw in zip("（）【】［］", "()[][]"):
        s = s.replace(fw, hw)
    return s

def strip_trailing(s, answer):
    if not answer:
        return s
    ans_set = sorted(answer)
    m = re.search(r"([A-Fa-f][A-Fa-f、,，\s]{0,15}?)\s*$", s)
    if not m:
        return s
    tail = m.group(1)
    tail_letters = sorted(re.findall(r"[A-Fa-f]", tail))
    if tail_letters == ans_set:
        stripped = tail.replace(' ', '').replace('、', '').replace(',', '').replace('，', '').upper()
        before = s[:m.start()]
        if stripped in ("DC", "AC") and re.search(r"[\dVA]\s*$", before):
            return s
        return s[:m.start()].rstrip()
    return s

def patch_stem(stem, answer):
    s = norm(stem)
    # 去掉残留的纯答案括号（如“少（ B）分”里的（ B））
    s = re.sub(r"[\(\[（【]\s*[A-Fa-f][A-Fa-f、,，\s]*\s*[\)\]）】]", "", s)
    # 去掉尾随答案字母
    s = strip_trailing(s, answer)
    s = re.sub(r"\s+", " ", s).strip()
    return s

def main():
    bank = json.load(io.open(BANK_JSON, encoding="utf-8"))
    changed = 0
    for p in bank["papers"]:
        for q in p["questions"]:
            old = q["stem"]
            new = patch_stem(old, q["answer"])
            if old != new:
                q["stem"] = new
                changed += 1
    with io.open(BANK_JSON, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=2)
    with io.open(BANK_JS, "w", encoding="utf-8") as f:
        f.write("window.FSC_QUESTION_BANK = " + json.dumps(bank, ensure_ascii=False) + ";\n")
    print("清理题干:", changed, "处")

if __name__ == "__main__":
    main()
