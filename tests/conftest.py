"""pytest 夹具：对测试环境逐个请求 /api/mini/* 接口。

测试环境两种来源：
- 设 `MINI_BASE_URL` / `MINI_TOKEN`：直接打客户/联调环境（真实 HTTP，不改用例）；
- 未设：在 127.0.0.1 随机空闲端口起本仓库的接口桩 uvicorn（S3-MINI 未交付时的等价环境），
  跑完即关，不留后台进程。
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.mini.routes import MINI_TOKEN  # noqa: E402

EXTERNAL_BASE_URL = (os.environ.get("MINI_BASE_URL") or "").rstrip("/")
EXTERNAL_TOKEN = os.environ.get("MINI_TOKEN") or MINI_TOKEN
STARTUP_TIMEOUT = 40.0


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _spawn_local_stub() -> tuple[subprocess.Popen, str]:
    port = free_port()
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--log-level",
            "warning",
        ],
        cwd=str(ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    return proc, f"http://127.0.0.1:{port}"


def _wait_ready(url: str, proc: subprocess.Popen | None) -> None:
    deadline = time.time() + STARTUP_TIMEOUT
    while time.time() < deadline:
        if proc is not None and proc.poll() is not None:
            output = proc.stdout.read() if proc.stdout else ""
            raise RuntimeError(f"uvicorn 提前退出：\n{output}")
        try:
            with httpx.Client(base_url=url, timeout=2.0, trust_env=False) as probe:
                if probe.get("/api/mini/healthz").status_code == 200:
                    return
        except httpx.HTTPError:
            time.sleep(0.25)
    if proc is not None:
        proc.terminate()
    raise RuntimeError(f"测试环境 {url} 未在 {STARTUP_TIMEOUT}s 内就绪（/api/mini/healthz）")


@pytest.fixture(scope="session")
def base_url():
    if EXTERNAL_BASE_URL:
        _wait_ready(EXTERNAL_BASE_URL, None)
        yield EXTERNAL_BASE_URL
        return
    proc, url = _spawn_local_stub()
    _wait_ready(url, proc)
    try:
        yield url
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()


@pytest.fixture(scope="session")
def client(base_url):
    with httpx.Client(
        base_url=base_url,
        timeout=10.0,
        trust_env=False,  # 本机回环不经过系统代理
        headers={"X-Mini-Token": EXTERNAL_TOKEN},
    ) as http:
        yield http


@pytest.fixture(scope="session")
def contracts() -> dict:
    from tools.contract_audit import load_contracts

    return load_contracts()


@pytest.fixture(scope="session")
def page_bindings() -> list[dict]:
    from tools.contract_audit import parse_page_bindings

    return parse_page_bindings()


def endpoint_request(contract: dict) -> tuple[str, dict]:
    """把契约 x-endpoint 变成可请求的 (path, query)。"""
    endpoint = contract["x-endpoint"]
    path = endpoint["path"]
    for name, value in (endpoint.get("path_params") or {}).items():
        path = path.replace("{" + name + "}", value)
    return path, dict(endpoint.get("query") or {})


def fetch_payload(client: httpx.Client, contract: dict) -> tuple[httpx.Response, dict]:
    path, query = endpoint_request(contract)
    response = client.get(path, params=query)
    if contract.get("x-submit") and response.status_code == 200:
        submit = contract["x-submit"]["endpoint"]
        created = client.post(submit["path"], json={"title": "契约用例提交 · 虚构需求", "budget_fen": 100000})
        body = response.json()
        if created.status_code == 201:
            body["@submit"] = created.json().get("data")
        return response, body
    return response, response.json() if response.content else {}
