"""按正确编码打印出处文件中命中正则的行（只读）。

用法：
  python -I show_lines.py git  <仓库路径> <sha> <相对路径> <正则> [行数上限]
  python -I show_lines.py file <绝对路径> <正则> [行数上限]
"""
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="gbk", errors="replace")


def emit(lines, pat, limit):
    rx = re.compile(pat)
    n = 0
    for idx, line in enumerate(lines, 1):
        if rx.search(line):
            print(f"{idx}: {line.rstrip()[:700]}")
            n += 1
            if n >= limit:
                break
    if n == 0:
        print("  (无命中)")


def main(argv):
    mode = argv[1]
    if mode == "git":
        _, repo, sha, path, pat = argv[1:6]
        limit = int(argv[6]) if len(argv) > 6 else 8
        r = subprocess.run(["git", "-C", repo, "show", f"{sha}:{path}"], capture_output=True)
        if r.returncode != 0:
            print("  (读取失败)", r.stderr.decode("utf-8", "replace")[:200])
            return
        print(f"----- {sha[:10]} : {path}")
        emit(r.stdout.decode("utf-8", "replace").splitlines(), pat, limit)
    elif mode == "file":
        _, path, pat = argv[1:4]
        limit = int(argv[4]) if len(argv) > 4 else 8
        try:
            text = open(path, encoding="utf-8", errors="replace").read()
        except OSError as exc:
            print("  (读取失败)", exc)
            return
        print(f"----- {path}")
        emit(text.splitlines(), pat, limit)


if __name__ == "__main__":
    main(sys.argv)
