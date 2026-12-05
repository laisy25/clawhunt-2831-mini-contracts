"""12 个页面消费方契约的逐页校验（真实 HTTP + JSON Schema 2020-12）。"""

from __future__ import annotations

import json

import pytest

from tools.contract_audit import (
    PAGE_ORDER,
    enum_pages,
    load_contracts,
    validate_payload,
)

from .conftest import fetch_payload

PAGE_TITLES = {
    "home": "首页",
    "activity-list": "活动列表",
    "activity-detail": "活动详情",
    "activity-signup-result": "报名结果",
    "demand-square": "需求广场",
    "demand-detail": "需求详情",
    "demand-publish": "发布需求",
    "profile-verify": "认证",
    "profile-me": "我的",
    "my-demands": "我的需求",
    "my-signups": "我的报名",
    "butler-chat": "管家对话",
}


@pytest.fixture(scope="module")
def all_contracts():
    return load_contracts()


def test_contract_files_cover_12_pages(all_contracts):
    assert len(all_contracts) == 12
    assert sorted(all_contracts) == sorted(PAGE_ORDER)
    assert sorted(c["x-page"] for c in all_contracts.values()) == sorted(PAGE_ORDER)


@pytest.mark.parametrize("page", PAGE_ORDER)
def test_contract_metadata(page, all_contracts):
    contract = all_contracts[page]
    assert contract["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert contract["x-page"] == page
    assert contract["x-page-title"] == PAGE_TITLES[page]
    assert contract["x-page-route"] == f"pages/{page}/index"
    assert contract["x-endpoint"]["method"] == "GET"
    assert contract["x-endpoint"]["path"].startswith("/api/mini/")
    assert contract["x-envelope"] == {"required": ["code", "message", "data"], "ok_code": 0}
    assert contract["type"] == "object"
    assert contract["required"], f"{page} 契约没有必需字段"
    assert contract["properties"], f"{page} 契约没有字段定义"
    for name in contract["required"]:
        assert name in contract["properties"], f"{page}.{name} 在 required 里但未定义类型"


@pytest.mark.parametrize("page", PAGE_ORDER)
def test_page_response_matches_contract(page, client, all_contracts):
    contract = all_contracts[page]
    response, body = fetch_payload(client, contract)
    assert response.status_code == 200, f"{page} 请求失败：{response.status_code} {response.text[:200]}"
    envelope = contract["x-envelope"]
    for key in envelope["required"]:
        assert key in body, f"{page} 响应缺信封字段 {key}"
    assert body["code"] == envelope["ok_code"], f"{page} 信封 code={body['code']}"
    assert isinstance(body["message"], str)
    errors = validate_payload(contract, body["data"])
    assert errors == [], "\n".join(errors)


@pytest.mark.parametrize("page", PAGE_ORDER)
def test_page_contract_rejects_wrong_type_or_missing_field(page, client, all_contracts):
    """契约不是空壳：改一个字段类型、删一个必需字段都必须失败。"""
    contract = all_contracts[page]
    _, body = fetch_payload(client, contract)
    payload = json.loads(json.dumps(body["data"]))
    assert validate_payload(contract, payload) == []

    first_required = contract["required"][0]
    broken_missing = json.loads(json.dumps(payload))
    broken_missing.pop(first_required, None)
    assert validate_payload(contract, broken_missing), f"{page} 删掉必需字段 {first_required} 竟然通过"

    broken_type = json.loads(json.dumps(payload))
    if isinstance(payload.get(first_required), str):
        broken_type[first_required] = 2831
    elif isinstance(payload.get(first_required), (int, float)):
        broken_type[first_required] = "2831"
    elif isinstance(payload.get(first_required), list):
        broken_type[first_required] = {"not": "array"}
    else:
        broken_type[first_required] = ["not", "an", "object"]
    assert validate_payload(contract, broken_type), f"{page} 必需字段 {first_required} 类型变化竟然通过"


def test_signup_state_enum_is_pinned_to_six_values(client, all_contracts):
    """活动详情 / 报名结果 / 我的报名 都声明 signup_state 的 6 个枚举值。"""
    expected = {"pending_review", "confirmed", "waitlisted", "checked_in", "cancelled", "rejected"}
    for page in enum_pages(all_contracts, "SIGNUP_STATES"):
        contract = all_contracts[page]
        values = []
        for pointer, registry in (contract["x-enum-source"] or {}).items():
            if registry != "SIGNUP_STATES":
                continue
            from tools.contract_audit import enum_nodes

            values.extend(enum_nodes(contract, pointer).get("enum") or [])
        assert set(values) == expected, f"{page} 的 signup_state 枚举不完整：{sorted(values)}"
    assert set(enum_pages(all_contracts, "SIGNUP_STATES")) >= {"activity-detail", "my-signups", "activity-signup-result"}


def test_live_responses_cover_all_six_signup_states(client):
    """用例跑的是测试环境真实响应：6 个状态都能被观察到，删一个就会被发现。"""
    observed = set()
    detail = client.get("/api/mini/activities/a1f3c8d2-6b47-4e95-8c01-2d9e7a5b4c33").json()["data"]
    observed.add(detail["signup_state"])
    list_body = client.get("/api/mini/activities", params={"page_size": 10}).json()["data"]
    observed |= {item["signup_state"] for item in list_body["items"]}
    signups = client.get("/api/mini/me/signups", params={"page_size": 50}).json()["data"]
    observed |= {item["signup_state"] for item in signups["items"]}
    assert observed == {
        "pending_review",
        "confirmed",
        "waitlisted",
        "checked_in",
        "cancelled",
        "rejected",
    }, f"测试数据未覆盖全部 signup_state：{sorted(observed)}"


def test_submit_result_contract(client, all_contracts):
    contract = all_contracts["demand-publish"]
    submit = contract["x-submit"]

    ok = client.post(submit["endpoint"]["path"], json={"title": "虚构需求 · 契约用例", "budget_fen": 9900})
    assert ok.status_code == 201
    body = ok.json()
    assert body["code"] == 0
    errors = validate_payload(contract, {"@submit": body["data"]})
    assert errors == [], "\n".join(errors)

    missing_title = client.post(submit["endpoint"]["path"], json={"budget_fen": 9900})
    assert missing_title.status_code == 422
    bad_budget = client.post(submit["endpoint"]["path"], json={"title": "虚构需求", "budget_fen": -1})
    assert bad_budget.status_code == 422


def test_unknown_ids_return_404(client):
    assert client.get("/api/mini/activities/00000000-0000-4000-8000-000000000000").status_code == 404
    assert client.get("/api/mini/demands/00000000-0000-4000-8000-000000000000").status_code == 404
    assert client.get(
        "/api/mini/activities/a1f3c8d2-6b47-4e95-8c01-2d9e7a5b4c33/signup-result",
        params={"signup_id": "00000000-0000-4000-8000-000000000000"},
    ).status_code == 404


def test_contract_requires_login_token(base_url):
    """契约的消费前提：无登录态不得返回 data（信封字段不可省略）。"""
    import httpx

    with httpx.Client(base_url=base_url, timeout=10.0, trust_env=False) as anonymous:
        response = anonymous.get("/api/mini/home")
    assert response.status_code == 401
    assert "data" not in response.json()
