# -*- coding: utf-8 -*-
"""组别改名：电控组->电气、车架组->车架、底盘组->底盘、车身空套组->车身空套、车手组->动态项目。"""
import io, os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = [
    os.path.join(HERE, "抢车号模拟器", "魅影答题模拟器.js"),
    os.path.join(HERE, "脚本", "题目分类.py"),
    os.path.join(HERE, "README.md"),
    os.path.join(HERE, "抢车号模拟器", "题库.json"),
    os.path.join(HERE, "抢车号模拟器", "题库.js"),
    os.path.join(HERE, "抢车号题库", "总题库.json"),
    os.path.join(HERE, "抢车号题库", "总题库.md"),
    os.path.join(HERE, "抢车号题库", "题目分组报告.md"),
]

# 顺序敏感：先长后短，避免“车架组”被“车架”误伤（此处都是带“组”的全名，安全）
MAP = [
    ("电控组", "电气"),
    ("车架组", "车架"),
    ("底盘组", "底盘"),
    ("车身空套组", "车身空套"),
    ("车手组", "动态项目"),
]

for f in FILES:
    if not os.path.exists(f):
        continue
    s = io.open(f, encoding="utf-8").read()
    n = 0
    for old, new in MAP:
        c = s.count(old)
        if c:
            s = s.replace(old, new)
            n += c
    io.open(f, "w", encoding="utf-8").write(s)
    print(f"{os.path.basename(f)}: 替换 {n} 处")
print("完成")
