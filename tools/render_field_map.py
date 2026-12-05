"""生成 docs/page-field-map.md：页面与字段对照表（验收 3 的交付物）。

表格每行 = 契约里的一个字段，标明是否必需、消费方类型字段、以及
小程序源码里的使用点（文件:行）。数据来自契约 + 小程序源码扫描，
不手写，避免表格与代码漂移。
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.contract_audit import (  # noqa: E402
    MINI_SRC,
    backend_enum_registry,
    collect_usage,
    direct_required,
    load_contracts,
    parse_page_bindings,
    parse_ts_types,
    resolve_pointer,
)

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


def path_prefix(pointer: str) -> str:
    if not pointer:
        return ""
    prefix = pointer.replace("[]", "[].")
    return prefix if prefix.endswith(".") else prefix + "."


def render(contracts: dict, interfaces: dict, pages: list[dict]) -> str:
    lines: list[str] = []
    lines.append("# 页面与字段对照表（契约必需字段 ↔ 小程序使用点）")
    lines.append("")
    lines.append("由 `python tools/render_field_map.py` 生成，勿手改。表格行来自")
    lines.append("`contracts/mini/*.json` 与 `mini/src` 源码扫描，两侧不一致时 `pytest` 失败。")
    lines.append("")
    total_required = 0
    total_usage = 0
    total_rows = 0

    for page in pages:
        contract = contracts[page["contract"]]
        usage, problems = collect_usage(page, interfaces)
        if problems:
            raise SystemExit("\n".join(problems))
        lines.append(f"## {PAGE_TITLES[page['page']]} · `{page['page']}`")
        lines.append("")
        lines.append(f"- 页面路由：`{page['route']}`")
        lines.append(f"- 契约文件：`contracts/mini/{page['contract']}.json`")
        lines.append(f"- 接口：`{contract['x-endpoint']['method']} {contract['x-endpoint']['path']}`")
        if contract.get("x-submit"):
            submit = contract["x-submit"]["endpoint"]
            lines.append(f"- 附带提交接口：`{submit['method']} {submit['path']}`（契约 `x-submit`）")
        lines.append("")
        lines.append("| 契约路径 | 必需 | 消费方类型.字段 | 使用点（文件:行） |")
        lines.append("| --- | --- | --- | --- |")
        for binding in page["bindings"]:
            node = resolve_pointer(contract, binding["pointer"])
            required = set(direct_required(node))
            prefix = path_prefix(binding["pointer"])
            for field in (node.get("properties") or {}):
                points = [
                    point for point in usage
                    if point.type_name == binding["type"] and point.path.split(".")[0] == field
                ]
                label = "必需" if field in required else "可选"
                if field in required:
                    total_required += 1
                locations = "<br>".join(
                    f"`{page['page']}/{point.file}:{point.line}`" for point in points
                ) or "—"
                if points:
                    total_usage += len(points)
                lines.append(
                    f"| `{prefix}{field}` | {label} | `{binding['type']}.{field}` | {locations} |"
                )
                total_rows += 1
        lines.append("")
    lines.append("## 汇总")
    lines.append("")
    lines.append(f"- 页面：{len(pages)}")
    lines.append(f"- 契约字段行：{total_rows}")
    lines.append(f"- 其中必需字段：{total_required}")
    lines.append(f"- 小程序源码使用点：{total_usage} 处")
    lines.append("")
    lines.append("每个必需字段至少 1 处使用点；`tests/test_consumer_sync.py` 与")
    lines.append("`tests/test_page_contracts.py` 分别校验静态一致性与真实响应。")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    contracts = load_contracts()
    interfaces, _unions = parse_ts_types()
    pages = parse_page_bindings()
    text = render(contracts, interfaces, pages)
    target = ROOT / "docs" / "page-field-map.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8", newline="\n")
    print(f"written {target} ({len(text)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
