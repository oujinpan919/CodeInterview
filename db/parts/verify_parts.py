# -*- coding: utf-8 -*-
"""校验中间件题库批次 SQL 片段的结构与内容质量。

用法:
  python db/parts/verify_parts.py            # 校验 db/parts/ 四个分类片段
  python db/parts/verify_parts.py --final    # 校验拼装后的 db/seed-extra-middleware.sql

说明：片段阶段允许两种写法——`DATE_SUB(NOW(3), INTERVAL n MINUTE)` 逐增，
      或 `DATE_ADD(...)` 逐减；具体方向与基准值由 assemble.py 统一归一为
      DATE_SUB(base+s)，因此片段作者对公式的 ±1 展开差异不会导致误报。
"""
import io
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.dirname(HERE)
FINAL = os.path.join(DB, "seed-extra-middleware.sql")

SPEC = [
    # (文件名, category_id, id 起, id 止, 分钟基准, tag_ids)
    # 分钟基准 = 分类内最基础题「距现在多少分钟」的偏移，实际取 base+1；
    # 四段窗口 1..40 / 41..80 / 81..120 / 121..160 互不重叠
    ("middleware-mybatis.sql", 210, 1301, 1340, 0, [148, 149, 150, 151]),
    ("middleware-netty.sql", 211, 1341, 1380, 40, [152, 153, 154, 155]),
    ("middleware-rabbitmq.sql", 207, 1381, 1420, 80, [156, 157, 158, 159]),
    ("middleware-mongodb.sql", 219, 1421, 1460, 120, [160, 161, 162]),
]

HAN = re.compile(r"[\u4e00-\u9fa5]")

ROW = re.compile(
    r"^\((\d+),\s*(\d+),\s*'(.*?)',\s*'(.*?)',\s*'(.*?)',\s*(\d+),\s*(\d+),\s*'(.*?)',"
    r"\s*(\d+),\s*(\d+),\s*DATE_(ADD|SUB)\(NOW\(3\),\s*INTERVAL\s+(\d+)\s+MINUTE\),\s*(\d+)\)[,;]?$",
    re.S,
)

# 只认「语句级」关键字：把字符串字面量抹掉后再找，避免正文里的 drop / update 误报
STMT_FORBIDDEN = re.compile(
    r"(?im)^\s*(UPDATE|DELETE\s+FROM|DROP\s+(TABLE|DATABASE|INDEX)|ALTER\s+TABLE|CREATE\s+(TABLE|INDEX|DATABASE))\b"
)
STRING_LIT = re.compile(r"'(?:[^']|'')*'", re.S)


def han_count(s):
    return len(HAN.findall(s))


def split_sections(raw):
    """把拼装文件按 `-- 文件名` 段注释切成 {文件名: 正文}。"""
    out = {}
    cur = None
    buf = []
    for ln in raw.splitlines():
        m = re.match(r"^--\s*(\S+\.sql)\s*$", ln.strip())
        # 段注释形如 "-- middleware-mybatis.sql: ..." 不在本脚本生成，忽略
        if m:
            if cur:
                out[cur] = "\n".join(buf)
            cur = m.group(1)
            buf = []
        else:
            buf.append(ln)
    if cur:
        out[cur] = "\n".join(buf)
    return out


