"""虚构测试数据（内存仓库）。

S3-MINI 工单未交付前，本模块充当会员端数据源；接入真实库时只替换
本文件的读取函数，路由层签名不变。全部数据为虚构，无真实企业/个人信息。
"""

from __future__ import annotations

from copy import deepcopy

ORG_ID = "3a7c9d10-4b52-4e8a-9f01-6c2d8e4b71aa"
SITE_ID = "9b1e5f34-7c68-4d02-8a3e-5f7c1d9b0e42"
MEMBER_ID = "c4f8a2d6-1e39-4b70-9d58-2a6c0f7e3b91"

SIGNUP_ROWS = [
    {
        "signup_id": "5d2b7c41-8a09-4f13-b6e2-7c1a9d4e6f20",
        "activity_id": "a1f3c8d2-6b47-4e95-8c01-2d9e7a5b4c33",
        "signup_state": "pending_review",
        "queue_position": 3,
        "checked_in_at": None,
        "signup_at": "2026-11-28T10:12:00+08:00",
    },
    {
        "signup_id": "6e3c8d52-9b10-4a24-c7f3-8d2b0e5f7a31",
        "activity_id": "a1f3c8d2-6b47-4e95-8c01-2d9e7a5b4c33",
        "signup_state": "confirmed",
        "queue_position": 1,
        "checked_in_at": None,
        "signup_at": "2026-11-27T09:40:00+08:00",
    },
    {
        "signup_id": "7f4d9e63-0c21-4b35-d8a4-9e3c1f6a8b42",
        "activity_id": "a1f3c8d2-6b47-4e95-8c01-2d9e7a5b4c33",
        "signup_state": "waitlisted",
        "queue_position": 12,
        "checked_in_at": None,
        "signup_at": "2026-11-29T15:05:00+08:00",
    },
    {
        "signup_id": "8a5e0f74-1d32-4c46-e9b5-0f4d2a7b9c53",
        "activity_id": "b2e4d9c3-7c58-4fa6-9d12-3e0f8b6c5d44",
        "signup_state": "checked_in",
        "queue_position": 2,
        "checked_in_at": "2026-11-21T13:58:00+08:00",
        "signup_at": "2026-11-19T11:20:00+08:00",
    },
    {
        "signup_id": "9b6f1a85-2e43-4d57-f0c6-1a5e3b8c0d64",
        "activity_id": "c3f5e0d4-8d69-4ab7-0e23-4f1a9c7d6e55",
        "signup_state": "cancelled",
        "queue_position": 0,
        "checked_in_at": None,
        "signup_at": "2026-11-16T16:30:00+08:00",
    },
    {
        "signup_id": "ac7a2b96-3f54-4e68-a1d7-2b6f4c9d1e75",
        "activity_id": "c3f5e0d4-8d69-4ab7-0e23-4f1a9c7d6e55",
        "signup_state": "rejected",
        "queue_position": 0,
        "checked_in_at": None,
        "signup_at": "2026-11-15T10:02:00+08:00",
    },
]

