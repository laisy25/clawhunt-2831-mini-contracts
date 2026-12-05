"""枚举漂移检测：后端删掉一个枚举值时，用例必须失败并指出受影响页面。

覆盖两条检出路径：
① 契约与后端注册表漂移（静态，x-enum-source 指向注册表名）；
② 真实响应里出现了契约未声明的枚举值（运行期，jsonschema enum 拦截）。
"""

from __future__ import annotations

import copy
import json

import pytest

from tools.contract_audit import (
    audit_enums,
    backend_enum_registry,
    enum_drift,
    enum_pages,
    load_contracts,
    parse_ts_types,
    validate_payload,
)

from .conftest import fetch_payload

SIGNUP_STATE_PAGES = {
    "activity-list",
    "activity-detail",
    "activity-signup-result",
    "my-signups",
}


@pytest.fixture(scope="module")
def contracts():
    return load_contracts()


@pytest.fixture(scope="module")
def backend():
    return dict(backend_enum_registry())


def audit_with(contracts, backend):
    interfaces, unions = parse_ts_types()
    return audit_enums(contracts, interfaces, unions, backend)


def test_signup_state_registry_reaches_the_three_pages(contracts):
    assert set(enum_pages(contracts, "SIGNUP_STATES")) == SIGNUP_STATE_PAGES


def test_backend_removing_cancelled_fails_and_names_pages(contracts, backend):
    """验收 2 的正面演示：删掉 cancelled 后审计失败，并逐页点名。"""
    broken = dict(backend)
    broken["SIGNUP_STATES"] = tuple(v for v in backend["SIGNUP_STATES"] if v != "cancelled")

    errors = audit_with(contracts, broken)
    text = "\n".join(errors)
    assert errors, "后端删掉 cancelled 后审计竟然全绿"
    assert "cancelled" in text
    for page in SIGNUP_STATE_PAGES:
        assert page in text, f"{page} 出现在受影响页面里，但失败信息没点名"

    drift = enum_drift(contracts, broken, "SIGNUP_STATES")
    assert drift["removed_from_backend"] == ["cancelled"]
    assert drift["added_in_backend"] == []
    assert set(drift["pages"]) == SIGNUP_STATE_PAGES


@pytest.mark.parametrize("removed", [
    "pending_review",
    "confirmed",
    "waitlisted",
    "checked_in",
    "cancelled",
    "rejected",
])
def test_each_signup_state_removal_is_detected(removed, contracts, backend):
    """signup_state 的 6 个枚举值逐个删除，都必须失败并点名同一批页面。"""
    broken = dict(backend)
    broken["SIGNUP_STATES"] = tuple(v for v in backend["SIGNUP_STATES"] if v != removed)
    errors = audit_with(contracts, broken)
    text = "\n".join(errors)
    assert errors, f"删掉 {removed} 后未被检出"
    assert removed in text
    for page in SIGNUP_STATE_PAGES:
        assert page in text, f"删掉 {removed} 后失败信息未点名 {page}"
    drift = enum_drift(contracts, broken, "SIGNUP_STATES")
    assert drift["removed_from_backend"] == [removed]
    assert set(drift["pages"]) == SIGNUP_STATE_PAGES


def test_every_enum_registry_drift_is_detected(contracts, backend):
    """每个枚举注册表都删一个值，都必须报错并点名页面。"""
    checked = 0
    for name, values in sorted(backend.items()):
        pages = enum_pages(contracts, name)
        if not pages:
            continue
        checked += 1
        broken = dict(backend)
        broken[name] = tuple(v for v in values if v != values[-1])
        errors = audit_with(contracts, broken)
        text = "\n".join(errors)
        assert errors, f"{name} 删掉 {values[-1]} 后未检出"
        assert any(page in text for page in pages), f"{name} 漂移未点名页面"
    assert checked >= 8, f"只核对了 {checked} 个注册表"


def test_adding_a_backend_enum_value_also_fails(contracts, backend):
    extra = dict(backend)
    extra["SIGNUP_STATES"] = tuple(backend["SIGNUP_STATES"]) + ("archived",)
    errors = audit_with(contracts, extra)
    text = "\n".join(errors)
    assert errors
    assert "archived" in text
    assert "activity-detail" in text


def test_runtime_response_with_undeclared_enum_value_fails(client, contracts):
    """后端多出一个契约没声明的值：真实响应被 enum 拦截，且报页面名。"""
    contract = copy.deepcopy(contracts["activity-detail"])
    _drop_enum_value(contract, "signup_state", "cancelled")
    _, body = fetch_payload(client, contracts["activity-detail"])
    payload = body["data"]

    # 用测试环境里真实存在的 cancelled 报名状态
    signup = client.get(
        "/api/mini/activities/c3f5e0d4-8d69-4ab7-0e23-4f1a9c7d6e55/signup-result",
        params={"signup_id": "9b6f1a85-2e43-4d57-f0c6-1a5e3b8c0d64"},
    ).json()["data"]
    assert signup["signup_state"] == "cancelled"

    payload["signup_state"] = signup["signup_state"]
    errors = validate_payload(contract, payload)
    text = "\n".join(errors)
    assert errors, "响应出现契约外枚举值却通过校验"
    assert "activity-detail" in text
    assert "cancelled" in text


def test_runtime_response_with_unknown_enum_value_fails(client, contracts):
    contract = copy.deepcopy(contracts["my-signups"])
    _, body = fetch_payload(client, contracts["my-signups"])
    payload = json.loads(json.dumps(body["data"]))
    assert payload["items"]
    payload["items"][0]["signup_state"] = "archived"
    errors = validate_payload(contract, payload)
    assert errors
    assert any("archived" in e for e in errors)


def test_missing_required_field_reports_page_and_field(client, contracts):
    contract = contracts["butler-chat"]
    _, body = fetch_payload(client, contract)
    payload = json.loads(json.dumps(body["data"]))
    payload.pop("conversation_id")
    errors = validate_payload(contract, payload)
    assert errors
    assert any("butler-chat" in e and "conversation_id" in e for e in errors)


def test_type_change_reports_page_and_field(client, contracts):
    contract = contracts["activity-detail"]
    _, body = fetch_payload(client, contract)
    payload = json.loads(json.dumps(body["data"]))
    payload["capacity"] = str(payload["capacity"])
    errors = validate_payload(contract, payload)
    assert errors
    assert any("capacity" in e for e in errors)


def test_nested_field_type_change_is_caught(client, contracts):
    contract = contracts["activity-detail"]
    _, body = fetch_payload(client, contract)
    payload = json.loads(json.dumps(body["data"]))
    payload["venue"]["name"] = 2831
    errors = validate_payload(contract, payload)
    assert errors
    assert any("venue" in e for e in errors)


def _drop_enum_value(contract: dict, field: str, value: str) -> None:
    """把契约里某字段 enum 的一个值删掉（模拟契约落后于后端）。"""
    def walk(node):
        if not isinstance(node, dict):
            return
        if node.get("type") == "array":
            walk(node.get("items"))
            return
        for name, child in (node.get("properties") or {}).items():
            if name == field and isinstance(child, dict) and child.get("enum"):
                child["enum"] = [v for v in child["enum"] if v != value]
            walk(child)

    walk({"properties": contract["properties"], "required": contract["required"]})
