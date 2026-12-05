"""文档一致性：对照表、运行报告、README 与实际契约/源码保持同步。"""

from __future__ import annotations

from pathlib import Path

import pytest

from tools.contract_audit import (
    PAGE_ORDER,
    load_contracts,
    parse_page_bindings,
    parse_ts_types,
)
from tools.render_field_map import PAGE_TITLES, render

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def contracts():
    return load_contracts()


def test_field_map_is_regenerated_from_sources(contracts):
    interfaces, _unions = parse_ts_types()
    pages = parse_page_bindings()
    expected = render(contracts, interfaces, pages)
    actual = (ROOT / "docs" / "page-field-map.md").read_text(encoding="utf-8")
    assert actual.replace("\r\n", "\n") == expected, "docs/page-field-map.md 与契约/源码不一致，请运行 python tools/render_field_map.py"


def test_field_map_covers_every_page_and_required_field(contracts):
    text = (ROOT / "docs" / "page-field-map.md").read_text(encoding="utf-8")
    for page in PAGE_ORDER:
        assert f"## {PAGE_TITLES[page]} · `{page}`" in text, f"对照表缺页面 {page}"
        assert f"- 契约文件：`contracts/mini/{page}.json`" in text
    assert "| 契约路径 | 必需 | 消费方类型.字段 | 使用点（文件:行） |" in text
    assert text.count("| 必需 |") >= 100
    assert "小程序源码使用点：" in text


def test_run_report_lists_all_pages_and_passed(contracts):
    report = (ROOT / "docs" / "run-report.md").read_text(encoding="utf-8")
    for page in PAGE_ORDER:
        assert f"| `{page}` |" in report, f"运行报告缺页面 {page}"
    assert "全部通过" in report
    assert "枚举漂移演练" in report
    assert "activity-signup-result" in report


def test_readme_documents_commands_and_pages():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "python -m pytest" in readme
    assert "python tools/render_field_map.py" in readme
    assert "python tools/run_contract_report.py" in readme
    for page in PAGE_ORDER:
        assert f"contracts/mini/{page}.json" in readme or f"`{page}.json`" in readme
    assert "S3-MINI" in readme
    assert "虚构" in readme
