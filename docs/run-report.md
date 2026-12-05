# 运行报告 · 小程序消费方契约校验（#2831）

- 运行时间：2026-12-05T12:47:42+08:00 → 2026-12-05T12:47:42+08:00
- 被测服务：http://127.0.0.1:65226（本机 uvicorn + 接口桩内存数据）
- 契约数：12；校验方式：JSON Schema 2020-12（jsonschema Draft202012Validator）
- 结论：全部通过

| 页面 | HTTP | 响应大小 | 耗时 | 契约校验 | 备注 |
| --- | --- | --- | --- | --- | --- |
| `home` | 200 | 1696 B | 15.1 ms | 通过 | — |
| `activity-list` | 200 | 1489 B | 1.7 ms | 通过 | — |
| `activity-detail` | 200 | 1181 B | 1.1 ms | 通过 | — |
| `activity-signup-result` | 200 | 514 B | 1.2 ms | 通过 | — |
| `demand-square` | 200 | 1865 B | 1.3 ms | 通过 | — |
| `demand-detail` | 200 | 790 B | 1.0 ms | 通过 | — |
| `demand-publish` | 200 | 952 B | 1.9 ms | 通过 | POST /api/mini/demands → 201 |
| `profile-verify` | 200 | 646 B | 1.5 ms | 通过 | — |
| `profile-me` | 200 | 575 B | 1.1 ms | 通过 | — |
| `my-demands` | 200 | 1022 B | 1.6 ms | 通过 | — |
| `my-signups` | 200 | 2011 B | 1.4 ms | 通过 | — |
| `butler-chat` | 200 | 766 B | 1.2 ms | 通过 | — |

## 枚举漂移演练（验收 2）

假设后端把 `signup_state` 的 `cancelled` 删掉：

- 契约里仍有、后端已删：`['cancelled']`
- 受影响的页面：`activity-detail, activity-list, activity-signup-result, my-signups`
- `pytest` 侧由 `tests/test_enum_drift.py::test_backend_removing_cancelled_fails_and_names_pages` 断言失败并点名同一批页面。
- `signup_state` 的 6 个值逐个删除由 `test_each_signup_state_removal_is_detected` 参数化覆盖；每个枚举注册表也各删一值验证。

## 复跑

```bash
python -m pip install -r requirements.txt
python -m pytest                 # 末行给出 passed 汇总
python tools/run_contract_report.py   # 重新生成本报告
python tools/render_field_map.py      # 重新生成对照表
```