ACTIVITIES = [
    {
        "id": "a1f3c8d2-6b47-4e95-8c01-2d9e7a5b4c33",
        "title": "长三角产业资源对接会 · 十二月场",
        "summary": "20 家会员企业带着采购需求现场对接，含 1 对 1 洽谈位。",
        "cover_url": "https://static.example.test/mini/cover/act-1201.jpg",
        "status": "published",
        "starts_at": "2026-12-12T13:30:00+08:00",
        "ends_at": "2026-12-12T17:30:00+08:00",
        "signup_deadline": "2026-12-09T23:59:59+08:00",
        "capacity": 40,
        "remaining_seats": 12,
        "fee_fen": 0,
        "venue": {
            "name": "云澜会员空间 · 三层多功能厅",
            "address": "示例市云澜区示范路 88 号",
            "lat": 31.2304,
            "lng": 121.4737,
        },
        "organizer": {"name": "会员空间平台运营组", "avatar_url": "https://static.example.test/mini/org/ops.png"},
        "tags": ["资源对接", "会员专场", "线下"],
        "agenda": [
            {"at": "13:30", "title": "签到与自由交流"},
            {"at": "14:00", "title": "需求发布（每家 3 分钟）"},
            {"at": "15:30", "title": "1 对 1 洽谈"},
        ],
        "contact": {"staff_name": "管家小澜", "qr_url": "https://static.example.test/mini/qr/butler-lan.png"},
        "can_signup": True,
        "requirements": ["会员企业负责人或授权代表", "携带 1 份采购/供应需求清单"],
    },
    {
        "id": "b2e4d9c3-7c58-4fa6-9d12-3e0f8b6c5d44",
        "title": "会员空间 SOP 工作坊 · 客户接待动线",
        "summary": "把接待动线拆成 9 个可复用 SOP 片段，现场演练。",
        "cover_url": "https://static.example.test/mini/cover/act-1121.jpg",
        "status": "finished",
        "starts_at": "2026-11-21T14:00:00+08:00",
        "ends_at": "2026-11-21T17:00:00+08:00",
        "signup_deadline": "2026-11-19T23:59:59+08:00",
        "capacity": 24,
        "remaining_seats": 0,
        "fee_fen": 9900,
        "venue": {
            "name": "云澜会员空间 · 二层路演厅",
            "address": "示例市云澜区示范路 88 号",
            "lat": 31.2304,
            "lng": 121.4737,
        },
        "organizer": {"name": "会员空间平台运营组", "avatar_url": "https://static.example.test/mini/org/ops.png"},
        "tags": ["SOP", "会员专场"],
        "agenda": [{"at": "14:00", "title": "动线拆解"}, {"at": "15:30", "title": "分组演练"}],
        "contact": {"staff_name": "管家小澜", "qr_url": "https://static.example.test/mini/qr/butler-lan.png"},
        "can_signup": False,
        "requirements": ["会员企业运营负责人"],
    },
    {
        "id": "c3f5e0d4-8d69-4ab7-0e23-4f1a9c7d6e55",
        "title": "招商业务员工作台内测说明会",
        "summary": "面向会员企业招商岗的内测说明，含工单流转演示。",
        "cover_url": "https://static.example.test/mini/cover/act-1115.jpg",
        "status": "cancelled",
        "starts_at": "2026-11-15T19:00:00+08:00",
        "ends_at": "2026-11-15T20:30:00+08:00",
        "signup_deadline": "2026-11-14T18:00:00+08:00",
        "capacity": 60,
        "remaining_seats": 45,
        "fee_fen": 0,
        "venue": {
            "name": "线上会议（示例会议号 2831-0001）",
            "address": "线上",
            "lat": 0.0,
            "lng": 0.0,
        },
        "organizer": {"name": "会员空间平台产品组", "avatar_url": "https://static.example.test/mini/org/product.png"},
        "tags": ["内测", "线上"],
        "agenda": [{"at": "19:00", "title": "功能演示"}],
        "contact": {"staff_name": "管家小澜", "qr_url": "https://static.example.test/mini/qr/butler-lan.png"},
        "can_signup": False,
        "requirements": [],
    },
]

