/**
 * 汇总总题库：把页面题库去重后，按题型写入 抢车号题库/总题库.md，
 * 并把去重结果同步到模拟器实际加载的 题库.js / 题库.json 与 总题库.json。
 *
 * 用法（在项目根目录下）：
 *   node 脚本/汇总总题库.js
 *
 * 数据来源：抢车号模拟器程序/题库.js（页面实际加载的题库）。
 * 重复题清单：脚本/重复题目处理.json（每题有稳定的 ID：卷名::原卷题号）。
 */
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const APP_DIR = path.join(ROOT, '抢车号模拟器程序');
const BANK_JSON = path.join(APP_DIR, '题库.json');
const BANK_JS = path.join(APP_DIR, '题库.js');
const OUT_MD = path.join(ROOT, '抢车号题库', '总题库.md');
const MASTER_JSON = path.join(ROOT, '抢车号题库', '总题库.json');
const DEDUP_JSON = path.join(__dirname, '重复题目处理.json');
const REPORT_MD = path.join(ROOT, '抢车号题库', '重复题合并记录.md');

function readJson(file) {
    return JSON.parse(fs.readFileSync(file, 'utf8').replace(/^\uFEFF/, ''));
}

function readJsBank(file) {
    const text = fs.readFileSync(file, 'utf8').replace(/^\uFEFF/, '');
    const start = text.indexOf('{');
    const end = text.lastIndexOf('}');
    if (start < 0 || end <= start) {
        throw new Error('题库.js 中未找到题库对象');
    }
    return JSON.parse(text.slice(start, end + 1));
}

// 用于判重的题目指纹：去掉空白和填空下划线后比较，避免同一题重复收录
function normalize(text) {
    return String(text == null ? '' : text)
        .replace(/\s+/g, '')
        .replace(/[_＿]+/g, '');
}

function questionKey(q) {
    const options = (q.options || [])
        .map(o => `${o.key}:${normalize(o.text)}`)
        .sort()
        .join('|');
    const answer = (q.answer || []).slice().sort().join(',');
    return [normalize(q.stem), q.type || '', options, answer].join('##');
}

function firstLine(text) {
    return String(text == null ? '' : text).replace(/\r\n/g, '\n').split('\n')[0].trim();
}

function restLines(text) {
    const lines = String(text == null ? '' : text).replace(/\r\n/g, '\n').split('\n').slice(1);
    while (lines.length && lines[lines.length - 1].trim() === '') lines.pop();
    return lines;
}

function answerText(q) {
    return (q.answer || []).slice().sort().join('、');
}

function questionId(source, q) {
    return `${source}::${q.number}`;
}

function flattenBank(bank) {
    const entries = [];
    for (const paper of bank.papers || []) {
        for (const q of paper.questions || []) {
            entries.push({ id: questionId(paper.name, q), q, source: paper.name });
        }
    }
    return entries;
}

function writeCrlfJson(file, data) {
    fs.writeFileSync(file, JSON.stringify(data, null, 2).replace(/\n/g, '\r\n'), 'utf8');
}

