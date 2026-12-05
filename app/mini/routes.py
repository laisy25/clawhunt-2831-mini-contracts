"""小程序消费方接口 /api/mini/*。

每个页面一个资源，响应统一信封 {"code":0,"message":"ok","data":...}。
金额一律「分」整数；时间 ISO 8601 带时区；id 为 UUID 字符串。
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, Header, HTTPException, Query, Response

from . import enums, store

router = APIRouter(prefix="/api/mini", tags=["mini"])

CST = timezone(timedelta(hours=8))
MINI_TOKEN = "mini-2831-demo-token"


def envelope(data):
    return {"code": 0, "message": "ok", "data": data}


def require_token(x_mini_token: str | None = Header(default=None)) -> None:
    """会员小程序登录态桩（S2-IAM / 微信登录工单交付后替换）。"""
    if x_mini_token != MINI_TOKEN:
        raise HTTPException(status_code=401, detail={"code": "MINI_UNAUTHORIZED"})


def paginate(items: list, page: int, page_size: int) -> dict:
    start = (page - 1) * page_size
    return {
        "items": items[start:start + page_size],
        "page": page,
        "page_size": page_size,
        "total": len(items),
        "has_more": start + page_size < len(items),
    }


def _signup_state_for(activity_id: str) -> str:
    rows = [s for s in store.signups_for_member() if s["activity_id"] == activity_id]
    if not rows:
        return "pending_review"
    return rows[0]["signup_state"]


def _activity_digest(activity: dict) -> dict:
    return {
        "id": activity["id"],
        "title": activity["title"],
        "cover_url": activity["cover_url"],
        "starts_at": activity["starts_at"],
        "ends_at": activity["ends_at"],
        "status": activity["status"],
        "signup_state": _signup_state_for(activity["id"]),
        "venue_name": activity["venue"]["name"],
        "remaining_seats": activity["remaining_seats"],
        "fee_fen": activity["fee_fen"],
        "tags": activity["tags"],
    }


@router.get("/home")
def get_home(x_mini_token: str | None = Header(default=None)):
    require_token(x_mini_token)
    upcoming = [
        {
            "id": a["id"],
            "title": a["title"],
            "starts_at": a["starts_at"],
            "venue_name": a["venue"]["name"],
            "remaining_seats": a["remaining_seats"],
        }
        for a in store.ACTIVITIES
        if a["status"] == "published"
    ]
    return envelope({
        "greeting": "下午好，林知夏",
        "banners": store.BANNERS,
        "quick_entries": store.QUICK_ENTRIES,
        "stats": {
            "upcoming_activity_count": len(upcoming),
            "unread_message_count": 2,
            "pending_demand_count": 1,
        },
        "notices": store.NOTICES,
        "upcoming_activities": upcoming,
    })


@router.get("/activities")
def list_activities(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
    status: str = Query(default="all"),
    x_mini_token: str | None = Header(default=None),
):
    require_token(x_mini_token)
    rows = list(store.ACTIVITIES)
    if status and status != "all":
        rows = [a for a in rows if a["status"] == status]
    payload = paginate([_activity_digest(a) for a in rows], page, page_size)
    payload["status_options"] = store.PAGE_FILTERS["status"]
    return envelope(payload)


@router.get("/activities/{activity_id}")
def get_activity(activity_id: str, x_mini_token: str | None = Header(default=None)):
    require_token(x_mini_token)
    activity = store.activity_by_id(activity_id)
    if activity is None:
        raise HTTPException(status_code=404, detail={"code": "ACTIVITY_NOT_FOUND"})
    return envelope({
        "id": activity["id"],
        "title": activity["title"],
        "summary": activity["summary"],
        "cover_url": activity["cover_url"],
        "status": activity["status"],
        "starts_at": activity["starts_at"],
        "ends_at": activity["ends_at"],
        "signup_deadline": activity["signup_deadline"],
        "signup_state": _signup_state_for(activity["id"]),
        "capacity": activity["capacity"],
        "remaining_seats": activity["remaining_seats"],
        "fee_fen": activity["fee_fen"],
        "venue": activity["venue"],
        "organizer": activity["organizer"],
        "tags": activity["tags"],
        "agenda": activity["agenda"],
        "contact": activity["contact"],
        "can_signup": activity["can_signup"],
        "requirements": activity["requirements"],
    })


@router.get("/activities/{activity_id}/signup-result")
def get_signup_result(
    activity_id: str,
    signup_id: str = Query(...),
    x_mini_token: str | None = Header(default=None),
):
    require_token(x_mini_token)
    activity = store.activity_by_id(activity_id)
    if activity is None:
        raise HTTPException(status_code=404, detail={"code": "ACTIVITY_NOT_FOUND"})
    signup = store.signup_by_id(signup_id)
    if signup is None or signup["activity_id"] != activity_id:
        raise HTTPException(status_code=404, detail={"code": "SIGNUP_NOT_FOUND"})
    return envelope({
        "signup_id": signup["signup_id"],
        "activity_id": signup["activity_id"],
        "activity_title": activity["title"],
        "signup_state": signup["signup_state"],
        "signup_state_label": enums.SIGNUP_STATE_LABELS.get(signup["signup_state"], ""),
        "queue_position": signup["queue_position"],
        "checked_in_at": signup["checked_in_at"],
        "notice": "报名已提交，管家会在 1 个工作日内确认。",
        "actions": [
            {"key": "view_activity", "label": "查看活动", "enabled": True},
            {"key": "cancel_signup", "label": "取消报名", "enabled": signup["signup_state"] in ("pending_review", "confirmed", "waitlisted")},
        ],
    })


@router.get("/demands")
def list_demands(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
    category: str | None = Query(default=None),
    x_mini_token: str | None = Header(default=None),
):
    require_token(x_mini_token)
    rows = store.demand_list()
    if category and category != "all":
        rows = [d for d in rows if any(t in d["tags"] for t in [category])]
    items = [
        {
            "id": d["id"],
            "title": d["title"],
            "summary": d["summary"],
            "budget_fen": d["budget_fen"],
            "status": d["status"],
            "publisher_name": d["publisher"]["name"],
            "city": "示例市",
            "tags": d["tags"],
            "published_at": d["published_at"],
            "quote_count": d["quote_count"],
        }
        for d in rows
    ]
    payload = paginate(items, page, page_size)
    payload["categories"] = store.DEMAND_CATEGORIES
    return envelope(payload)


@router.get("/demands/form-options")
def get_demand_form_options(x_mini_token: str | None = Header(default=None)):
    require_token(x_mini_token)
    # 无上限的预算区间（max_fen=None）按契约省略该字段，而不是返回 null
    ranges = [{k: v for k, v in item.items() if v is not None} for item in store.BUDGET_RANGES]
    return envelope({
        "categories": store.DEMAND_CATEGORIES,
        "budget_ranges": ranges,
        "deadline_max_days": 30,
        "fields": store.SUBMISSION_FIELDS,
        "draft_id": None,
    })


@router.get("/demands/{demand_id}")
def get_demand(demand_id: str, x_mini_token: str | None = Header(default=None)):
    require_token(x_mini_token)
    demand = store.demand_by_id(demand_id)
    if demand is None:
        raise HTTPException(status_code=404, detail={"code": "DEMAND_NOT_FOUND"})
    return envelope({
        "id": demand["id"],
        "title": demand["title"],
        "summary": demand["summary"],
        "budget_fen": demand["budget_fen"],
        "budget_range": demand["budget_range"],
        "status": demand["status"],
        "visibility": demand["visibility"],
        "publisher": demand["publisher"],
        "tags": demand["tags"],
        "published_at": demand["published_at"],
        "deadline_at": demand["deadline_at"],
        "contact_visible": demand["contact_visible"],
        "quote_count": demand["quote_count"],
        "my_quote_state": demand["my_quote_state"],
        "attachments": demand["attachments"],
    })


@router.post("/demands", status_code=201)
def create_demand(payload: dict | None = None, x_mini_token: str | None = Header(default=None)):
    require_token(x_mini_token)
    body = payload or {}
    title = (body.get("title") or "").strip()
    if not title:
        raise HTTPException(status_code=422, detail={"code": "DEMAND_TITLE_REQUIRED", "field": "title"})
    if len(title) > 40:
        raise HTTPException(status_code=422, detail={"code": "DEMAND_TITLE_TOO_LONG", "field": "title"})
    budget = body.get("budget_fen")
    if budget is not None and (not isinstance(budget, int) or budget < 0):
        raise HTTPException(status_code=422, detail={"code": "DEMAND_BUDGET_INVALID", "field": "budget_fen"})
    now = datetime.now(CST).isoformat(timespec="seconds")
    return envelope({
        "id": str(uuid4()),
        "title": title,
        "status": "pending_review",
        "created_at": now,
        "next_action": "审核通过后会出现在需求广场，可在「我的需求」查看进度。",
    })


@router.get("/me")
def get_me(x_mini_token: str | None = Header(default=None)):
    require_token(x_mini_token)
    me = store.PROFILE
    return envelope({
        "member_id": me["member_id"],
        "nickname": me["nickname"],
        "avatar_url": me["avatar_url"],
        "company": me["company"],
        "level": me["level"],
        "level_label": me["level_label"],
        "verification_status": me["verification_status"],
        "stats": me["stats"],
        "badges": me["badges"],
        "joined_at": me["joined_at"],
    })


@router.get("/me/verification")
def get_verification(x_mini_token: str | None = Header(default=None)):
    require_token(x_mini_token)
    v = store.VERIFICATION
    return envelope({
        "status": v["status"],
        "status_label": v["status_label"],
        "required_fields": v["required_fields"],
        "documents": v["documents"],
        "submitted_at": v["submitted_at"],
        "reviewed_at": v["reviewed_at"],
        "reject_reason": v["reject_reason"],
        "can_resubmit": v["can_resubmit"],
    })


@router.get("/me/demands")
def get_my_demands(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
    x_mini_token: str | None = Header(default=None),
):
    require_token(x_mini_token)
    rows = [
        {
            "id": d["id"],
            "title": d["title"],
            "status": d["status"],
            "visibility": d["visibility"],
            "quote_count": d["quote_count"],
            "budget_fen": d["budget_fen"],
            "created_at": d["published_at"],
        }
        for d in store.demand_list()
    ]
    return envelope(paginate(rows, page, page_size))


@router.get("/me/signups")
def get_my_signups(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
    x_mini_token: str | None = Header(default=None),
):
    require_token(x_mini_token)
    activities = {a["id"]: a for a in store.ACTIVITIES}
    rows = []
    for s in store.signups_for_member():
        activity = activities.get(s["activity_id"])
        if activity is None:
            continue
        rows.append({
            "signup_id": s["signup_id"],
            "activity_id": s["activity_id"],
            "activity_title": activity["title"],
            "signup_state": s["signup_state"],
            "starts_at": activity["starts_at"],
            "venue_name": activity["venue"]["name"],
            "checked_in_at": s["checked_in_at"],
        })
    return envelope(paginate(rows, page, page_size))


@router.get("/butler/messages")
def get_butler_messages(
    conversation_id: str = Query(default="conv-2831-0001"),
    after_seq: int = Query(default=0, ge=0),
    x_mini_token: str | None = Header(default=None),
):
    require_token(x_mini_token)
    return envelope({
        "conversation_id": conversation_id,
        "messages": store.BUTLER_MESSAGES[after_seq:],
        "quick_replies": store.QUICK_REPLIES,
        "has_more": False,
    })


@router.post("/butler/messages", status_code=201)
def post_butler_message(payload: dict | None = None, x_mini_token: str | None = Header(default=None)):
    require_token(x_mini_token)
    text = ((payload or {}).get("text") or "").strip()
    if not text:
        raise HTTPException(status_code=422, detail={"code": "BUTLER_TEXT_REQUIRED", "field": "text"})
    now = datetime.now(CST).isoformat(timespec="seconds")
    return envelope({
        "id": str(uuid4()),
        "role": "member",
        "kind": "text",
        "text": text,
        "created_at": now,
        "card": None,
        "conversation_id": (payload or {}).get("conversation_id") or "conv-2831-0001",
    })


@router.get("/healthz")
def healthz(response: Response):
    return envelope({"status": "ok", "service": "mini-api-2831", "signup_states": list(enums.SIGNUP_STATES)})
