# -*- coding: utf-8 -*-
"""从四个片段文件里抽取指定题号，生成幂等 UPDATE 迁移（P0 事实性修正）。

背景：db/seed-extra-middleware.sql 用 INSERT IGNORE 灌库，已入库的题不会被覆盖，
      所以修正过答案的题目需要一条显式的 UPDATE 迁移，存量库才能同步。

用法: python db/parts/gen_fix_migration.py
输出: db/migration-v11-question-bank-fix.sql
"""
import io
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.dirname(HERE)
OUT = os.path.join(DB, "migration-v11-question-bank-fix.sql")

PARTS = [
    "middleware-mybatis.sql",
    "middleware-netty.sql",
    "middleware-rabbitmq.sql",
    "middleware-mongodb.sql",
]

# 本次 P0 修正涉及的题号 -> 修正摘要（写进 SQL 注释，便于回溯）
TARGETS = {
    1314: "默认代理工厂自 3.3.0 起为 JavassistProxyFactory；CglibProxyFactory 自 3.5.10 弃用",
    1316: "插件拦截顺序：后注册的在最外层、最先执行（原文写反）",
    1397: "prefetch 作用域按 consumer；补 prefetch=0 表示不限制",
    1398: "死信条件 3 条改 4 条（补 quorum delivery-limit）；补 nack 不计次与防环规则",
    1399: "延迟插件已停止维护；补 4.4 quorum 原生延迟；补插件边界与风险",
    1437: "$group 空输入不输出文档；allowDiskUse 自 6.0 默认 true",
    1440: "选举时间表述；补成员 ≤50、投票成员 ≤7",
    1449: "16 MiB = 16,777,216 字节；补 BSON 100 层嵌套上限",
}

ROW = re.compile(
    r"^\((\d+),\s*(\d+),\s*'(.*?)',\s*'(.*?)',\s*'(.*?)',\s*(\d+),\s*(\d+),\s*'(.*?)',"
    r"\s*(\d+),\s*(\d+),\s*DATE_(ADD|SUB)\(NOW\(3\),\s*INTERVAL\s+(\d+)\s+MINUTE\),\s*(\d+)\)[,;]?$",
    re.S,
)


def decode_literal(s):
    """把片段里的 SQL 字面量还原成真实文本。

    片段里两种转义并存：`''` 表示一个单引号，`\\n` 表示换行。
    必须先还原成真实文本，再按目标格式重新转义，否则 `''` 会被二次转义成两个引号。
    """
    s = s.replace("''", "'")
    out = []
    i = 0
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s):
            nxt = s[i + 1]
            if nxt == "n":
                out.append("\n")
            elif nxt == "t":
                out.append("\t")
            elif nxt == "r":
                out.append("\r")
            elif nxt == "0":
                out.append("\0")
            elif nxt == "'":
                out.append("'")
            elif nxt == '"':
                out.append('"')
            elif nxt == "\\":
                out.append("\\")
            else:
                out.append(nxt)
            i += 2
            continue
        out.append(s[i])
        i += 1
    return "".join(out)


def sql_quote(s):
    """把片段里的字面内容重新包成 MySQL 单引号字符串。

    先还原成真实文本，再把反斜杠与单引号按 MySQL 规则转义；
    换行仍输出为 `\\n` 转义序列，保证生成的 SQL 是单行、便于人工核对。
    """
    text = decode_literal(s)
    out = []
    for ch in text:
        if ch == "\\":
            out.append("\\\\")
        elif ch == "'":
            out.append("\\'")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ch == "\0":
            out.append("\\0")
        else:
            out.append(ch)
    return "'" + "".join(out) + "'"


def collect():
    found = {}
    for name in PARTS:
        path = os.path.join(HERE, name)
        with io.open(path, encoding="utf-8") as f:
            text = f.read()
        for ln in text.splitlines():
            s = ln.strip()
            if not s.startswith("(") or "'" not in s:
                continue
            m = ROW.match(s)
            if not m:
                continue
            qid = int(m.group(1))
            if qid in TARGETS:
                found[qid] = {
                    "file": name,
                    "title": m.group(3),
                    "content": m.group(4),
                    "answer": m.group(5),
                }
    return found


HEADER = """-- ============================================================
-- 码上记 CodeInterview · v4.30 题库事实性修正（P0，8 题）
-- ------------------------------------------------------------
-- 背景：`db/seed-extra-middleware.sql` 用 INSERT IGNORE 灌库，对已存在的 id 不会覆盖。
--       这批题目在联网调研（开发文档/11）后修正了过时/错误的技术口径，
--       存量库必须靠本迁移同步，全新库执行 seed 后本文件为空操作、同样幂等。
--
-- 范围：只 UPDATE `question` 的 title / content_md / answer_md / updated_at，
--       不改表结构、不新增/删除行、不动其它题目。
--
-- 修正清单：
%s
--
-- 依据（官方文档）：
--   MyBatis  https://mybatis.org/mybatis-3/apidocs/org/apache/ibatis/executor/loader/class-use/ProxyFactory.html
--   RabbitMQ https://www.rabbitmq.com/docs/dlx
--   RabbitMQ https://www.rabbitmq.com/docs/consumer-prefetch
--   RabbitMQ https://github.com/rabbitmq/rabbitmq-delayed-message-exchange
--   MongoDB  https://www.mongodb.com/docs/manual/reference/bson-documents/
--   MongoDB  https://www.mongodb.com/docs/manual/reference/replica-configuration/
--
-- 执行：
--   "D:\\Develop\\MySQL\\MySQLServer8.0\\bin\\mysql.exe" -uroot -p --default-character-set=utf8mb4 \\
--     -e "source D:/Develop/Agent/projects/CodeInterview/db/migration-v11-question-bank-fix.sql"
-- 回滚：修正内容为纯文本替换，回滚需重新执行旧版 seed（不推荐）；建议先备份。
-- ============================================================
USE `codeinterview`;
"""

FOOTER = """
-- ------------------------------------------------------------
-- 自检：应输出 8 行，且 checked=1 表示每条都已写入
-- ------------------------------------------------------------
SELECT id,
       LEFT(title, 24) AS title,
       CHAR_LENGTH(answer_md) AS answer_len,
       updated_at
FROM `question`
WHERE id IN (1314, 1316, 1397, 1398, 1399, 1437, 1440, 1449)
ORDER BY id;
"""


def main():
    found = collect()
    missing = sorted(set(TARGETS) - set(found))
    if missing:
        print("✗ 片段里找不到题号: " + ", ".join(map(str, missing)), file=sys.stderr)
        return 1

    lines = []
    for qid in sorted(TARGETS):
        row = found[qid]
        lines.append("--   %d  %s（%s）" % (qid, TARGETS[qid], row["file"]))
    header = HEADER % "\n".join(lines)

    body = []
    for qid in sorted(TARGETS):
        row = found[qid]
        body.append("-- %d · %s" % (qid, row["title"]))
        body.append(
            "UPDATE `question`\n"
            "SET `title`      = %s,\n"
            "    `content_md` = %s,\n"
            "    `answer_md`  = %s,\n"
            "    `updated_at` = NOW(3)\n"
            "WHERE `id` = %d;\n" % (
                sql_quote(row["title"]),
                sql_quote(row["content"]),
                sql_quote(row["answer"]),
                qid,
            )
        )

    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(header)
        f.write("\n")
        f.write("\n".join(body))
        f.write(FOOTER)

    print("已生成 %s" % OUT)
    print("  修正题号: %s" % ", ".join(map(str, sorted(TARGETS))))
    print("  字节数: %d" % os.path.getsize(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
