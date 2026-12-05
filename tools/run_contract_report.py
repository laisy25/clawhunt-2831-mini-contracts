"""运行报告：起真实 uvicorn，逐个请求 12 个 /api/mini/* 接口，用契约校验，
生成 docs/run-report.md 与 evidence/http-demo.txt。

不依赖 pytest，便于单独复跑；pytest 的完整输出另存 evidence/tests.txt。
"""

from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.mini.routes import MINI_TOKEN  # noqa: E402
from tools.contract_audit import (  # noqa: E402
    PAGE_ORDER,
    backend_enum_registry,
    enum_drift,
    load_contracts,
    validate_payload,
)

CST = timezone(timedelta(hours=8))


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def start_server() -> tuple[subprocess.Popen | None, str]:
    external = (os.environ.get("MINI_BASE_URL") or "").rstrip("/")
    if external:
        return None, external
    port = free_port()
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port), "--log-level", "warning"],
        cwd=str(ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    url = f"http://127.0.0.1:{port}"
    deadline = time.time() + 40
    while time.time() < deadline:
        try:
            with httpx.Client(base_url=url, timeout=2.0, trust_env=False) as probe:
                if probe.get("/api/mini/healthz").status_code == 200:
                    return proc, url
        except httpx.HTTPError:
            time.sleep(0.25)
    proc.terminate()
    raise SystemExit("uvicorn 未就绪")


def main() -> int:
    token = os.environ.get("MINI_TOKEN") or MINI_TOKEN
    contracts = load_contracts()
    backend = backend_enum_registry()
    proc, url = start_server()
    transcript: list[str] = []
    rows: list[tuple[str, str, str, int, str, str]] = []
    try:
        with httpx.Client(base_url=url, timeout=10.0, trust_env=False,
                          headers={"X-Mini-Token": token}) as client:
            started = datetime.now(CST)
            for page in PAGE_ORDER:
                contract = contracts[page]
                endpoint = contract["x-endpoint"]
                path = endpoint["path"]
                for name, value in (endpoint.get("path_params") or {}).items():
                    path = path.replace("{" + name + "}", value)
                query = dict(endpoint.get("query") or {})
                begin = time.perf_counter()
                response = client.get(path, params=query)
                elapsed = (time.perf_counter() - begin) * 1000
                body = response.json()
                errors = validate_payload(contract, body["data"]) if response.status_code == 200 else ["HTTP " + str(response.status_code)]
                submit_note = ""
                if contract.get("x-submit"):
                    submit = contract["x-submit"]["endpoint"]
                    created = client.post(submit["path"], json={"title": "运行报告 · 虚构需求", "budget_fen": 100000})
                    submit_errors = validate_payload(contract, {"@submit": created.json()["data"]})
                    errors.extend(submit_errors)
                    submit_note = f"{submit['method']} {submit['path']} → {created.status_code}"
                rows.append((
                    page,
                    f"{response.status_code}",
                    f"{len(response.content)} B",
                    round(elapsed, 1),
                    "通过" if not errors else "失败",
                    "; ".join(errors)[:160] + (submit_note and f"（{submit_note}）" or "") if errors else (submit_note or "—"),
                ))
                transcript.append(f"### {page} → GET {path}{'?' + '&'.join(f'{k}={v}' for k, v in query.items()) if query else ''}")
                transcript.append(f"HTTP {response.status_code} · {len(response.content)} bytes · {elapsed:.1f} ms")
                transcript.append(json.dumps(body, ensure_ascii=False, indent=2)[:1200])
                if contract.get("x-submit"):
                    transcript.append(f"-- POST {contract['x-submit']['endpoint']['path']}")
                    transcript.append(json.dumps(created.json(), ensure_ascii=False, indent=2)[:600])
                transcript.append("")
            finished = datetime.now(CST)

        # 枚举漂移演练：把后端 signup_state 删掉一个值，看报告怎么点名
        broken = dict(backend)
        broken["SIGNUP_STATES"] = tuple(v for v in backend["SIGNUP_STATES"] if v != "cancelled")
        drift = enum_drift(contracts, broken, "SIGNUP_STATES")

        lines = ["# 运行报告 · 小程序消费方契约校验（#2831）", ""]
        lines.append(f"- 运行时间：{started.isoformat(timespec='seconds')} → {finished.isoformat(timespec='seconds')}")
        lines.append(f"- 被测服务：{url}（本机 uvicorn + 接口桩内存数据）")
        lines.append(f"- 契约数：{len(contracts)}；校验方式：JSON Schema 2020-12（jsonschema Draft202012Validator）")
        lines.append(f"- 结论：{'全部通过' if all(r[4] == '通过' for r in rows) else '存在失败'}")
        lines.append("")
        lines.append("| 页面 | HTTP | 响应大小 | 耗时 | 契约校验 | 备注 |")
        lines.append("| --- | --- | --- | --- | --- | --- |")
        for page, status, size, elapsed, result, note in rows:
            lines.append(f"| `{page}` | {status} | {size} | {elapsed} ms | {result} | {note} |")
        lines.append("")
        lines.append("## 枚举漂移演练（验收 2）")
        lines.append("")
        lines.append("假设后端把 `signup_state` 的 `cancelled` 删掉：")
        lines.append("")
        lines.append(f"- 契约里仍有、后端已删：`{drift['removed_from_backend']}`")
        lines.append(f"- 受影响的页面：`{', '.join(drift['pages'])}`")
        lines.append("- `pytest` 侧由 `tests/test_enum_drift.py::test_backend_removing_cancelled_fails_and_names_pages` 断言失败并点名同一批页面。")
        lines.append("- `signup_state` 的 6 个值逐个删除由 `test_each_signup_state_removal_is_detected` 参数化覆盖；每个枚举注册表也各删一值验证。")
        lines.append("")
        lines.append("## 复跑")
        lines.append("")
        lines.append("```bash")
        lines.append("python -m pip install -r requirements.txt")
        lines.append("python -m pytest                 # 末行给出 passed 汇总")
        lines.append("python tools/run_contract_report.py   # 重新生成本报告")
        lines.append("python tools/render_field_map.py      # 重新生成对照表")
        lines.append("```")
        report = "\n".join(lines) + "\n"
        (ROOT / "docs").mkdir(exist_ok=True)
        (ROOT / "docs" / "run-report.md").write_text(report, encoding="utf-8", newline="\n")
        evidence = ROOT / "evidence"
        evidence.mkdir(exist_ok=True)
        (evidence / "http-demo.txt").write_text("\n".join(transcript) + "\n", encoding="utf-8", newline="\n")
        print(f"pages checked: {len(rows)}, all_passed: {all(r[4] == '通过' for r in rows)}")
        for page, status, _size, _elapsed, result, note in rows:
            print(f"  {page:<26} {status} {result} {note}")
        return 0 if all(r[4] == "通过" for r in rows) else 1
    finally:
        if proc is not None:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()


if __name__ == "__main__":
    raise SystemExit(main())
