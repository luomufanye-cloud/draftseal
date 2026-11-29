# 离线 MCP 性能基准

日期 2026-11-28

摘要：通过同一条本地 stdio MCP 会话反复读取生成工具的描述、生成 DXF 和 PNG、重新读取 DXF 做几何审查。用输入哈希和毫秒样本复核改动前后的性能。

## 运行

在仓库根目录执行。

```sh
uv sync --python 3.11 --locked --no-editable
uv run --no-sync python scripts/bench.py --repeats 5
```

可重复指定 `--spec` 比较不同平面。每份规格先预热一轮，后续使用独立的任务 ID 实际重新出图。脚本在仓库的 `runtime` 下建立临时工作区，测量结束即清理本次临时文件。统计值包含请求和响应耗时，生成包含 DXF 与 PNG，审查读取已保存的 DXF。

## 首次样本

Windows x86-64、Python 3.11.16，以 `examples/two-room.json` 的 40 个 DXF 实体为样本，测量 5 次。

| 测量项 | 中位数（毫秒） |
| --- | ---: |
| 获取生成工具描述 | 2.16 |
| 生成 DXF 和 PNG | 328.22 |
| 重读 DXF 并运行审查 | 21.98 |

硬件、磁盘、并发负载和图纸复杂度都会影响耗时。比较时使用相同平台、输入哈希和依赖锁文件。

## 相关链接

[测量脚本](../scripts/bench.py) · [样本规格](../examples/two-room.json) · [原始测量数据](offline-benchmark-baseline.json)
