"""会员空间平台 · 小程序 /api/mini/* 服务（契约被测方）。

S3-MINI 会员小程序与 S2-IAM 未交付，本服务用内存仓库（app/mini/store.py）
作为接口桩；契约与用例不依赖桩实现细节，仅依赖响应结构。
"""

from __future__ import annotations

from fastapi import FastAPI

from .mini import routes


def create_app() -> FastAPI:
    app = FastAPI(
        title="会员空间平台 · 小程序端 API（契约被测方）",
        version="0.1.0",
        description="虚构数据的接口桩，供 contracts/mini 消费方契约用例验证。",
    )
    app.include_router(routes.router)
    return app


app = create_app()
