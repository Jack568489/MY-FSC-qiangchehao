# -*- coding: utf-8 -*-
"""把题库按 5 个车队组别打标签（支持多标签）。"""
import io, json, os, re
from collections import Counter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 工作区根目录
BANK_JSON = os.path.join(HERE, "抢车号模拟器", "题库.json")
BANK_JS = os.path.join(HERE, "抢车号模拟器", "题库.js")
REPORT = os.path.join(HERE, "抢车号题库", "题目分组报告.md")

GROUPS = {
    "电气": [
        "驱动系统", "低压系统", "高压", "电池", "电机", "电压", "电流", "继电器", "保险丝",
        "熔断器", "充电", "急停", "主开关", "BSPD", "IMD", "TSAL", "AMS", "数据记录",
        "加速踏板", "安全回路", "HVD", "放电", "接地", "电气", "线束", "导线", "连接器",
        "功率", "能量回收", "熄火", "电子节气门", "BSE", "TPS", "APPS", "鸣笛", "预充",
        "维护插头", "绝缘", "限流", "过流", "短路", "待驶", "电路", "控制器", "传感器",
        "隔离", "电阻", "冷却液", "逆变器", "电芯", "测量点", "无线电", "ASSI", "状态指示灯",
        "充电机", "单体", "模组", "冷却", "水箱", "散热", "惯性开关", "总开关",
    ],
    "车架": [
        "车架", "防滚架", "主环", "前环", "单体壳", "前隔板", "侧防撞", "替代车架",
        "结构等同性", "SES", "SRCF", "侵入体", "钢管", "焊接", "管件", "三角结构",
        "缓冲结构", "防侵平板", "桁架", "结构管件", "耳片", "吊耳", "包络面",
        "肩带安装杆", "安全带固定", "基本结构", "复合材料", "斜撑", "自由边缘", "孔中心",
        "小孔", "百分位", "弯管", "壁厚", "检测板", "侧边防撞", "阻燃泡沫",
        "车身", "覆盖件", "车鼻", "防火墙", "驾驶舱", "座舱", "后视镜", "灭火器",
        "赛车识别", "赛车号码", "阻燃材料", "可视",
    ],
    "底盘": [
        "悬架", "转向", "制动", "刹车", "轮胎", "轮辋", "轮毂", "轮距", "轴距", "举升",
        "侧倾", "侧翻", "倾斜", "离地间隙", "减震", "踏板", "方向盘", "传动", "差速器",
        "离合器", "链条", "皮带", "主减速器", "半轴", "发动机", "润滑", "排气", "油门",
        "节气门", "跳动行程", "弹簧", "阻尼器", "自由行程", "限位块", "斜台", "胎压",
        "轮边", "溢流", "车轮", "链轮", "保护罩", "传送带", "防护罩",
        "噪音", "雨胎", "花纹", "压缩气体", "液压", "燃油", "喷射", "加油", "油箱", "甲醇",
    ],
    "空套": [
        "空套", "空气动力学", "定风翼", "尾翼", "扩散器", "前翼", "端板",
    ],
    "动态项目": [
        "车手服", "头盔", "手套", "手臂束缚带", "头颈", "HANS", "头枕", "安全带", "逃生",
        "驾驶姿势", "参赛项目", "驾照", "视野", "车手会议", "车手装备", "车手鞋", "腰带",
        "肩带", "反潜带", "座椅", "斜躺", "直立驾驶", "车手人数", "车手限制", "车手安全",
        "车手逃生", "车手",
        "绕环", "直线加速", "高速避障", "高速循迹", "耐久", "效率测试", "锥桶", "发车",
        "动态项目", "赛旗", "超车", "车道", "蓝旗", "黄旗", "红旗", "格子旗", "绿旗",
        "黑白旗", "换胎", "罚时", "DOO", "DNF", "脱离赛道", "撞倒", "起跑线", "终点线",
        "计时线", "车手更换", "换车手", "走赛道", "雨中赛事", "天气状况",
    ],
    "赛车设计与商业报告": [
        "商业报告", "商业逻辑", "商业推广", "成本", "物料清单", "BOM", "标准表", "制造",
        "注册", "参赛资格", "学生身份", "指导教师", "新闻官", "抗议", "处罚", "文件",
        "截止日期", "提交", "营销", "陈述", "技术检查", "静态项目", "赛事代码", "官方语言",
        "退赛", "保险", "注册费", "扣分", "案例分析", "现场陈述", "成本报告", "设计项目",
        "设计报告", "学会", "驾照", "医保", "年满", "研究生", "本科生", "团队", "评分",
        "计分", "裁判", "答辩", "违反规则", "陈述环节", "商业", "涂装", "油漆", "视频", "附件", "本科",
    ],
}

def classify(text):
    return [g for g, kws in GROUPS.items() if any(kw in text for kw in kws)]

def main():
    bank = json.load(io.open(BANK_JSON, encoding="utf-8"))
    dist = Counter()
    multi = Counter()
    empty = []
    report = []
    report.append("# 题目分组报告\n")

    for p in bank["papers"]:
        for q in p["questions"]:
            text = q["stem"] + " " + " ".join(o["text"] for o in q["options"])
            tags = classify(text)
            if not tags:
                tags = ["赛车设计与商业报告"]
                empty.append((p["name"], q["number"], q["stem"][:50]))
            q["groups"] = tags
            for t in tags:
                dist[t] += 1
            if len(tags) > 1:
                multi[tuple(sorted(tags))] += 1

    report.append("\n## 各组题数（含多标签）\n")
    for g in GROUPS:
        report.append(f"- {g}: {dist[g]}")
    report.append("\n## 多标签组合分布\n")
    for k, v in multi.most_common():
        report.append(f"- {' + '.join(k)}: {v}")
    report.append("\n## 无法分类（已兜底为赛车设计与商业报告，需人工核对）\n")
    for name, num, stem in empty:
        report.append(f"- {name} 第{num}题：{stem}")
    report.append("\n## 全部题目分组明细\n")
    for p in bank["papers"]:
        report.append(f"\n### {p['name']}\n")
        for q in p["questions"]:
            report.append(f"- 第{q['number']}题 [{', '.join(q['groups'])}] {q['stem'][:45]}")

    with io.open(BANK_JSON, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=2)
    with io.open(BANK_JS, "w", encoding="utf-8") as f:
        f.write("window.FSC_QUESTION_BANK = " + json.dumps(bank, ensure_ascii=False) + ";\n")
    with io.open(REPORT, "w", encoding="utf-8") as f:
        f.write("\n".join(report))
    print("分组完成。各组题数:", dict(dist))
    print("无法分类:", len(empty))
    print("报告:", REPORT)

if __name__ == "__main__":
    main()
