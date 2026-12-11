# -*- coding: utf-8 -*-
"""按用户反馈修正题库正确性。"""
import io, json, os, re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK_JSON = os.path.join(HERE, "抢车号模拟器", "题库.json")
BANK_JS = os.path.join(HERE, "抢车号模拟器", "题库.js")

def main():
    bank = json.load(io.open(BANK_JSON, encoding="utf-8"))
    deleted = []

    for p in bank["papers"]:
        kept = []
        for q in p["questions"]:
            stem = q["stem"]

            # 1) 删除“数据记录仪安装时间”题（规则无此要求）
            if "数据记录器必须能在多少分钟" in stem:
                deleted.append((p["name"], q["number"], stem[:30]))
                continue

            # 2) 去掉“2026版规则规定”前缀
            q["stem"] = re.sub(r"^2026\s*版规则规定[，,]?\s*", "", stem)
            q["raw_stem"] = re.sub(r"^2026\s*版规则规定[，,]?\s*", "", q.get("raw_stem", stem))

            # 3) 修正 IMD 计算题：补充电压值
            if "IMD 响应值设置为 700Ω/V" in stem and "无法判断" in " ".join(o["text"] for o in q["options"]):
                q["stem"] = "已知驱动系统最高电压为400V，IMD响应值设置为700Ω/V，当绝缘电阻小于多少时，IMD触发？"
                q["raw_stem"] = q["stem"]
                q["options"] = [
                    {"key": "A", "text": "28kΩ"},
                    {"key": "B", "text": "280kΩ"},
                    {"key": "C", "text": "2800Ω"},
                    {"key": "D", "text": "140kΩ"},
                ]
                q["answer"] = ["B"]
                q["answer_source"] = "manual"
                q["type"] = "single"
                print(f"修正 IMD 题: {p['name']} 第{q['number']}题")

            # 4) 修正“378，，” 打字错误
            if "378，，" in stem or "378，，" in q.get("raw_stem", ""):
                q["stem"] = q["stem"].replace("378，，", "378V，")
                q["raw_stem"] = q["raw_stem"].replace("378，，", "378V，")

            # 5) 备用电池选项：删除“尺寸/重量/类型需一致”的错误说法
            for o in q["options"]:
                if "备用电池" in o["text"] and "尺寸、重量" in o["text"]:
                    o["text"] = "备用电池箱和备用电池必须装在按标记的容器中，并在技术检查时出示"
                    print(f"修正备用电池选项: {p['name']} 第{q['number']}题 选项{o['key']}")

            kept.append(q)

        for i, q in enumerate(kept):
            q["number"] = i + 1
        p["questions"] = kept

    total = sum(len(p["questions"]) for p in bank["papers"])
    print("删除题目:", len(deleted))
    for name, num, stem in deleted:
        print(f"  - {name} 原第{num}题: {stem}")
    print("剩余总题数:", total)

    with io.open(BANK_JSON, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=2)
    with io.open(BANK_JS, "w", encoding="utf-8") as f:
        f.write("window.FSC_QUESTION_BANK = " + json.dumps(bank, ensure_ascii=False) + ";\n")
    print("已更新题库。")

if __name__ == "__main__":
    main()
