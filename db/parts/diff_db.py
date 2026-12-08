# -*- coding: utf-8 -*-
"""比对 db/parts/ 片段与数据库中的实际内容是否一致（防止「改了片段没入库」）。

用法: python db/parts/diff_db.py
"""
import io
import os
import re
import subprocess
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
MYSQL = r"D:\Develop\MySQL\MySQLServer8.0\bin\mysql.exe"

PARTS = [
    "middleware-mybatis.sql",
    "middleware-netty.sql",
    "middleware-rabbitmq.sql",
    "middleware-mongodb.sql",
]

ROW = re.compile(
    r"^\((\d+),\s*(\d+),\s*'(.*?)',\s*'(.*?)',\s*'(.*?)',\s*(\d+),\s*(\d+),\s*'(.*?)',"
    r"\s*(\d+),\s*(\d+),\s*DATE_(ADD|SUB)\(NOW\(3\),\s*INTERVAL\s+(\d+)\s+MINUTE\),\s*(\d+)\)[,;]?$",
    re.S,
)


def unescape(s):
    """把片段里的 SQL 字面量还原成真实文本。

    片段用的是两种 MySQL 转义并存：`\\n` 换行，以及 `''` 表示一个单引号。
    两者在 MySQL 解析后都会变成真实字符，比对前必须同样还原。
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
            elif nxt == "'":
                out.append("'")
            elif nxt == "\\":
                out.append("\\")
            else:
                out.append(nxt)
            i += 2
            continue
        out.append(s[i])
        i += 1
    return "".join(out)


def load_parts():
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
            found[qid] = {
                "title": unescape(m.group(3)),
                "content": unescape(m.group(4)),
                "answer": unescape(m.group(5)),
            }
    return found


def load_db():
    ids = ",".join(str(i) for i in range(1301, 1461))
    sql = (
        "SELECT id, title, content_md, answer_md FROM codeinterview.question "
        "WHERE id IN (%s) ORDER BY id;" % ids
    )
    # 用制表符分隔 + 十六进制，避免换行/制表符把行切断
    sql = (
        "SELECT id, HEX(title), HEX(content_md), HEX(answer_md) FROM codeinterview.question "
        "WHERE id IN (%s) ORDER BY id;" % ids
    )
    p = subprocess.run(
        [MYSQL, "-uroot", "-p123456", "--default-character-set=utf8mb4", "-N", "-B", "-e", sql],
        capture_output=True,
    )
    rows = {}
    for line in p.stdout.decode("utf-8", "replace").splitlines():
        parts = line.split("\t")
        if len(parts) != 4:
            continue
        qid = int(parts[0])
        dec = lambda h: bytes.fromhex(h).decode("utf-8") if h != "NULL" else ""
        rows[qid] = {
            "title": dec(parts[1]),
            "content": dec(parts[2]),
            "answer": dec(parts[3]),
        }
    return rows


def main():
    parts = load_parts()
    db = load_db()
    if not db:
        print("✗ 数据库无 1301-1460 的题目", file=sys.stderr)
        return 1

    bad = 0
    for qid in sorted(parts):
        if qid not in db:
            print(f"✗ {qid} 在数据库里不存在")
            bad += 1
            continue
        for field in ("title", "content", "answer"):
            a, b = parts[qid][field], db[qid][field]
            if a != b:
                print(f"✗ {qid} {field} 不一致: 片段 {len(a)} 字 vs 库 {len(b)} 字")
                # 找第一个差异位置，方便定位
                for i, (x, y) in enumerate(zip(a, b)):
                    if x != y:
                        print(f"    首个差异 @{i}: 片段 {a[max(0,i-20):i+20]!r}")
                        print(f"                库   {b[max(0,i-20):i+20]!r}")
                        break
                bad += 1

    print()
    if bad:
        print(f"✗ {bad} 处不一致（片段改了但库没同步，或反之）")
        return 1
    print(f"✓ {len(parts)} 道题的 title/content/answer 与数据库完全一致")
    return 0


if __name__ == "__main__":
    sys.exit(main())
