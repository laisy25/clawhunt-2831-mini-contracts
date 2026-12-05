"""生成 contracts/mini/*.json（页面消费方契约，JSON Schema 2020-12）。

契约由页面模型生成后冻结入库；与小程序源码、后端实现的同步由
tools/extract_usage.py 与 tests/ 校验，生成器本身不参与校验结论。
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "contracts" / "mini"
BASE_ID = "https://contracts.example.test/mini"


def obj(required, props, note=None):
    node = {
        "type": "object",
        "additionalProperties": True,
        "required": required,
        "properties": props,
    }
    if note:
        node["description"] = note
    return node


def arr(item, note=None):
    node = {"type": "array", "items": item}
    if note:
        node["description"] = note
    return node


def enum(registry):
    return {"$enumFrom": registry}


def nullable(kind):
    return {"nullable": kind}


PAGES = [
    {
        "page": "home",
        "route": "pages/home/index",
        "title": "首页",
        "endpoints": [{"method": "GET", "path": "/api/mini/home"}],
        "schema": obj(
            ["greeting", "banners", "quick_entries", "stats", "notices"],
            {
                "greeting": {"type": "string"},
                "banners": arr(obj(
                    ["id", "title", "image_url", "target_type", "target_id"],
                    {
                        "id": {"type": "string"},
                        "title": {"type": "string"},
                        "image_url": {"type": "string", "format": "uri"},
                        "target_type": enum("BANNER_TARGET_TYPES"),
                        "target_id": {"type": "string"},
                    },
                )),
                "quick_entries": arr(obj(
                    ["key", "title", "icon_url", "enabled"],
                    {
                        "key": enum("QUICK_ENTRY_KEYS"),
                        "title": {"type": "string"},
                        "icon_url": {"type": "string", "format": "uri"},
                        "enabled": {"type": "boolean"},
                    },
                )),
                "stats": obj(
                    ["upcoming_activity_count", "unread_message_count", "pending_demand_count"],
                    {
                        "upcoming_activity_count": {"type": "integer", "minimum": 0},
                        "unread_message_count": {"type": "integer", "minimum": 0},
                        "pending_demand_count": {"type": "integer", "minimum": 0},
                    },
                ),
                "notices": arr(obj(
                    ["id", "title", "published_at", "pinned"],
                    {
                        "id": {"type": "string"},
                        "title": {"type": "string"},
                        "published_at": {"type": "string", "format": "date-time"},
                        "pinned": {"type": "boolean"},
                    },
                )),
                "upcoming_activities": arr(obj(
                    ["id", "title", "starts_at", "venue_name", "remaining_seats"],
                    {
                        "id": {"type": "string"},
                        "title": {"type": "string"},
                        "starts_at": {"type": "string", "format": "date-time"},
                        "venue_name": {"type": "string"},
                        "remaining_seats": {"type": "integer", "minimum": 0},
                    },
                )),
            },
        ),
    },
    {
        "page": "activity-list",
        "route": "pages/activity-list/index",
        "title": "活动列表",
        "endpoints": [{"method": "GET", "path": "/api/mini/activities", "query": {"page": 1, "page_size": 10, "status": "all"}}],
        "schema": obj(
            ["items", "page", "page_size", "total", "has_more", "status_options"],
            {
                "items": arr(obj(
                    ["id", "title", "starts_at", "ends_at", "status", "signup_state", "venue_name", "remaining_seats", "fee_fen"],
                    {
                        "id": {"type": "string"},
                        "title": {"type": "string"},
                        "cover_url": {"type": "string", "format": "uri"},
                        "starts_at": {"type": "string", "format": "date-time"},
                        "ends_at": {"type": "string", "format": "date-time"},
                        "status": enum("ACTIVITY_STATUSES"),
                        "signup_state": enum("SIGNUP_STATES"),
                        "venue_name": {"type": "string"},
                        "remaining_seats": {"type": "integer", "minimum": 0},
                        "fee_fen": {"type": "integer", "minimum": 0},
                        "tags": arr({"type": "string"}),
                    },
                )),
                "page": {"type": "integer", "minimum": 1},
                "page_size": {"type": "integer", "minimum": 1, "maximum": 50},
                "total": {"type": "integer", "minimum": 0},
                "has_more": {"type": "boolean"},
                "status_options": arr(obj(
                    ["value", "label"],
                    {
                        "value": {"type": "string"},
                        "label": {"type": "string"},
                    },
                )),
            },
        ),
    },
    {
        "page": "activity-detail",
        "route": "pages/activity-detail/index",
        "title": "活动详情",
        "endpoints": [{"method": "GET", "path": "/api/mini/activities/{activity_id}", "path_params": {"activity_id": "a1f3c8d2-6b47-4e95-8c01-2d9e7a5b4c33"}}],
        "schema": obj(
            ["id", "title", "starts_at", "ends_at", "signup_deadline", "signup_state", "status",
             "capacity", "remaining_seats", "fee_fen", "venue", "organizer", "tags", "can_signup"],
            {
                "id": {"type": "string"},
                "title": {"type": "string"},
                "summary": {"type": "string"},
                "cover_url": {"type": "string", "format": "uri"},
                "status": enum("ACTIVITY_STATUSES"),
                "starts_at": {"type": "string", "format": "date-time"},
                "ends_at": {"type": "string", "format": "date-time"},
                "signup_deadline": {"type": "string", "format": "date-time"},
                "signup_state": enum("SIGNUP_STATES"),
                "capacity": {"type": "integer", "minimum": 0},
                "remaining_seats": {"type": "integer", "minimum": 0},
                "fee_fen": {"type": "integer", "minimum": 0},
                "venue": obj(
                    ["name", "address"],
                    {
                        "name": {"type": "string"},
                        "address": {"type": "string"},
                        "lat": {"type": "number"},
                        "lng": {"type": "number"},
                    },
                ),
                "organizer": obj(
                    ["name"],
                    {
                        "name": {"type": "string"},
                        "avatar_url": {"type": "string", "format": "uri"},
                    },
                ),
                "tags": arr({"type": "string"}),
                "agenda": arr(obj(
                    ["at", "title"],
                    {"at": {"type": "string"}, "title": {"type": "string"}},
                )),
                "contact": obj(
                    ["staff_name", "qr_url"],
                    {
                        "staff_name": {"type": "string"},
                        "qr_url": {"type": "string", "format": "uri"},
                    },
                ),
                "can_signup": {"type": "boolean"},
                "requirements": arr({"type": "string"}),
            },
        ),
    },
    {
        "page": "activity-signup-result",
        "route": "pages/activity-signup-result/index",
        "title": "报名结果",
        "endpoints": [{
            "method": "GET",
            "path": "/api/mini/activities/{activity_id}/signup-result",
            "path_params": {"activity_id": "a1f3c8d2-6b47-4e95-8c01-2d9e7a5b4c33"},
            "query": {"signup_id": "5d2b7c41-8a09-4f13-b6e2-7c1a9d4e6f20"},
        }],
        "schema": obj(
            ["signup_id", "activity_id", "activity_title", "signup_state", "signup_state_label",
             "queue_position", "checked_in_at", "notice", "actions"],
            {
                "signup_id": {"type": "string"},
                "activity_id": {"type": "string"},
                "activity_title": {"type": "string"},
                "signup_state": enum("SIGNUP_STATES"),
                "signup_state_label": {"type": "string"},
                "queue_position": {"type": "integer", "minimum": 0},
                "checked_in_at": nullable({"type": "string", "format": "date-time"}),
                "notice": {"type": "string"},
                "actions": arr(obj(
                    ["key", "label", "enabled"],
                    {
                        "key": {"type": "string"},
                        "label": {"type": "string"},
                        "enabled": {"type": "boolean"},
                    },
                )),
            },
        ),
    },
    {
        "page": "demand-square",
        "route": "pages/demand-square/index",
        "title": "需求广场",
        "endpoints": [{"method": "GET", "path": "/api/mini/demands", "query": {"page": 1, "page_size": 10}}],
        "schema": obj(
            ["items", "page", "page_size", "total", "has_more", "categories"],
            {
                "items": arr(obj(
                    ["id", "title", "summary", "budget_fen", "status", "publisher_name", "quote_count"],
                    {
                        "id": {"type": "string"},
                        "title": {"type": "string"},
                        "summary": {"type": "string"},
                        "budget_fen": {"type": "integer", "minimum": 0},
                        "status": enum("DEMAND_STATUSES"),
                        "publisher_name": {"type": "string"},
                        "city": {"type": "string"},
                        "tags": arr({"type": "string"}),
                        "published_at": {"type": "string", "format": "date-time"},
                        "quote_count": {"type": "integer", "minimum": 0},
                    },
                )),
                "page": {"type": "integer", "minimum": 1},
                "page_size": {"type": "integer", "minimum": 1, "maximum": 50},
                "total": {"type": "integer", "minimum": 0},
                "has_more": {"type": "boolean"},
                "categories": arr(obj(
                    ["key", "label"],
                    {
                        "key": {"type": "string"},
                        "label": {"type": "string"},
                        "enabled": {"type": "boolean"},
                    },
                )),
            },
        ),
    },
    {
        "page": "demand-detail",
        "route": "pages/demand-detail/index",
        "title": "需求详情",
        "endpoints": [{"method": "GET", "path": "/api/mini/demands/{demand_id}", "path_params": {"demand_id": "d1a2b3c4-5d6e-4f70-8a91-b2c3d4e5f601"}}],
        "schema": obj(
            ["id", "title", "summary", "budget_fen", "budget_range", "status", "visibility",
             "publisher", "tags", "published_at", "deadline_at", "contact_visible", "quote_count", "my_quote_state"],
            {
                "id": {"type": "string"},
                "title": {"type": "string"},
                "summary": {"type": "string"},
                "budget_fen": {"type": "integer", "minimum": 0},
                "budget_range": obj(
                    ["min_fen", "max_fen"],
                    {
                        "min_fen": {"type": "integer", "minimum": 0},
                        "max_fen": {"type": "integer", "minimum": 0},
                    },
                ),
                "status": enum("DEMAND_STATUSES"),
                "visibility": enum("DEMAND_VISIBILITIES"),
                "publisher": obj(
                    ["name", "company", "verified"],
                    {
                        "name": {"type": "string"},
                        "company": {"type": "string"},
                        "verified": {"type": "boolean"},
                    },
                ),
                "tags": arr({"type": "string"}),
                "published_at": {"type": "string", "format": "date-time"},
                "deadline_at": {"type": "string", "format": "date-time"},
                "contact_visible": {"type": "boolean"},
                "quote_count": {"type": "integer", "minimum": 0},
                "my_quote_state": enum("MY_QUOTE_STATES"),
                "attachments": arr(obj(
                    ["name", "url"],
                    {
                        "name": {"type": "string"},
                        "url": {"type": "string", "format": "uri"},
                        "size_kb": {"type": "integer", "minimum": 0},
                    },
                )),
            },
        ),
    },
    {
        "page": "demand-publish",
        "route": "pages/demand-publish/index",
        "title": "发布需求",
        "endpoints": [{"method": "GET", "path": "/api/mini/demands/form-options"}],
        "schema": obj(
            ["categories", "budget_ranges", "deadline_max_days", "fields"],
            {
                "categories": arr(obj(
                    ["key", "label", "enabled"],
                    {
                        "key": {"type": "string"},
                        "label": {"type": "string"},
                        "enabled": {"type": "boolean"},
                    },
                )),
                "budget_ranges": arr(obj(
                    ["key", "label", "min_fen"],
                    {
                        "key": {"type": "string"},
                        "label": {"type": "string"},
                        "min_fen": {"type": "integer", "minimum": 0},
                        "max_fen": {"type": "integer", "minimum": 0},
                    },
                )),
                "deadline_max_days": {"type": "integer", "minimum": 1, "maximum": 90},
                "fields": arr(obj(
                    ["key", "label", "required", "max_length"],
                    {
                        "key": {"type": "string"},
                        "label": {"type": "string"},
                        "required": {"type": "boolean"},
                        "max_length": {"type": "integer", "minimum": 1},
                    },
                )),
                "draft_id": nullable({"type": "string"}),
            },
        ),
        "submit_result": {
            "endpoint": {"method": "POST", "path": "/api/mini/demands"},
            "schema": obj(
                ["id", "title", "status", "created_at", "next_action"],
                {
                    "id": {"type": "string"},
                    "title": {"type": "string"},
                    "status": enum("DEMAND_STATUSES"),
                    "created_at": {"type": "string", "format": "date-time"},
                    "next_action": {"type": "string"},
                },
            ),
        },
    },
    {
        "page": "profile-verify",
        "route": "pages/profile-verify/index",
        "title": "认证",
        "endpoints": [{"method": "GET", "path": "/api/mini/me/verification"}],
        "schema": obj(
            ["status", "status_label", "required_fields", "documents", "submitted_at", "reviewed_at", "reject_reason", "can_resubmit"],
            {
                "status": enum("VERIFICATION_STATUSES"),
                "status_label": {"type": "string"},
                "required_fields": arr(obj(
                    ["key", "label", "filled"],
                    {
                        "key": {"type": "string"},
                        "label": {"type": "string"},
                        "filled": {"type": "boolean"},
                    },
                )),
                "documents": arr(obj(
                    ["key", "label", "required", "uploaded"],
                    {
                        "key": {"type": "string"},
                        "label": {"type": "string"},
                        "required": {"type": "boolean"},
                        "uploaded": {"type": "boolean"},
                    },
                )),
                "submitted_at": nullable({"type": "string", "format": "date-time"}),
                "reviewed_at": nullable({"type": "string", "format": "date-time"}),
                "reject_reason": nullable({"type": "string"}),
                "can_resubmit": {"type": "boolean"},
            },
        ),
    },
    {
        "page": "profile-me",
        "route": "pages/profile-me/index",
        "title": "我的",
        "endpoints": [{"method": "GET", "path": "/api/mini/me"}],
        "schema": obj(
            ["member_id", "nickname", "company", "level_label", "verification_status", "stats", "joined_at"],
            {
                "member_id": {"type": "string"},
                "nickname": {"type": "string"},
                "avatar_url": {"type": "string", "format": "uri"},
                "company": obj(
                    ["name", "industry", "city", "role"],
                    {
                        "name": {"type": "string"},
                        "industry": {"type": "string"},
                        "city": {"type": "string"},
                        "role": {"type": "string"},
                    },
                ),
                "level": {"type": "string"},
                "level_label": {"type": "string"},
                "verification_status": enum("VERIFICATION_STATUSES"),
                "stats": obj(
                    ["signup_count", "demand_count", "quote_count"],
                    {
                        "signup_count": {"type": "integer", "minimum": 0},
                        "demand_count": {"type": "integer", "minimum": 0},
                        "quote_count": {"type": "integer", "minimum": 0},
                    },
                ),
                "badges": arr(obj(
                    ["key", "label"],
                    {"key": {"type": "string"}, "label": {"type": "string"}},
                )),
                "joined_at": {"type": "string", "format": "date-time"},
            },
        ),
    },
    {
        "page": "my-demands",
        "route": "pages/my-demands/index",
        "title": "我的需求",
        "endpoints": [{"method": "GET", "path": "/api/mini/me/demands", "query": {"page": 1, "page_size": 10}}],
        "schema": obj(
            ["items", "page", "page_size", "total"],
            {
                "items": arr(obj(
                    ["id", "title", "status", "visibility", "quote_count", "budget_fen", "created_at"],
                    {
                        "id": {"type": "string"},
                        "title": {"type": "string"},
                        "status": enum("DEMAND_STATUSES"),
                        "visibility": enum("DEMAND_VISIBILITIES"),
                        "quote_count": {"type": "integer", "minimum": 0},
                        "budget_fen": {"type": "integer", "minimum": 0},
                        "created_at": {"type": "string", "format": "date-time"},
                    },
                )),
                "page": {"type": "integer", "minimum": 1},
                "page_size": {"type": "integer", "minimum": 1, "maximum": 50},
                "total": {"type": "integer", "minimum": 0},
            },
        ),
    },
    {
        "page": "my-signups",
        "route": "pages/my-signups/index",
        "title": "我的报名",
        "endpoints": [{"method": "GET", "path": "/api/mini/me/signups", "query": {"page": 1, "page_size": 10}}],
        "schema": obj(
            ["items", "page", "page_size", "total"],
            {
                "items": arr(obj(
                    ["signup_id", "activity_id", "activity_title", "signup_state", "starts_at", "venue_name", "checked_in_at"],
                    {
                        "signup_id": {"type": "string"},
                        "activity_id": {"type": "string"},
                        "activity_title": {"type": "string"},
                        "signup_state": enum("SIGNUP_STATES"),
                        "starts_at": {"type": "string", "format": "date-time"},
                        "venue_name": {"type": "string"},
                        "checked_in_at": nullable({"type": "string", "format": "date-time"}),
                    },
                )),
                "page": {"type": "integer", "minimum": 1},
                "page_size": {"type": "integer", "minimum": 1, "maximum": 50},
                "total": {"type": "integer", "minimum": 0},
            },
        ),
    },
    {
        "page": "butler-chat",
        "route": "pages/butler-chat/index",
        "title": "管家对话",
        "endpoints": [{"method": "GET", "path": "/api/mini/butler/messages", "query": {"conversation_id": "conv-2831-0001", "after_seq": 0}}],
        "schema": obj(
            ["conversation_id", "messages", "quick_replies", "has_more"],
            {
                "conversation_id": {"type": "string"},
                "messages": arr(obj(
                    ["id", "role", "kind", "text", "created_at"],
                    {
                        "id": {"type": "string"},
                        "role": enum("MESSAGE_ROLES"),
                        "kind": enum("MESSAGE_KINDS"),
                        "text": {"type": "string"},
                        "created_at": {"type": "string", "format": "date-time"},
                        "card": nullable(obj(
                            ["title", "action_url"],
                            {
                                "title": {"type": "string"},
                                "action_url": {"type": "string"},
                            },
                        )),
                    },
                )),
                "quick_replies": arr({"type": "string"}),
                "has_more": {"type": "boolean"},
            },
        ),
    },
]


def resolve(node, registry_values, pointer, out_enum_sources):
    if isinstance(node, list):
        return [resolve(n, registry_values, f"{pointer}", out_enum_sources) for n in node]
    if not isinstance(node, dict):
        return node
    if "$enumFrom" in node:
        name = node["$enumFrom"]
        out_enum_sources[pointer] = name
        return {"type": "string", "enum": list(registry_values[name])}
    if "nullable" in node:
        inner = resolve(node["nullable"], registry_values, pointer, out_enum_sources)
        merged = dict(inner)
        merged["type"] = [inner["type"], "null"]
        return merged
    result = {}
    for key, value in node.items():
        if key in ("properties", "$defs"):
            result[key] = {
                name: resolve(sub, registry_values, f"{pointer}/{name}", out_enum_sources)
                for name, sub in value.items()
            }
        elif key == "items":
            result[key] = resolve(value, registry_values, f"{pointer}/*", out_enum_sources)
        elif key == "required":
            result[key] = list(value)
        else:
            result[key] = resolve(value, registry_values, pointer, out_enum_sources) if isinstance(value, (dict, list)) else value
    return result


def build(registry_values):
    OUT.mkdir(parents=True, exist_ok=True)
    written = []
    for page in PAGES:
        enum_sources: dict[str, str] = {}
        schema = resolve(page["schema"], registry_values, "/data", enum_sources)
        doc = {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "$id": f"{BASE_ID}/{page['page']}.json",
            "title": f"{page['title']} · {page['route']}",
            "description": "小程序页面消费方契约：校验响应信封中的 data 载荷。",
            "x-page": page["page"],
            "x-page-route": page["route"],
            "x-page-title": page["title"],
            "x-endpoint": page["endpoints"][0],
            "x-envelope": {"required": ["code", "message", "data"], "ok_code": 0},
            "x-enum-source": enum_sources,
            **schema,
        }
        if page.get("submit_result"):
            enum_sources_submit: dict[str, str] = {}
            sub = resolve(page["submit_result"]["schema"], registry_values, "/data", enum_sources_submit)
            doc["x-submit"] = {
                "endpoint": page["submit_result"]["endpoint"],
                "schema": sub,
                "enum-source": enum_sources_submit,
            }
        path = OUT / f"{page['page']}.json"
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        written.append(path.name)
    return written


if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(ROOT))
    from app.mini import enums as backend_enums

    registry = {name: getattr(backend_enums, name) for name in dir(backend_enums) if name.isupper() and isinstance(getattr(backend_enums, name), tuple)}
    names = build(registry)
    print(f"written {len(names)} contracts: {', '.join(names)}")
