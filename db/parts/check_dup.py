# -*- coding: utf-8 -*-
"""中间件题库批次查重：对 160 道新题做两两相似度检查。

用法:
  python db/parts/check_dup.py           # 校验四个分类片段
  python db/parts/check_dup.py --final   # 校验拼装后的 db/seed-extra-middleware.sql

注意：题面/答案里含 ```java 代码块，代码块内的 `;` 会让「取到第一个分号」的
粗暴切分会截断语句，因此这里复用 verify_parts 的逐行记录正则，按行解析。
"""
import io
import itertools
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

sys.path.insert(0, HERE)
from verify_parts import ROW, split_sections  # noqa: E402

FILES = [
    "middleware-mybatis.sql",
    "middleware-netty.sql",
    "middleware-rabbitmq.sql",
    "middleware-mongodb.sql",
]

# 相似度阈值：超过即人工复核
THRESHOLD = 0.75


def norm(s):
    """归一化：只保留中文与英文小写字母数字，去掉标点与空白。"""
    return re.sub(r"[^\u4e00-\u9fa5a-z0-9]", "", s.lower())


def levenshtein(a, b):
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1,
                           prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def ratio(a, b):
    m = max(len(a), len(b))
    return 1.0 if m == 0 else 1.0 - levenshtein(a, b) / m


def jaccard(a, b):
    def grams(s):
        return {s[i:i + 2] for i in range(len(s) - 1)} if len(s) > 1 else {s}
    ga, gb = grams(a), grams(b)
    if not ga or not gb:
        return 0.0
    return len(ga & gb) / len(ga | gb)


def parse_questions(text, fname):
    """逐行解析 question 记录（跳过列清单行与注释行）。"""
    items = []
    for ln in text.splitlines():
        s = ln.strip()
        if not s.startswith("("):
            continue
        if "'" not in s:
            continue          # 列清单行
        mm = ROW.match(s)
        if not mm:
            print(f"  ⚠ {fname}: 无法解析的行 {s[:60]}", file=sys.stderr)
            continue
        qid, cat, title, content, answer, diff = mm.groups()[:6]
        items.append({
            "id": int(qid), "cat": int(cat), "title": title,
            "content": content, "answer": answer, "file": fname,
        })
    return items


def load(final):
    items = []
    if final:
        if not os.path.exists(FINAL):
            print(f"缺失: {FINAL}", file=sys.stderr)
            return items
        with io.open(FINAL, encoding="utf-8") as f:
            sections = split_sections(f.read())
        for fname in FILES:
            body = sections.get(fname)
            if body is None:
                print(f"⚠ 拼装文件缺少片段 {fname}", file=sys.stderr)
                continue
            items.extend(parse_questions(body, fname))
        return items

    for fname in FILES:
        path = os.path.join(HERE, fname)
        if not os.path.exists(path):
            print(f"缺失: {fname}", file=sys.stderr)
            continue
        with io.open(path, encoding="utf-8") as f:
            items.extend(parse_questions(f.read(), fname))
    return items


def main():
    final = "--final" in sys.argv
    items = load(final)
    print(f"载入 {len(items)} 道题" + ("（拼装文件）" if final else "（片段）"))
    if not items:
        return 1
    if len(items) != 160:
        print(f"⚠ 期望 160 道，实际 {len(items)} 道", file=sys.stderr)

    ids = [it["id"] for it in items]
    if len(set(ids)) != len(ids):
        dup = sorted({i for i in ids if ids.count(i) > 1})
        print(f"✗ id 重复: {dup}", file=sys.stderr)
    else:
        print(f"✓ id 无重复（{min(ids)}-{max(ids)}）")

    hits = []
    for a, b in itertools.combinations(items, 2):
        ta, tb = norm(a["title"]), norm(b["title"])
        r, j = ratio(ta, tb), jaccard(ta, tb)
        score = max(r, j)
        if score >= THRESHOLD:
            hits.append((score, r, j, a, b))

    hits.sort(key=lambda x: -x[0])
    if not hits:
        print(f"✓ 标题两两相似度全部低于 {THRESHOLD}，无重复嫌疑")
    else:
        print(f"⚠ {len(hits)} 对标题相似度 >= {THRESHOLD}，需人工复核：")
        for score, r, j, a, b in hits:
            print(f"  {score:.3f} (lev={r:.3f} jac={j:.3f})  "
                  f"#{a['id']} {a['title']}  <->  #{b['id']} {b['title']}")

    print()
    dup_content = 0
    for a, b in itertools.combinations(items, 2):
        ca, cb = norm(a["content"])[:60], norm(b["content"])[:60]
        if ca and ca == cb:
            dup_content += 1
            print(f"  ⚠ 题干开头雷同: #{a['id']} 与 #{b['id']}")
    if dup_content == 0:
        print("✓ 题干开头无雷同")

    print()
    dup_title = 0
    seen = {}
    for it in items:
        k = norm(it["title"])
        if k in seen:
            dup_title += 1
            print(f"  ⚠ 标题完全相同: #{seen[k]} 与 #{it['id']} {it['title']}")
        else:
            seen[k] = it["id"]
    if dup_title == 0:
        print("✓ 标题无完全相同")

    return 0


if __name__ == "__main__":
    sys.exit(main())
