"""把 `python -m pytest` 的完整输出写成 evidence/tests.txt（UTF-8 + LF）。"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    proc = subprocess.run(
        [sys.executable, "-m", "pytest"],
        cwd=str(ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"},
    )
    output = (proc.stdout or "").replace("\r\n", "\n")
    target = ROOT / "evidence" / "tests.txt"
    target.parent.mkdir(exist_ok=True)
    target.write_text(output, encoding="utf-8", newline="\n")
    last = [line for line in output.splitlines() if line.strip()][-1]
    print("exit:", proc.returncode)
    print("last:", last)
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
