"""消费方一致性：契约 required / enum 必须与小程序代码、后端注册表一致。

这里校验的是「静态可核对」的部分；真实响应由 test_page_contracts.py 校验。
"""

from __future__ import annotations

import copy

import pytest

from tools.contract_audit import (
    PAGE_ORDER,
    audit_bindings,
    audit_report,
    audit_usage,
    backend_enum_registry,
    load_contracts,
    parse_page_bindings,
    parse_ts_types,
)


@pytest.fixture(scope="module")
def contracts():
    return load_contracts()


def test_consumer_audit_is_clean(contracts):
    report = audit_report(contracts, backend_enum_registry())
    assert report["errors"] == [], "\n".join(report["errors"])
    assert report["ok"] is True


def test_every_page_has_a_binding_and_a_contract(contracts):
    pages = parse_page_bindings()
    assert [p["page"] for p in pages] == PAGE_ORDER
    for page in pages:
        assert page["contract"] in contracts
        assert len(page["bindings"]) >= 1
        root = [b for b in page["bindings"] if b["pointer"] == ""]
        assert root, f"{page['page']} 缺响应根类型绑定"


def test_required_fields_equal_ts_non_optional_fields(contracts):
    """验收 3：契约必需字段 = 消费方非可选字段（逐页逐对象）。"""
    interfaces, unions = parse_ts_types()
    pages = parse_page_bindings()
    assert audit_bindings(contracts, pages, interfaces) == []

    from tools.contract_audit import recursive_required_paths, resolve_pointer, ts_required_paths

    pairs = 0
    for page in pages:
        contract = contracts[page["contract"]]
        for binding in page["bindings"]:
            node = resolve_pointer(contract, binding["pointer"])
            ts_required = ts_required_paths(binding["type"], interfaces)
            contract_required = recursive_required_paths(node)
            assert ts_required == contract_required, (
                f"{page['page']}/{binding['type']}: 消费方 {sorted(ts_required)} vs 契约 {sorted(contract_required)}"
            )
            pairs += 1
    assert pairs >= 40, f"只核对了 {pairs} 个对象绑定"


def test_unused_required_field_is_rejected(contracts):
    """反面验证：契约多出一个必需字段（代码没用到）必须报错。"""
    interfaces, unions = parse_ts_types()
    pages = parse_page_bindings()
    broken = copy.deepcopy(contracts)
    contract = broken["profile-me"]
    contract["properties"]["ghost_field"] = {"type": "string"}
    contract["required"] = contract["required"] + ["ghost_field"]

    usage_errors = audit_usage(broken, pages, interfaces)
    assert any("ghost_field" in e and "profile-me" in e for e in usage_errors), usage_errors


def test_field_renamed_in_contract_is_rejected(contracts):
    """反面验证：契约把 nickname 改名，消费方与契约不再一一对应。"""
    interfaces, unions = parse_ts_types()
    pages = parse_page_bindings()
    broken = copy.deepcopy(contracts)
    contract = broken["profile-me"]
    contract["properties"]["nick_name"] = contract["properties"].pop("nickname")
    contract["required"] = [("nick_name" if r == "nickname" else r) for r in contract["required"]]

    errors = audit_bindings(broken, pages, interfaces)
    assert any("nickname" in e or "nick_name" in e for e in errors), errors


def test_ts_optional_field_must_be_optional_in_contract(contracts):
    """反面验证：契约把可选字段标成必需 → 消费方未按必需使用，必须报错。"""
    interfaces, unions = parse_ts_types()
    pages = parse_page_bindings()
    broken = copy.deepcopy(contracts)
    contract = broken["profile-me"]
    contract["required"] = contract["required"] + ["avatar_url"]

    errors = audit_bindings(broken, pages, interfaces)
    assert any("avatar_url" in e for e in errors), errors


def test_enum_must_match_consumer_union_type(contracts):
    """反面验证：契约枚举少一个值，与 TS 字面量联合类型不一致。"""
    from tools.contract_audit import audit_enums

    interfaces, unions = parse_ts_types()
    broken = copy.deepcopy(contracts)
    contract = broken["activity-detail"]
    contract["properties"]["signup_state"]["enum"] = [
        v for v in contract["properties"]["signup_state"]["enum"] if v != "waitlisted"
    ]
    errors = audit_enums(broken, interfaces, unions, backend_enum_registry())
    assert any("waitlisted" in e for e in errors), errors