DEMANDS = [
    {
        "id": "d1a2b3c4-5d6e-4f70-8a91-b2c3d4e5f601",
        "title": "寻找华东区工业阀门渠道商（年度框架）",
        "summary": "会员企业 A 需要华东区工业阀门渠道，年采购额约 300 万元。",
        "budget_fen": 300000000,
        "budget_range": {"min_fen": 200000000, "max_fen": 300000000},
        "status": "published",
        "visibility": "members_only",
        "publisher": {"name": "会员企业 A（示例）", "company": "示例阀门制造有限公司", "verified": True},
        "tags": ["渠道", "工业品", "华东"],
        "published_at": "2026-12-01T09:30:00+08:00",
        "deadline_at": "2026-12-20T23:59:59+08:00",
        "contact_visible": True,
        "quote_count": 4,
        "my_quote_state": "submitted",
        "attachments": [{"name": "采购清单-示例.pdf", "url": "https://static.example.test/mini/doc/list-2831.pdf", "size_kb": 240}],
    },
    {
        "id": "e2b3c4d5-6e7f-4a81-9b02-c3d4e5f60712",
        "title": "求租云澜区 200㎡ 以上独立办公空间",
        "summary": "会员企业 B 扩租，要求独立门厅、可注册。",
        "budget_fen": 1800000,
        "budget_range": {"min_fen": 1200000, "max_fen": 1800000},
        "status": "published",
        "visibility": "public",
        "publisher": {"name": "会员企业 B（示例）", "company": "示例供应链有限公司", "verified": True},
        "tags": ["场地", "租赁"],
        "published_at": "2026-11-29T14:10:00+08:00",
        "deadline_at": "2026-12-31T23:59:59+08:00",
        "contact_visible": False,
        "quote_count": 0,
        "my_quote_state": "none",
        "attachments": [],
    },
    {
        "id": "f3c4d5e6-7f80-4b92-a013-d4e5f6071823",
        "title": "寻找企业年会礼品供应商（500 份以内）",
        "summary": "会员企业 C 年会礼品，需 12 月 20 日前交付。",
        "budget_fen": 15000000,
        "budget_range": {"min_fen": 10000000, "max_fen": 15000000},
        "status": "matched",
        "visibility": "public",
        "publisher": {"name": "会员企业 C（示例）", "company": "示例智能装备有限公司", "verified": False},
        "tags": ["礼品", "年会"],
        "published_at": "2026-11-25T10:00:00+08:00",
        "deadline_at": "2026-12-10T23:59:59+08:00",
        "contact_visible": True,
        "quote_count": 7,
        "my_quote_state": "accepted",
        "attachments": [],
    },
    {
        "id": "a4d5e6f7-8091-4ca3-b124-e5f607182934",
        "title": "需要在会员空间内设 3 天快闪展位",
        "summary": "会员企业 D 新品展示，需大厅展位与洽谈桌各 1。",
        "budget_fen": 600000,
        "budget_range": {"min_fen": 400000, "max_fen": 600000},
        "status": "pending_review",
        "visibility": "members_only",
        "publisher": {"name": "会员企业 D（示例）", "company": "示例新材料有限公司", "verified": True},
        "tags": ["展位", "快闪"],
        "published_at": "2026-12-03T08:45:00+08:00",
        "deadline_at": "2026-12-18T23:59:59+08:00",
        "contact_visible": False,
        "quote_count": 1,
        "my_quote_state": "rejected",
        "attachments": [],
    },
]

DEMAND_CATEGORIES = [
    {"key": "procurement", "label": "采购需求", "enabled": True},
    {"key": "channel", "label": "渠道合作", "enabled": True},
    {"key": "space", "label": "场地空间", "enabled": True},
    {"key": "service", "label": "企业服务", "enabled": False},
]

BUDGET_RANGES = [
    {"key": "lt_10k", "label": "1 万元以下", "min_fen": 0, "max_fen": 1000000},
    {"key": "10k_100k", "label": "1 万 – 10 万元", "min_fen": 1000000, "max_fen": 10000000},
    {"key": "100k_1m", "label": "10 万 – 100 万元", "min_fen": 10000000, "max_fen": 100000000},
    {"key": "gt_1m", "label": "100 万元以上", "min_fen": 100000000, "max_fen": None},
]

PROFILE = {
    "member_id": MEMBER_ID,
    "nickname": "林知夏",
    "avatar_url": "https://static.example.test/mini/avatar/member-2831.png",
    "company": {
        "name": "示例智能装备有限公司",
        "industry": "智能制造",
        "city": "示例市",
        "role": "商务负责人",
    },
    "level": "gold",
    "level_label": "金卡会员",
    "verification_status": "verified",
    "stats": {"signup_count": 6, "demand_count": 3, "quote_count": 2},
    "badges": [{"key": "early_member", "label": "首批会员"}, {"key": "active", "label": "活跃企业"}],
    "joined_at": "2025-03-18T10:00:00+08:00",
}

VERIFICATION = {
    "status": "pending",
    "status_label": "审核中",
    "required_fields": [
        {"key": "company_name", "label": "企业全称", "filled": True},
        {"key": "credit_code", "label": "统一社会信用代码", "filled": True},
        {"key": "legal_person", "label": "法定代表人", "filled": False},
        {"key": "contact_phone", "label": "联系人手机号", "filled": True},
    ],
    "documents": [
        {"key": "license", "label": "营业执照扫描件", "required": True, "uploaded": True},
        {"key": "authorization", "label": "授权委托书", "required": False, "uploaded": False},
    ],
    "submitted_at": "2026-12-02T16:20:00+08:00",
    "reviewed_at": None,
    "reject_reason": None,
    "can_resubmit": False,
}

