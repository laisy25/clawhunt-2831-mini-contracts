"""契约审计：把「契约 required / enum」与「小程序消费方代码」对上，
并对真实 HTTP 响应做 JSON Schema 校验。

被 tests/ 与 tools/ 共用；不依赖被测服务内部结构。
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS_DIR = ROOT / "contracts" / "mini"
MINI_SRC = ROOT / "mini" / "src"
API_TYPES = MINI_SRC / "types" / "api.ts"
ENDPOINTS_TS = MINI_SRC / "api" / "endpoints.ts"

IDENT = r"[A-Za-z_][A-Za-z0-9_]*"
FIELD_RE = re.compile(r"^\s*(" + IDENT + r")(\?)?:\s*(.+?);\s*$")
INTERFACE_RE = re.compile(r"export\s+interface\s+(" + IDENT + r")\s*\{(.*?)\n\}", re.S)
UNION_RE = re.compile(r"export\s+type\s+(" + IDENT + r")\s*=\s*([^;]+);")
PAGE_BINDING_RE = re.compile(
    r"\{\s*page:\s*'([^']+)',\s*route:\s*'([^']+)',\s*contract:\s*'([^']+)',\s*endpoint:\s*'([^']+)',"
    r"\s*bindings:\s*\[(.*?)\]\s*,?\s*\}",
    re.S,
)
TYPE_BINDING_RE = re.compile(r"\{\s*type:\s*'(" + IDENT + r")'\s*,\s*pointer:\s*'([^']*)'\s*\}")

PAGE_ORDER = [
    "home",
    "activity-list",
    "activity-detail",
    "activity-signup-result",
    "demand-square",
    "demand-detail",
    "demand-publish",
    "profile-verify",
    "profile-me",
    "my-demands",
    "my-signups",
    "butler-chat",
]

OBJECTISH = ("object", "array")


class AuditError(RuntimeError):
    pass


# ---------------------------------------------------------------- 契约节点

def load_contracts(directory: Path | None = None) -> dict[str, dict]:
    directory = directory or CONTRACTS_DIR
    contracts: dict[str, dict] = {}
    for path in sorted(directory.glob("*.json")):
        contracts[path.stem] = json.loads(path.read_text(encoding="utf-8"))
    if not contracts:
        raise AuditError(f"没有契约文件：{directory}")
    return contracts


def schema_root(contract: dict) -> dict:
    return {
        "type": contract.get("type"),
        "properties": contract.get("properties", {}),
        "required": contract.get("required", []),
        "additionalProperties": contract.get("additionalProperties", True),
    }


def is_object(node: dict) -> bool:
    type_ = node.get("type")
    return type_ == "object" or (isinstance(type_, list) and "object" in type_)


def is_array(node: dict) -> bool:
    return node.get("type") == "array"


def resolve_pointer(contract: dict, pointer: str) -> dict:
    """pointer 语法：'' 根、'venue'、'items[]'、'messages[].card'、'@submit'。"""
    if pointer.startswith("@"):
        if pointer != "@submit" or "x-submit" not in contract:
            raise AuditError(f"契约没有 {pointer}：{contract.get('x-page')}")
        return contract["x-submit"]["schema"]
    node: Any = schema_root(contract)
    for token in [t for t in re.split(r"[.\/]", pointer) if t]:
        if token.endswith("[]"):
            node = (node.get("properties") or {}).get(token[:-2]) or {}
            if not is_array(node):
                raise AuditError(f"指针 {pointer}：{token[:-2]} 不是数组")
            node = node.get("items") or {}
            continue
        node = (node.get("properties") or {}).get(token)
        if node is None:
            raise AuditError(f"指针 {pointer} 在 {contract.get('x-page')} 里不存在")
    return node


def direct_required(node: dict) -> list[str]:
    return [name for name in (node.get("required") or []) if name in (node.get("properties") or {})]


def recursive_required_paths(node: dict, prefix: str = "") -> set[str]:
    """必需字段路径：子对象递归，数组元素记作 items[].field。"""
    paths: set[str] = set()
    if not isinstance(node, dict):
        return paths
    if is_array(node):
        return recursive_required_paths(node.get("items") or {}, prefix + "[].")
    for name in direct_required(node):
        path = prefix + name
        paths.add(path)
        child = (node.get("properties") or {})[name]
        if is_object(child):
            paths |= recursive_required_paths(child, path + ".")
        elif is_array(child) and is_object(child.get("items") or {}):
            paths |= recursive_required_paths(child, path)
    return paths


def recursive_field_paths(node: dict, prefix: str = "") -> set[str]:
    paths: set[str] = set()
    if not isinstance(node, dict):
        return paths
    if is_array(node):
        return recursive_field_paths(node.get("items") or {}, prefix + "[].")
    for name, child in (node.get("properties") or {}).items():
        path = prefix + name
        paths.add(path)
        if is_object(child):
            paths |= recursive_field_paths(child, path + ".")
        elif is_array(child) and is_object(child.get("items") or {}):
            paths |= recursive_field_paths(child, path)
    return paths


def nested_object_children(node: dict) -> list[tuple[str, str]]:
    """返回 (子路径后缀, 子节点类型) —— 需要单独绑定才能校验使用点。"""
    out = []
    for name, child in (node.get("properties") or {}).items():
        if is_object(child):
            out.append((name, "object"))
        elif is_array(child) and is_object(child.get("items") or {}):
            out.append((name + "[]", "object"))
    return out


def enum_nodes(contract: dict, pointer_key: str) -> dict[str, dict]:
    """x-enum-source 的 pointer (/data/items/*/signup_state) → schema 节点。"""
    tokens = [t for t in pointer_key.split("/") if t]
    if tokens and tokens[0] == "data":
        tokens = tokens[1:]
    node: Any = schema_root(contract)
    for token in tokens:
        if token == "*":
            node = (node.get("items") or {}) if isinstance(node, dict) else {}
        else:
            node = (node.get("properties") or {}).get(token) if isinstance(node, dict) else None
        if node is None:
            raise AuditError(f"契约 {contract.get('x-page')} 找不到枚举路径 {pointer_key}")
    return node


# ---------------------------------------------------------------- TS 源码

@dataclass
class TsInterface:
    name: str
    fields: dict[str, tuple[bool, str]]  # field -> (optional, type_expr)


def parse_ts_types(path: Path | None = None) -> tuple[dict[str, TsInterface], dict[str, list[str]]]:
    path = path or API_TYPES
    src = path.read_text(encoding="utf-8")
    unions: dict[str, list[str]] = {}
    for name, body in UNION_RE.findall(src):
        parts = [m.strip() for m in body.split("|") if m.strip()]
        if parts and all(re.fullmatch(r"'[^']*'|\"[^\"]*\"", p) for p in parts):
            unions[name] = [p.strip("'\"") for p in parts]
    interfaces: dict[str, TsInterface] = {}
    for name, body in INTERFACE_RE.findall(src):
        fields: dict[str, tuple[bool, str]] = {}
        for line in body.splitlines():
            if not line.strip() or line.strip().startswith("//"):
                continue
            m = FIELD_RE.match(line)
            if not m:
                raise AuditError(f"types/api.ts 里 {name} 的字段行无法解析：{line!r}")
            fields[m.group(1)] = (bool(m.group(2)), m.group(3).strip())
        interfaces[name] = TsInterface(name=name, fields=fields)
    if not interfaces:
        raise AuditError(f"没有从 {path} 解析到接口")
    return interfaces, unions


def parse_page_bindings(path: Path | None = None) -> list[dict]:
    path = path or ENDPOINTS_TS
    src = path.read_text(encoding="utf-8")
    pages = []
    for page, route, contract, endpoint, bindings in PAGE_BINDING_RE.findall(src):
        pages.append({
            "page": page,
            "route": route,
            "contract": contract,
            "endpoint": endpoint,
            "bindings": [{"type": t, "pointer": p} for t, p in TYPE_BINDING_RE.findall(bindings)],
        })
    if len(pages) != len(PAGE_ORDER):
        raise AuditError(f"endpoints.ts 解析到 {len(pages)} 个页面，期望 {len(PAGE_ORDER)}")
    return pages


def type_base_name(expr: str) -> tuple[str, bool, bool]:
    """TS 类型表达式 → (基础类型名, 是否数组, 是否可空)。"""
    expr = expr.strip()
    nullable = "null" in expr
    if expr.endswith("[]"):
        return expr[:-2].strip(), True, nullable
    parts = [p.strip() for p in expr.split("|") if p.strip() not in ("null", "undefined")]
    base = parts[0] if parts else "unknown"
    return base, False, nullable


def ts_required_paths(type_name: str, interfaces: dict[str, TsInterface], prefix: str = "") -> set[str]:
    iface = interfaces[type_name]
    paths: set[str] = set()
    for name, (optional, expr) in iface.fields.items():
        if optional:
            continue
        path = prefix + name
        paths.add(path)
        base, is_array, _nullable = type_base_name(expr)
        if base in interfaces:
            if is_array:
                paths |= ts_required_paths(base, interfaces, path + "[].")
            else:
                paths |= ts_required_paths(base, interfaces, path + ".")
    return paths


def ts_field_paths(type_name: str, interfaces: dict[str, TsInterface], prefix: str = "") -> set[str]:
    iface = interfaces[type_name]
    paths: set[str] = set()
    for name, (_optional, expr) in iface.fields.items():
        path = prefix + name
        paths.add(path)
        base, is_array, _nullable = type_base_name(expr)
        if base in interfaces:
            paths |= ts_field_paths(base, interfaces, path + ("[]." if is_array else "."))
    return paths


# ---------------------------------------------------------------- 使用点

@dataclass
class UsagePoint:
    type_name: str
    path: str
    file: str
    line: int
    text: str


def _variables_for_type(src: str, type_name: str) -> set[str]:
    # `const xs: Foo[]` 里 xs 不是 Foo 实例，必须排除数组声明，
    # 否则 xs.map 会被误判成「使用了 Foo 未声明字段 map」。
    not_array = r"(?!\s*\[)"
    patterns = [
        r"const\s+(" + IDENT + r")\s*:\s*" + type_name + not_array + r"\b",
        r"\(\s*(" + IDENT + r")\s*:\s*" + type_name + not_array + r"\b",
        r",\s*(" + IDENT + r")\s*:\s*" + type_name + not_array + r"\b",
        r"\b(" + IDENT + r")\s*:\s*" + type_name + not_array + r"\s*=",
    ]
    variables: set[str] = set()
    for pattern in patterns:
        variables |= set(re.findall(pattern, src))
    return variables


def collect_usage(page: dict, interfaces: dict[str, TsInterface]) -> tuple[list[UsagePoint], list[str]]:
    type_names = {b["type"] for b in page["bindings"]}
    page_dir = MINI_SRC / "pages" / page["page"]
    files = sorted([*page_dir.glob("*.ts"), *page_dir.glob("*.wxml")])
    usage: list[UsagePoint] = []
    problems: list[str] = []
    if not files:
        return [], [f"{page['page']}: 页面目录没有源码"]
    for path in files:
        src = path.read_text(encoding="utf-8")
        lines = src.splitlines()
        for type_name in sorted(type_names):
            if type_name not in interfaces:
                problems.append(f"{page['page']}: 绑定类型 {type_name} 不在 types/api.ts")
                continue
            for var in sorted(_variables_for_type(src, type_name)):
                access_re = re.compile(r"\b" + re.escape(var) + r"\??\.(" + IDENT + r"(?:\??\." + IDENT + r")*)")
                for index, line in enumerate(lines, start=1):
                    for m in access_re.finditer(line):
                        dotted = m.group(1).replace("?.", ".")
                        root_field = dotted.split(".")[0]
                        if root_field not in interfaces[type_name].fields:
                            problems.append(
                                f"{page['page']}: {path.name}:{index} 使用了 {type_name} 未声明字段 {root_field}"
                            )
                            continue
                        usage.append(UsagePoint(type_name, dotted, path.name, index, line.strip()))
    if not usage:
        problems.append(f"{page['page']}: 没有找到任何字段使用点（{page_dir}）")
    return usage, problems


# ---------------------------------------------------------------- 比对

def _schema_type_matches(ts_base: str, schema: dict) -> bool:
    type_ = schema.get("type")
    allowed = [t for t in (type_ if isinstance(type_, list) else [type_]) if t]
    if ts_base == "string":
        return "string" in allowed
    if ts_base in ("number", "bigint"):
        return bool({"number", "integer"} & set(allowed))
    if ts_base == "boolean":
        return "boolean" in allowed
    return True


def audit_bindings(contracts: dict[str, dict], pages: list[dict],
                   interfaces: dict[str, TsInterface]) -> list[str]:
    errors: list[str] = []
    for page in pages:
        contract = contracts.get(page["contract"])
        if contract is None:
            errors.append(f"{page['page']}: 缺契约 {page['contract']}.json")
            continue
        if contract.get("x-page") != page["page"]:
            errors.append(f"{page['page']}: 契约 x-page={contract.get('x-page')!r} 不一致")
        if (contract.get("x-endpoint") or {}).get("path") != page["endpoint"]:
            errors.append(f"{page['page']}: 契约端点与页面声明不一致")
        covered = set()
        for binding in page["bindings"]:
            type_name, pointer = binding["type"], binding["pointer"]
            if type_name not in interfaces:
                errors.append(f"{page['page']}: 类型 {type_name} 未定义")
                continue
            node = resolve_pointer(contract, pointer)
            covered.add(pointer)
            label = f"{page['page']}/{type_name}@{pointer or 'root'}"
            ts_req = ts_required_paths(type_name, interfaces)
            ct_req = recursive_required_paths(node)
            if ts_req - ct_req:
                errors.append(f"{label}: 消费方必需字段契约未标必需 {sorted(ts_req - ct_req)}")
            if ct_req - ts_req:
                errors.append(f"{label}: 契约必需字段消费方未使用或可选 {sorted(ct_req - ts_req)}")
            ts_all = ts_field_paths(type_name, interfaces)
            ct_all = recursive_field_paths(node)
            if ts_all - ct_all:
                errors.append(f"{label}: 消费方字段不在契约 {sorted(ts_all - ct_all)}")
            if ct_all - ts_all:
                errors.append(f"{label}: 契约字段消费方未声明 {sorted(ct_all - ts_all)}")
            # 字段类型粗检（string / integer / boolean）
            for field, (_optional, expr) in interfaces[type_name].fields.items():
                base, is_array, _nullable = type_base_name(expr)
                prop = (node.get("properties") or {}).get(field)
                if not isinstance(prop, dict):
                    continue
                if is_array:
                    if not is_array_schema(prop):
                        errors.append(f"{label}.{field}: 消费方为数组，契约不是 array")
                    continue
                if base in interfaces:
                    if is_object_schema(prop):
                        continue
                if not _schema_type_matches(base, prop):
                    errors.append(f"{label}.{field}: 类型不一致（消费方 {base}）")
            # 子对象必须单独绑定，否则其必需字段没有使用点校验
            for suffix, _kind in nested_object_children(node):
                child_pointer = (pointer + "." + suffix) if pointer else suffix
                if child_pointer not in {b["pointer"] for b in page["bindings"]}:
                    errors.append(f"{label}: 子对象 {child_pointer} 缺类型绑定，无法核对使用点")
    return errors


def is_array_schema(node: dict) -> bool:
    return node.get("type") == "array"


def is_object_schema(node: dict) -> bool:
    type_ = node.get("type")
    return type_ == "object" or (isinstance(type_, list) and "object" in type_)


def audit_usage(contracts: dict[str, dict], pages: list[dict],
                interfaces: dict[str, TsInterface]) -> list[str]:
    errors: list[str] = []
    for page in pages:
        contract = contracts.get(page["contract"])
        if contract is None:
            continue
        usage, problems = collect_usage(page, interfaces)
        errors.extend(problems)
        by_type: dict[str, set[str]] = {}
        for point in usage:
            by_type.setdefault(point.type_name, set()).add(point.path)
        for binding in page["bindings"]:
            node = resolve_pointer(contract, binding["pointer"])
            direct = set(by_type.get(binding["type"], set()))
            label = f"{page['page']}/{binding['type']}@{binding['pointer'] or 'root'}"
            for field in direct_required(node):
                if field not in direct:
                    errors.append(f"{label}: 契约必需字段 {field} 在小程序代码里没有使用点")
            props = set((node.get("properties") or {}).keys())
            for used in sorted(direct):
                if used not in props:
                    errors.append(f"{label}: 代码使用了契约外字段 {used}")
    return errors


def audit_enums(contracts: dict[str, dict], interfaces: dict[str, TsInterface],
                unions: dict[str, list[str]], backend_enums: dict[str, tuple]) -> list[str]:
    errors: list[str] = []
    for name, contract in contracts.items():
        page = contract.get("x-page", name)
        for pointer, registry in (contract.get("x-enum-source") or {}).items():
            if registry not in backend_enums:
                errors.append(f"{page}: 契约引用了不存在的枚举注册表 {registry}")
                continue
            node = enum_nodes(contract, pointer)
            contract_values = list(node.get("enum") or [])
            backend_values = list(backend_enums[registry])
            if set(contract_values) - set(backend_values):
                errors.append(
                    f"{page}: 契约 enum 含后端已删除的值 {sorted(set(contract_values) - set(backend_values))}（{registry}）"
                )
            if set(backend_values) - set(contract_values):
                errors.append(
                    f"{page}: 契约 enum 缺后端新增值 {sorted(set(backend_values) - set(contract_values))}（{registry}）"
                )
        submit = contract.get("x-submit") or {}
        for pointer, registry in (submit.get("enum-source") or {}).items():
            if registry not in backend_enums:
                errors.append(f"{name}@submit: 引用了不存在的枚举注册表 {registry}")
                continue
            tokens = [t for t in pointer.split("/") if t and t != "data"]
            node = submit.get("schema") or {}
            for token in tokens:
                node = (node.get("properties") or {}).get(token) if isinstance(node, dict) else None
            if not isinstance(node, dict):
                errors.append(f"{name}@submit: 契约里找不到枚举路径 {pointer}")
                continue
            if set(node.get("enum") or []) != set(backend_enums[registry]):
                errors.append(f"{name}@submit: enum 与后端 {registry} 不一致")

    for page in parse_page_bindings():
        contract = contracts.get(page["contract"])
        if contract is None:
            continue
        for binding in page["bindings"]:
            iface = interfaces.get(binding["type"])
            if iface is None:
                continue
            node = resolve_pointer(contract, binding["pointer"])
            for field, (_optional, expr) in iface.fields.items():
                base, _is_array, _nullable = type_base_name(expr)
                if base not in unions:
                    continue
                prop = (node.get("properties") or {}).get(field)
                if not isinstance(prop, dict):
                    errors.append(f"{page['page']}/{binding['type']}.{field}: 契约缺该字段")
                    continue
                if set(prop.get("enum") or []) != set(unions[base]):
                    errors.append(
                        f"{page['page']}/{binding['type']}.{field}: 契约 enum {list(prop.get('enum') or [])} ≠ 消费方 {base} {unions[base]}"
                    )
    return errors


def enum_pages(contracts: dict[str, dict], registry: str) -> list[str]:
    pages = set()
    for name, contract in contracts.items():
        if registry in set((contract.get("x-enum-source") or {}).values()):
            pages.add(contract.get("x-page", name))
        submit = contract.get("x-submit") or {}
        if registry in set((submit.get("enum-source") or {}).values()):
            pages.add(contract.get("x-page", name))
    return sorted(pages)


def enum_drift(contracts: dict[str, dict], backend_enums: dict[str, tuple], registry: str) -> dict:
    """某一枚举注册表与契约的漂移：缺了哪些值、多了哪些值、影响哪些页面。"""
    contract_values: set[str] = set()
    for contract in contracts.values():
        for pointer, source in (contract.get("x-enum-source") or {}).items():
            if source == registry:
                contract_values |= set(enum_nodes(contract, pointer).get("enum") or [])
        submit = contract.get("x-submit") or {}
        for pointer, source in (submit.get("enum-source") or {}).items():
            if source != registry:
                continue
            tokens = [t for t in pointer.split("/") if t and t != "data"]
            node = submit.get("schema") or {}
            for token in tokens:
                node = (node.get("properties") or {}).get(token) if isinstance(node, dict) else None
            if isinstance(node, dict):
                contract_values |= set(node.get("enum") or [])
    backend_values = set(backend_enums.get(registry, ()))
    return {
        "registry": registry,
        "removed_from_backend": sorted(contract_values - backend_values),
        "added_in_backend": sorted(backend_values - contract_values),
        "pages": enum_pages(contracts, registry),
    }


# ---------------------------------------------------------------- 汇总

def audit_report(contracts: dict[str, dict], backend_enums: dict[str, tuple]) -> dict:
    interfaces, unions = parse_ts_types()
    pages = parse_page_bindings()
    errors = []
    errors += audit_bindings(contracts, pages, interfaces)
    errors += audit_usage(contracts, pages, interfaces)
    errors += audit_enums(contracts, interfaces, unions, backend_enums)
    return {
        "pages": pages,
        "interfaces": interfaces,
        "unions": unions,
        "errors": errors,
        "ok": not errors,
    }


def backend_enum_registry() -> dict[str, tuple]:
    from app.mini import enums as backend_enums

    return {
        name: getattr(backend_enums, name)
        for name in dir(backend_enums)
        if name.isupper() and isinstance(getattr(backend_enums, name), tuple)
    }


def validate_payload(contract: dict, payload: Any) -> list[str]:
    from jsonschema import Draft202012Validator

    errors: list[str] = []
    # {"@submit": ...} 只校验提交返回子契约，避免拿它去套页面 schema
    if not (isinstance(payload, dict) and set(payload) == {"@submit"}):
        for err in sorted(Draft202012Validator(contract).iter_errors(payload), key=lambda e: list(e.absolute_path)):
            location = "/".join(str(p) for p in err.absolute_path) or "<root>"
            errors.append(f"{contract.get('x-page')}: {location}: {err.message}")
    if contract.get("x-submit"):
        errors.extend(validate_submit(contract, payload))
    return errors


def validate_submit(contract: dict, payload: Any) -> list[str]:
    from jsonschema import Draft202012Validator

    if not isinstance(payload, dict) or "@submit" not in payload:
        return []
    errors = []
    for err in Draft202012Validator(contract["x-submit"]["schema"]).iter_errors(payload["@submit"]):
        location = "/".join(str(p) for p in err.absolute_path) or "<root>"
        errors.append(f"{contract.get('x-page')}@submit: {location}: {err.message}")
    return errors


def iter_contract_enums(contract: dict) -> Iterable[tuple[str, list[str]]]:
    """(schema 路径, enum 值) —— 供报告与用例展示。"""
    def walk(node: dict, prefix: str):
        if not isinstance(node, dict):
            return
        if node.get("enum"):
            yield prefix or "data", list(node["enum"])
        if is_array(node):
            yield from walk(node.get("items") or {}, prefix + "[]")
            return
        for name, child in (node.get("properties") or {}).items():
            yield from walk(child, (prefix + "/" + name) if prefix else name)

    yield from walk(schema_root(contract), "")
