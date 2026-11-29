## 变更说明 / Summary

<!-- 简述本次改动的目的、涉及模块与解决的问题。 -->

## 对 capabilities.yaml 的影响

- [ ] 不涉及能力增删或状态变化
- [ ] 已同步更新 `capabilities.yaml`（请在下方填写受影响的 `id`、状态与 `evidence` 路径）

受影响条目：`id: `

## 验证与证据 / Verification

<!-- 请按 CONTRIBUTING.md 运行全量检查，并粘贴实际执行结果（不要只写“通过”）。 -->

- [ ] `uv run --no-sync python -m pytest -q` 全量通过（粘贴测试总数与结果）
- [ ] `uv run --no-sync python scripts/build_release.py` 通过（确认私有数据扫描与本地 Markdown 链接检查通过）
- [ ] 新增或修改的逻辑同时覆盖了正常路径与失败/拒绝路径
- [ ] 文档中的边界与限制声明与代码实际行为一致

```text
# 粘贴实际命令输出摘要
```

## 安全与许可确认 / Privacy & License

- [ ] 未提交私人图纸、客户信息、令牌密钥、`runtime/`、`outputs/`、`.venv/` 或本地绝对路径
- [ ] 未引入与 MIT 不兼容的静态/动态链接依赖，未提交无再分发权的第三方标准原文或图集
