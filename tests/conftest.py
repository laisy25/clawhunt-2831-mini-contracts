"""pytest 夹具：起真实 uvicorn（回环），用真 HTTP 打 12 个 /api/mini/* 接口。

本机验证口径：真实 HTTP + JSON Schema 校验；被测服务用内存接口桩，
S3-MINI/S2-IAM 交付后替换数据层即可，契约与用例不变。
"""

from __future__ import annotations

import json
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

BASE = "http://127.0.0.1:{port}"
STARTUP_TIMEOUT = 40.0


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture(scope="session")
def base_url():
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
    url = BASE.format(port=port)
    deadline = time.time() + STARTUP_TIMEOUT
    ready = False
    while time.time() < deadline:
        if proc.poll() is not None:
            output = proc.stdout.read() if proc.stdout else ""
            raise RuntimeError(f"uvicorn 提前退出：\n{output}")
        try:
            with httpx.Client(base_url=url, timeout=2.0, trust_env=False) as probe:
                response = probe.get("/api/mini/healthz")
            if response.status_code == 200:
                ready = True
                break
        except httpx.HTTPError:
            time.sleep(0.25)
    if not ready:
        proc.terminate()
        raise RuntimeError("uvicorn 未在超时内就绪")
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
        trust_env=False,
        headers={"X-Mini-Token": MINI_TOKEN},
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
        response._contract_submit = created  # type: ignore[attr-defined]
        return response, body
    return response, response.json() if response.content else {}
