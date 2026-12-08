# -*- coding: utf-8 -*-
"""把 db/parts/ 下的四个分类片段拼装为 db/seed-extra-middleware.sql。

用法: python db/parts/assemble.py
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.dirname(HERE)
OUT = os.path.join(DB, "seed-extra-middleware.sql")

PARTS = [
    ("00-tags.sql", "新增标签（15 个，id 148-162）"),
    ("middleware-mybatis.sql", "MyBatis 40 题（id 1301-1340，分类 210）"),
    ("middleware-netty.sql", "Netty 40 题（id 1341-1380，分类 211）"),
    ("middleware-rabbitmq.sql", "RabbitMQ 40 题（id 1381-1420，分类 207）"),
    ("middleware-mongodb.sql", "MongoDB 40 题（id 1421-1460，分类 219）"),
]

# 每个分类片段的分钟基准：分类内第 s 题（s=1 最基础）取 NOW(3) - (base + s) 分钟。
# 四段窗口 1..40 / 41..80 / 81..120 / 121..160 互不重叠，且各自严格递减；
# 全部落在「现在之前」，既不会出现未来发布时间，又比存量最大 published_at
# （2026-11-21）新，因此在 published_at DESC 下四类新题整体排在存量之前。
MINUTE_BASE = {
    "middleware-mybatis.sql": 0,
    "middleware-netty.sql": 40,
    "middleware-rabbitmq.sql": 80,
    "middleware-mongodb.sql": 120,
}

MINUTE_RE = re.compile(r"(DATE_(?:ADD|SUB))\(NOW\(3\),\s*INTERVAL\s+\d+\s+MINUTE\)")

HEADER = """-- ============================================================
-- 码上记 CodeInterview · 中间件题库扩容批次（160 道 + 15 个标签）
-- ------------------------------------------------------------
-- 前置：已执行 db/init.sql 与 db/migration-v1-expansion.sql。
-- 幂等：固定 id（question 1301-1460、tag 148-162）+ INSERT IGNORE，
--       重复执行不产生重复行；question_tag 靠 uk_question_tag 幂等。
-- 范围：只 INSERT IGNORE `tag` / `question` / `question_tag`，
--       不改表结构、不含 UPDATE/DELETE，不触碰存量数据。
-- 梯度：分类内第 s 题（s=1 最基础）的 published_at 取
--       DATE_SUB(NOW(3), INTERVAL (B + s) MINUTE)，
--       即 s 越小时间越近，在默认列表 published_at DESC 下正向呈现；
--       且全部早于 NOW(3)，不会出现「未来发布时间」。
--       四个分类的 B 分别为 0 / 40 / 80 / 120，窗口 1..40 / 41..80 /
--       81..120 / 121..160 互不重叠。
-- 执行："D:\\Develop\\MySQL\\MySQLServer8.0\\bin\\mysql.exe" -uroot -p \\
--         --default-character-set=utf8mb4 -e "source .../db/seed-extra-middleware.sql"
-- ============================================================
USE `codeinterview`;
"""


def strip_preamble(text: str) -> str:
    """去掉片段自身的注释头与 USE 语句，只保留可执行部分。"""
    lines = text.splitlines()
    out = []
    for ln in lines:
        s = ln.strip()
        if s.startswith("--"):
            continue
        if re.match(r"^USE\s+`?codeinterview`?\s*;?$", s, re.I):
            continue
        out.append(ln)
    return "\n".join(out).strip()


def normalize_minutes(body: str, fname: str) -> str:
    """把 question 记录里的发布时间重写为 NOW(3) - (base + s) 分钟。

    片段作者对公式的展开可能有 ±1 偏差、方向也可能写反，这里统一归一：
    第 s 题（s=1 最基础）取 base + s 分钟之前，保证分类内严格递减、
    四段窗口互不重叠，且全部落在「现在之前」不出现未来时间。
    """
    base = MINUTE_BASE.get(fname)
    if base is None:
        return body

    lines = body.splitlines()
    seq = 0          # 当前分类内的题序号（1 起）
    fixed = 0
    out = []
    for ln in lines:
        s = ln.strip()
        if s.startswith("(") and "INTERVAL" in s:
            seq += 1
            want = base + seq
            new_ln, n = MINUTE_RE.subn(
                f"DATE_SUB(NOW(3), INTERVAL {want} MINUTE)", ln, count=1)
            if n != 1:
                raise SystemExit(f"{fname}: 第 {seq} 题找不到 published_at 子句")
            if new_ln != ln:
                fixed += 1
            out.append(new_ln)
        else:
            out.append(ln)
    if seq != 40:
        raise SystemExit(f"{fname}: question 记录数 {seq} != 40")
    if fixed:
        print(f"  · {fname}: 归一修正 {fixed} 行的发布时间")
    return "\n".join(out)


def main():
    chunks = [HEADER]
    for fname, title in PARTS:
        path = os.path.join(HERE, fname)
        if not os.path.exists(path):
            print(f"缺失片段: {fname}", file=sys.stderr)
            return 1
        with io.open(path, encoding="utf-8") as f:
            body = strip_preamble(f.read())
        if not body:
            print(f"片段为空: {fname}", file=sys.stderr)
            return 1
        body = normalize_minutes(body, fname)
        # 段头第一行固定写 `-- <文件名>.sql`，verify_parts.py --final 靠它切段
        chunks.append(f"\n-- ------------------------------------------------------------\n"
                      f"-- {fname}\n"
                      f"-- {title}\n"
                      f"-- ------------------------------------------------------------\n"
                      f"{body}\n")

    text = "\n".join(chunks)
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"已生成 {OUT}")
    print(f"  字节数: {len(text.encode('utf-8'))}")
    print(f"  行数: {len(text.splitlines())}")
    print(f"  INSERT 语句数: {len(re.findall(r'INSERT IGNORE', text))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
