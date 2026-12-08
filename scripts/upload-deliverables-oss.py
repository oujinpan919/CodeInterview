#!/usr/bin/env python3
"""
把 deliverables/ 下的图片上传到阿里云 OSS。

凭证从环境变量读取（不要把 AK/SK 写进这个文件，也不要提交到仓库）：
    OSS_ACCESS_KEY_ID
    OSS_ACCESS_KEY_SECRET

可选环境变量：
    OSS_ENDPOINT   默认 oss-cn-shenzhen.aliyuncs.com
    OSS_BUCKET     默认 codeinterview
    OSS_PREFIX     默认 codeinterview/screenshots

用法：
    python scripts/upload-deliverables-oss.py
    python scripts/upload-deliverables-oss.py --dir deliverables/assistant-ui --prefix foo/bar

注意：该 Bucket 是私有读（ACL=private），上传后不能直接用裸 URL 访问，
需要 bucket.sign_url() 生成带签名的临时地址（见 --sign 选项）。
"""

import argparse
import os
import sys
from pathlib import Path

try:
    import oss2
except ImportError:
    sys.exit("缺少依赖：pip install oss2")

ROOT = Path(__file__).resolve().parent.parent
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}


def build_bucket():
    ak = os.environ.get("OSS_ACCESS_KEY_ID")
    sk = os.environ.get("OSS_ACCESS_KEY_SECRET")
    if not ak or not sk:
        sys.exit(
            "未找到凭证。请先设置环境变量：\n"
            '  $env:OSS_ACCESS_KEY_ID = "..."\n'
            '  $env:OSS_ACCESS_KEY_SECRET = "..."'
        )
    endpoint = os.environ.get("OSS_ENDPOINT", "oss-cn-shenzhen.aliyuncs.com")
    bucket_name = os.environ.get("OSS_BUCKET", "codeinterview")
    return oss2.Bucket(oss2.Auth(ak, sk), endpoint, bucket_name), endpoint, bucket_name


def main():
    parser = argparse.ArgumentParser(description="上传图片到 OSS")
    parser.add_argument("--dir", default="deliverables/assistant-ui", help="本地目录（相对仓库根）")
    parser.add_argument("--prefix", default=os.environ.get("OSS_PREFIX", "codeinterview/screenshots"))
    parser.add_argument("--sign", type=int, metavar="SECONDS", help="上传后打印有效期 N 秒的签名 URL")
    args = parser.parse_args()

    src = Path(args.dir)
    if not src.is_absolute():
        src = ROOT / src
    if not src.is_dir():
        sys.exit(f"目录不存在：{src}")

    files = sorted(p for p in src.iterdir() if p.suffix.lower() in IMAGE_SUFFIXES)
    if not files:
        sys.exit(f"{src} 下没有图片文件")

    bucket, endpoint, bucket_name = build_bucket()
    prefix = args.prefix.strip("/")
    print(f"目标：oss://{bucket_name}/{prefix}/   （{len(files)} 个文件）\n")

    ok, failed = [], []
    for p in files:
        key = f"{prefix}/{p.name}"
        try:
            bucket.put_object_from_file(key, str(p))
            ok.append(key)
            print(f"  OK   {p.name}  ({p.stat().st_size / 1024:.1f} KB)")
        except Exception as exc:  # noqa: BLE001 - 逐个报告，不中断整批
            failed.append((p.name, exc))
            print(f"  FAIL {p.name}  {type(exc).__name__}: {exc}")

    print(f"\n成功 {len(ok)} / 失败 {len(failed)}")

    if args.sign and ok:
        print(f"\n签名 URL（有效期 {args.sign} 秒）：")
        for key in ok:
            print(f"  {bucket.sign_url('GET', key, args.sign)}")

    print(f"\n访问提示：Bucket ACL 为私有，裸 URL https://{bucket_name}.{endpoint}/<key> 会返回 403；")
    print("需要长期外链的话，请在控制台把 Bucket（或该目录）改成公共读，或走 CDN 域名。")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