function main() {
    const bankJson = readJson(BANK_JSON);
    const jsBank = readJsBank(BANK_JS);
    if (JSON.stringify(bankJson) !== JSON.stringify(jsBank)) {
        console.warn('警告：题库.json 与 题库.js 内容不一致，以 题库.js 为准并同步。');
    }
    let bank = jsBank;

    // ---------- 读取并校验重复题清单 ----------
    const dedupConfig = readJson(DEDUP_JSON);
    const dedupGroups = dedupConfig.groups || [];
    const removedInfo = dedupConfig.removedInfo || {};

    const beforeEntries = flattenBank(bank);
    const beforeById = new Map();
    for (const entry of beforeEntries) {
        if (beforeById.has(entry.id)) {
            throw new Error(`题目 ID 重复：${entry.id}`);
        }
        beforeById.set(entry.id, entry);
    }

    const removeIds = new Set();
    for (const group of dedupGroups) {
        if (!group.keep || !Array.isArray(group.remove) || !group.remove.length) {
            throw new Error(`重复题目处理.json 格式错误：${JSON.stringify(group)}`);
        }
        if (!beforeById.has(group.keep)) {
            throw new Error(`重复题清单中的保留题 ID 不存在：${group.keep}`);
        }
        for (const id of group.remove) {
            if (id === group.keep) {
                throw new Error(`同一道题不能既保留又删除：${id}`);
            }
            if (removeIds.has(id)) {
                throw new Error(`重复题在多个组中重复列出：${id}`);
            }
            if (!beforeById.has(id) && !removedInfo[id]) {
                throw new Error(`重复题清单中的删除题 ID 不存在且没有历史记录：${id}`);
            }
            removeIds.add(id);
        }
    }
    for (const keepId of dedupGroups.map(g => g.keep)) {
        if (removeIds.has(keepId)) {
            throw new Error(`重复题清单存在冲突：${keepId} 既被保留又被删除`);
        }
    }

    // 如果删除的题目还在页面题库里，先把它们的信息记入 removedInfo，供合并记录使用
    const removedNow = beforeEntries.filter(e => removeIds.has(e.id));
    let infoChanged = false;
    for (const entry of removedNow) {
        if (!removedInfo[entry.id]) {
            removedInfo[entry.id] = {
                source: entry.source,
                number: entry.q.number,
                type: entry.q.type,
                stem: entry.q.stem,
                answer: answerText(entry.q)
            };
            infoChanged = true;
        }
    }
    if (infoChanged) {
        dedupConfig.removedInfo = removedInfo;
        fs.writeFileSync(DEDUP_JSON, JSON.stringify(dedupConfig, null, 2) + '\n', 'utf8');
    }

    // ---------- 从页面题库中删除重复题，并同步 题库.js / 题库.json ----------
    const cleanedPapers = (bank.papers || []).map(paper => {
        const questions = (paper.questions || []).filter(q => !removeIds.has(questionId(paper.name, q)));
        return { ...paper, questions };
    });
    const cleanedBank = { ...bank, papers: cleanedPapers };
    const bankNeedsWrite = removedNow.length > 0 || JSON.stringify(bankJson) !== JSON.stringify(cleanedBank);
    if (bankNeedsWrite) {
        writeCrlfJson(BANK_JSON, cleanedBank);
        fs.writeFileSync(BANK_JS, `window.FSC_QUESTION_BANK = ${JSON.stringify(cleanedBank)};\n`, 'utf8');
        console.log(`已从页面题库移除 ${removedNow.length} 道重复题，并同步 题库.js / 题库.json`);
    }
    bank = cleanedBank;

    // ---------- 生成去重后的题目列表并校验 ----------
    const entries = flattenBank(bank);
    const seen = new Map();
    const duplicateProblems = [];
    for (const entry of entries) {
        const key = questionKey(entry.q);
        if (seen.has(key)) {
            duplicateProblems.push(`${seen.get(key).id} 与 ${entry.id}`);
        } else {
            seen.set(key, entry);
        }
    }
    if (duplicateProblems.length) {
        throw new Error('页面题库中还有未登记的重复题，请先加入 脚本/重复题目处理.json：\n' + duplicateProblems.join('\n'));
    }

    const problems = [];
    for (const { q, id } of entries) {
        const keys = (q.options || []).map(o => o.key);
        if (!q.stem) problems.push(`[${id}] 缺少题干`);
        if (!keys.length) problems.push(`[${id}] 缺少选项：${firstLine(q.stem)}`);
        if (!q.answer || !q.answer.length) problems.push(`[${id}] 缺少答案：${firstLine(q.stem)}`);
        for (const a of q.answer || []) {
            if (!keys.includes(a)) problems.push(`[${id}] 答案 ${a} 不在选项中：${firstLine(q.stem)}`);
        }
    }

    // ---------- 同步 总题库.json（供数据引用） ----------
    const masterOut = {
        total: entries.length,
        questions: entries.map(({ q, source }, index) => ({
            id: index + 1,
            stem: q.stem,
            type: q.type,
            options: (q.options || []).map(o => ({ key: o.key, text: o.text })),
            answer: q.answer,
            groups: q.groups || [],
            source
        }))
    };
    let masterChanged = true;
    try {
        masterChanged = JSON.stringify(readJson(MASTER_JSON)) !== JSON.stringify(masterOut);
    } catch (e) {
        masterChanged = true;
    }
    if (masterChanged) {
        writeCrlfJson(MASTER_JSON, masterOut);
        console.log(`已同步 总题库.json（${entries.length} 道，已去重）`);
    }

    const papers = bank.papers || [];
    const originalCount = entries.length + removeIds.size;
    const typeCounts = { single: 0, multi: 0 };
    for (const { q } of entries) {
        typeCounts[q.type === 'multi' ? 'multi' : 'single'] += 1;
    }

    const sourceSingle = new Map();
    const sourceMulti = new Map();
    for (const entry of entries) {
        const isMulti = entry.q.type === 'multi';
        const map = isMulti ? sourceMulti : sourceSingle;
        map.set(entry.source, (map.get(entry.source) || 0) + 1);
    }

    // ---------- 生成 总题库.md ----------
    const lines = [];
    lines.push('# FSC 抢车号 总题库');
    lines.push('');
    lines.push(`> 共 ${entries.length} 道（按题型分类，已去重）。出题以此文档为准。`);
    lines.push('> 去重规则：题干、选项、正确答案基本相同的重复题只保留首次出现；选项或答案有实质差异的变体题按不同题保留。');
    lines.push(`> 去重前 ${originalCount} 道，已合并重复题 ${removeIds.size} 道（去重清单见 \`脚本/重复题目处理.json\`，合并明细见 \`抢车号题库/重复题合并记录.md\`）。`);
    lines.push(`> 页面题库 \`题库.js\` / \`题库.json\` 与 \`总题库.json\` 已同步为去重后的 ${entries.length} 道题，模拟器抽题只使用本文件收录的题目。`);
    lines.push(`> 由 \`脚本/汇总总题库.js\` 根据页面题库（${papers.length} 套卷子）自动汇总生成。`);
    lines.push('');
    lines.push('## 题型统计');
    lines.push('');
    lines.push('| 题型 | 题数 |');
    lines.push('| --- | ---: |');
    lines.push(`| 单选题 | ${typeCounts.single} |`);
    lines.push(`| 多选题 | ${typeCounts.multi} |`);
    lines.push(`| **合计** | **${entries.length}** |`);
    lines.push('');
    lines.push(`## 题目来源（共 ${papers.length} 套）`);
    lines.push('');
    lines.push('| 序号 | 来源 | 单选题 | 多选题 | 合计 |');
    lines.push('| ---: | --- | ---: | ---: | ---: |');
    let sourceIndex = 0;
    for (const paper of papers) {
        sourceIndex += 1;
        const s = sourceSingle.get(paper.name) || 0;
        const m = sourceMulti.get(paper.name) || 0;
        lines.push(`| ${sourceIndex} | ${paper.name} | ${s} | ${m} | ${s + m} |`);
    }
    lines.push(`|  | **合计** | **${typeCounts.single}** | **${typeCounts.multi}** | **${entries.length}** |`);
    lines.push('');
    lines.push('---');

    const sections = [
        { key: 'single', title: '一、单选题', typeLabel: '【单选】' },
        { key: 'multi', title: '二、多选题', typeLabel: '【多选】' }
    ];
    for (const section of sections) {
        const list = entries.filter(e => (section.key === 'multi') === (e.q.type === 'multi'));
        lines.push('');
        lines.push(`## ${section.title}（${list.length} 道）`);
        list.forEach(({ q, source }, index) => {
            lines.push('');
            lines.push(`### ${index + 1}. ${section.typeLabel} ${firstLine(q.stem)}　<答案 ${answerText(q)}>`);
            const extra = restLines(q.stem);
            if (extra.length) {
                lines.push('');
                for (const line of extra) lines.push(line);
            }
            for (const o of q.options || []) {
                const mark = (q.answer || []).includes(o.key) ? ' ✓' : '';
                lines.push(`- ${o.key}. ${o.text}${mark}`);
            }
            const groups = (q.groups && q.groups.length) ? q.groups.join('、') : '未分组';
            lines.push(`\`分组：${groups}　来源：${source}\``);
        });
    }
    lines.push('');

    fs.writeFileSync(OUT_MD, lines.join('\r\n'), 'utf8');

    // ---------- 生成重复题合并记录 ----------
    const keptById = new Map(entries.map(e => [e.id, e]));
    const report = [];
    report.push('# 总题库重复题合并记录');
    report.push('');
    report.push(`> 由 \`脚本/汇总总题库.js\` 根据 \`脚本/重复题目处理.json\` 生成。共合并 ${dedupGroups.length} 组、删除 ${removeIds.size} 道重复题；这些重复题已同时从页面题库 \`题库.js\` / \`题库.json\` 与 \`总题库.json\` 中移除，\`总题库.md\` 中只保留每组的第一道。`);
    report.push('');
    dedupGroups.forEach((group, index) => {
        const kept = keptById.get(group.keep);
        report.push(`## ${index + 1}. ${group.note || '重复题'}`);
        report.push('');
        if (kept) {
            report.push(`- 保留：\`${group.keep}\`　${firstLine(kept.q.stem)}　<答案 ${answerText(kept.q)}>`);
        } else {
            report.push(`- 保留：\`${group.keep}\`（当前题库未找到）`);
        }
        for (const id of group.remove) {
            const info = removedInfo[id];
            if (info) {
                report.push(`- 合并：\`${id}\`　${firstLine(info.stem)}　<答案 ${info.answer}>`);
            } else {
                report.push(`- 合并：\`${id}\``);
            }
        }
        report.push('');
    });
    fs.writeFileSync(REPORT_MD, report.join('\r\n'), 'utf8');

    console.log(`已生成 ${path.relative(ROOT, OUT_MD)}`);
    console.log(`页面题库：${entries.length} 道（去重前 ${originalCount} 道，合并重复题 ${removeIds.size} 道）`);
    console.log(`单选题：${typeCounts.single} 道，多选题：${typeCounts.multi} 道`);
    console.log(`已生成 ${path.relative(ROOT, REPORT_MD)}（${dedupGroups.length} 组）`);
    if (problems.length) {
        console.warn(`发现 ${problems.length} 处题目数据问题：`);
        for (const p of problems) console.warn(`  - ${p}`);
        process.exitCode = 1;
    }
}

main();