def check_block(text, name, cat_id, id_from, id_to, base_min, tag_ids):
    errs = []
    info = {}

    # 1) 语句级禁止项
    stripped = STRING_LIT.sub("''", text)
    for m in STMT_FORBIDDEN.finditer(stripped):
        errs.append(f"{name}: 含禁止语句 {m.group(1)}")

    # 2) question 记录：按完整行模式匹配，不依赖「行首是否为 (」
    qsec = re.search(r"INSERT IGNORE INTO `question`(.*?);\s*$",
                     text, re.S | re.M)
    if not qsec:
        qsec = re.search(r"INSERT IGNORE INTO `question`(.*?);", text, re.S)
    if not qsec:
        return errs + [f"{name}: 找不到 INSERT IGNORE INTO question 段"], info

    rows = []
    for ln in qsec.group(1).splitlines():
        s = ln.strip()
        if not s.startswith("("):
            continue
        # 列清单行（如 "(`id`, `category_id`, ...)"）没有单引号字面量，直接跳过
        if "'" not in s:
            continue
        mm = ROW.match(s)
        if mm:
            rows.append(mm.groups())
        else:
            errs.append(f"{name}: 无法解析的记录行: {s[:90]}")

    if len(rows) != 40:
        errs.append(f"{name}: question 行数 {len(rows)} != 40")

    seen_ids, seen_min = [], []
    cmin, cmax, amin, amax = 10**9, 0, 10**9, 0
    diff_dist = {1: 0, 2: 0, 3: 0}

    for idx, g in enumerate(rows):
        (qid, qcat, title, content, answer, diff, status, source,
         vc, pc, op, mins, creator) = g
        qid, qcat, diff, status, mins, vc, pc, creator = map(
            int, (qid, qcat, diff, status, mins, vc, pc, creator))

        seen_ids.append(qid)
        seen_min.append(mins)
        diff_dist[diff] = diff_dist.get(diff, 0) + 1

        if op != "SUB":
            errs.append(f"{name}: id={qid} 用了 DATE_{op}，应为 DATE_SUB"
                        "（发布时间必须早于 NOW，不能是未来时间）")

        if qid != id_from + idx:
            errs.append(f"{name}: 第 {idx+1} 条 id={qid}，应为 {id_from+idx}")
        if qcat != cat_id:
            errs.append(f"{name}: id={qid} category_id={qcat}，应为 {cat_id}")
        if status != 1:
            errs.append(f"{name}: id={qid} status={status}，应为 1")
        if source != "中间件题库":
            errs.append(f"{name}: id={qid} source={source!r}")
        if vc != 0 or pc != 0 or creator != 1:
            errs.append(f"{name}: id={qid} view/practice/created_by 非 0/0/1")
        if len(title) > 120:
            errs.append(f"{name}: id={qid} title 长度 {len(title)} > 120")
        if diff not in (1, 2, 3):
            errs.append(f"{name}: id={qid} difficulty={diff} 越界")

        cn, an = han_count(content), han_count(answer)
        cmin, cmax = min(cmin, cn), max(cmax, cn)
        amin, amax = min(amin, an), max(amax, an)
        if not (100 <= cn <= 200):
            errs.append(f"{name}: id={qid} content 汉字 {cn} 不在 100-200")
        if not (600 <= an <= 900):
            errs.append(f"{name}: id={qid} answer 汉字 {an} 不在 600-900")

    if seen_ids != list(range(id_from, id_to + 1)):
        errs.append(f"{name}: id 序列不连续")
    if len(set(seen_min)) != len(seen_min):
        errs.append(f"{name}: published_at 分钟数有重复")

    # 分钟数是「距今多少分钟」：题号越大（越难）应越早发布，必须严格逐增 1。
    # 片段与拼装文件都要求 DATE_SUB，方向反了就是未来时间，必须拦住。
    if len(seen_min) > 1:
        steps = {seen_min[i + 1] - seen_min[i] for i in range(len(seen_min) - 1)}
        if steps != {1}:
            errs.append(f"{name}: 分钟数步长集合 {sorted(steps)}，应恒为 {{1}}")
    if seen_min and seen_min[0] != base_min + 1:
        errs.append(f"{name}: 首题距现在 {seen_min[0]} 分钟，"
                    f"规范应为 {base_min + 1}")

    # 3) question_tag
    tag_stat = {}
    mt = re.search(r"INSERT IGNORE INTO `question_tag`\s*\(`question_id`,\s*`tag_id`\)\s*VALUES(.*?);",
                   text, re.S)
    if not mt:
        errs.append(f"{name}: 找不到 question_tag 段")
    else:
        pairs = re.findall(r"\((\d+),\s*(\d+)\)", mt.group(1))
        if not (40 <= len(pairs) <= 80):
            errs.append(f"{name}: question_tag 行数 {len(pairs)} 不在 40-80")
        for q, t in pairs:
            q, t = int(q), int(t)
            if t not in tag_ids:
                errs.append(f"{name}: question_tag 引用非法 tag_id {t}")
            if not (id_from <= q <= id_to):
                errs.append(f"{name}: question_tag 引用非法 question_id {q}")
            tag_stat[t] = tag_stat.get(t, 0) + 1
        covered = len({int(q) for q, _ in pairs})
        if covered != len(rows):
            errs.append(f"{name}: 有 {len(rows)-covered} 道题没有标签")
        for t in tag_ids:
            if tag_stat.get(t, 0) < 6:
                errs.append(f"{name}: tag {t} 仅 {tag_stat.get(t,0)} 题，少于 6")
        info["tags"] = len(pairs)

    info.update({
        "rows": len(rows),
        "content": (cmin, cmax),
        "answer": (amin, amax),
        "tag_stat": tag_stat,
        "diff": diff_dist,
        "minutes": (seen_min[0], seen_min[-1]) if seen_min else (None, None),
    })
    return errs, info


def main():
    final = "--final" in sys.argv
    missing = []
    if final:
        if not os.path.exists(FINAL):
            print(f"缺失: {FINAL}", file=sys.stderr)
            return 1
        with io.open(FINAL, encoding="utf-8") as f:
            raw = f.read()
        sections = split_sections(raw)
        targets = []
        for spec in SPEC:
            body = sections.get(spec[0])
            if body is None:
                print(f"✗ 拼装文件缺少片段 {spec[0]}", file=sys.stderr)
                return 1
            targets.append((body,) + spec)
    else:
        targets = []
        missing = []
        for spec in SPEC:
            path = os.path.join(HERE, spec[0])
            if not os.path.exists(path):
                missing.append(spec[0])
                continue
            with io.open(path, encoding="utf-8") as f:
                targets.append((f.read(),) + spec)
        if missing:
            print("✗ 缺失片段: " + ", ".join(missing), file=sys.stderr)

    all_errs = []
    if missing:
        all_errs.extend([f"缺失片段: {m}" for m in missing])
    for body, fname, cat_id, id_from, id_to, base_min, tag_ids in targets:
        errs, info = check_block(body, fname, cat_id, id_from, id_to,
                                 base_min, tag_ids)
        all_errs.extend(errs)
        print(f"--- {fname} ---")
        if info:
            print(f"  question 行数: {info['rows']}  question_tag 行数: {info.get('tags', 0)}")
            print(f"  分钟数: {info['minutes'][0]} -> {info['minutes'][1]}")
            print(f"  content 汉字: {info['content'][0]}-{info['content'][1]}  "
                  f"answer 汉字: {info['answer'][0]}-{info['answer'][1]}")
            print(f"  难度分布: {info['diff']}")
            print(f"  标签分布: {dict(sorted(info['tag_stat'].items()))}")
        if errs:
            for e in errs[:30]:
                print("  ✗ " + e)
            if len(errs) > 30:
                print(f"  ... 另有 {len(errs)-30} 条")
        else:
            print("  ✓ 全部通过")

    print()
    if all_errs:
        print(f"总计 {len(all_errs)} 个问题")
        return 1
    print("全部校验通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
