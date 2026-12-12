# -*- coding: utf-8 -*-
"""把组名「商业运营组」统一改成「赛车设计与商业报告」。"""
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

OLD = "商业运营组"
NEW = "赛车设计与商业报告"

for f in FILES:
    if not os.path.exists(f):
        print("跳过(不存在):", f)
        continue
    s = io.open(f, encoding="utf-8").read()
    n = s.count(OLD)
    if n:
        s = s.replace(OLD, NEW)
        io.open(f, "w", encoding="utf-8").write(s)
        print(f"替换 {n} 处: {os.path.basename(f)}")
    else:
        print(f"无匹配: {os.path.basename(f)}")
print("完成")