NOTICES = [
    {
        "id": "n2831-0001",
        "title": "十二月会员活动排期已发布",
        "published_at": "2026-12-01T08:00:00+08:00",
        "pinned": True,
    },
    {
        "id": "n2831-0002",
        "title": "需求广场新增「场地空间」分类",
        "published_at": "2026-11-28T09:15:00+08:00",
        "pinned": False,
    },
]

BANNERS = [
    {
        "id": "bn-2831-01",
        "title": "长三角产业资源对接会 · 报名中",
        "image_url": "https://static.example.test/mini/banner/act-1201.png",
        "target_type": "activity",
        "target_id": "a1f3c8d2-6b47-4e95-8c01-2d9e7a5b4c33",
    },
    {
        "id": "bn-2831-02",
        "title": "发布需求，平台帮你找对接",
        "image_url": "https://static.example.test/mini/banner/publish.png",
        "target_type": "page",
        "target_id": "pages/demand-publish/index",
    },
]

QUICK_ENTRIES = [
    {"key": "activity", "title": "活动报名", "icon_url": "https://static.example.test/mini/icon/act.png", "enabled": True},
    {"key": "demand", "title": "需求广场", "icon_url": "https://static.example.test/mini/icon/demand.png", "enabled": True},
    {"key": "publish", "title": "发布需求", "icon_url": "https://static.example.test/mini/icon/publish.png", "enabled": True},
    {"key": "verify", "title": "企业认证", "icon_url": "https://static.example.test/mini/icon/verify.png", "enabled": True},
    {"key": "butler", "title": "管家对话", "icon_url": "https://static.example.test/mini/icon/butler.png", "enabled": True},
]

BUTLER_MESSAGES = [
    {
        "id": "msg-2831-01",
        "role": "member",
        "kind": "text",
        "text": "这周四下午的对接会还有位子吗？",
        "created_at": "2026-12-04T10:02:00+08:00",
        "card": None,
    },
    {
        "id": "msg-2831-02",
        "role": "butler",
        "kind": "text",
        "text": "还有 12 个位子，我帮你留一个？",
        "created_at": "2026-12-04T10:02:40+08:00",
        "card": None,
    },
    {
        "id": "msg-2831-03",
        "role": "butler",
        "kind": "card",
        "text": "对接会详情",
        "created_at": "2026-12-04T10:03:05+08:00",
        "card": {
            "title": "长三角产业资源对接会 · 十二月场",
            "action_url": "/pages/activity-detail/index?id=a1f3c8d2-6b47-4e95-8c01-2d9e7a5b4c33",
        },
    },
]

QUICK_REPLIES = ["帮我报名", "看看需求广场", "认证要准备什么材料"]

PAGE_FILTERS = {
    "status": [
        {"value": "all", "label": "全部"},
        {"value": "published", "label": "报名中"},
        {"value": "finished", "label": "已结束"},
    ]
}

SUBMISSION_FIELDS = [
    {"key": "title", "label": "需求标题", "required": True, "max_length": 40},
    {"key": "category", "label": "需求分类", "required": True, "max_length": 20},
    {"key": "summary", "label": "需求描述", "required": True, "max_length": 500},
    {"key": "budget_range", "label": "预算区间", "required": False, "max_length": 20},
]


def activity_by_id(activity_id: str):
    for a in ACTIVITIES:
        if a["id"] == activity_id:
            return deepcopy(a)
    return None


def signup_by_id(signup_id: str):
    for s in SIGNUP_ROWS:
        if s["signup_id"] == signup_id:
            return deepcopy(s)
    return None


def signups_for_activity(activity_id: str):
    return [deepcopy(s) for s in SIGNUP_ROWS if s["activity_id"] == activity_id]


def demand_by_id(demand_id: str):
    for d in DEMANDS:
        if d["id"] == demand_id:
            return deepcopy(d)
    return None


def demand_list():
    return [deepcopy(d) for d in DEMANDS]


def signups_for_member():
    return [deepcopy(s) for s in SIGNUP_ROWS]
