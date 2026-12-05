"""后端唯一枚举来源。

契约里的 enum 是对这份注册表的消费方快照：任何一侧增减都会在
tests/test_enum_drift.py 里报出受影响页面名。
"""

SIGNUP_STATES = (
    "pending_review",  # 待审核
    "confirmed",       # 已确认
    "waitlisted",      # 候补
    "checked_in",      # 已签到
    "cancelled",       # 已取消
    "rejected",        # 未通过
)

SIGNUP_STATE_LABELS = {
    "pending_review": "待审核",
    "confirmed": "已确认",
    "waitlisted": "候补",
    "checked_in": "已签到",
    "cancelled": "已取消",
    "rejected": "未通过",
}

ACTIVITY_STATUSES = ("draft", "published", "full", "finished", "cancelled")

DEMAND_STATUSES = ("pending_review", "published", "matched", "closed", "rejected")

DEMAND_VISIBILITIES = ("public", "members_only")

MY_QUOTE_STATES = ("none", "submitted", "accepted", "rejected")

VERIFICATION_STATUSES = ("unverified", "pending", "verified", "rejected")

MESSAGE_ROLES = ("member", "butler")

MESSAGE_KINDS = ("text", "card", "system")

BANNER_TARGET_TYPES = ("activity", "demand", "page", "none")

QUICK_ENTRY_KEYS = ("activity", "demand", "publish", "verify", "butler")
