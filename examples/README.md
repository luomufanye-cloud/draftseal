# Luomu CAD 示例文件说明

日期：2026-11-28

摘要：本目录收录用于离线参数化出图、组件与柜体测试、多视图项目联动、独立交付审查契约、行业制图学习与三维实体/可选内核验证的 21 个示例文件。所有参数均为演示输入，不作工程实测尺寸或施工依据。

## 目录与运行方式

### 1. 离线平面、构件、图册与交付契约

| 文件 | 用途 | 对应入口 / 实测命令 |
| --- | --- | --- |
| [two-room.json](two-room.json) | 最小两居室离线平面参数（含外墙、门窗、房间与明细表） | `uv run --no-sync python scripts/entry.py generate examples/two-room.json --job demo-001`（Windows 也可用 `scripts/run.ps1 -Action generate -Spec .\examples\two-room.json -Job demo-001`） |
| [house-components.json](house-components.json) | 直线墙体、门窗切洞与简化家具构件库参数 | MCP `workbench_components(operation="build", spec=...)`（参见 [构件库说明](../references/house-plan-components.md)） |
| [casework.json](casework.json) | 定制柜体共享尺寸模型（平面、正立面、侧剖） | MCP `workbench_casework`（参见 [柜体多视图](../references/casework-multiview.md)） |
| [shared-project.json](shared-project.json) | 共享房间项目与联动图册输入（平面、完成面、立面、剖面） | MCP `workbench_project`（参见 [共享项目与图册](../references/shared-project-atlas.md)） |
| [delivery-contract.json](delivery-contract.json) | 独立审查与交付验收契约模板示例 | `uv run --no-sync python scripts/verify_delivery.py template --industry interior --report runtime/delivery-template.json` |
| [standards-basis-template.json](standards-basis-template.json) | 项目标准依据清单结构示例 | `uv run --no-sync python scripts/verify_standards.py <drawing.dxf> examples/standards-basis-template.json --report runtime/standards-report.json` |

### 2. 原创行业学习示例图纸（6 张 A3 DXF + 索引）

由 `scripts/build_learning_samples.py` 按真实毫米尺寸生成并随包通过 `audit_dxf` 校验的 6 张教学参考图（仅演示制图表达，不作工程制造或报批图纸）：

| 文件 | 行业与图名 | 比例 | 对应学习要点 |
| --- | --- | --- | --- |
| [learning-mechanical-shaft.dxf](learning-mechanical-shaft.dxf) | 机械制图 · 带键槽传动轴零件图 | 2:1 | [机械制图要点](../references/industry-learning/mechanical.md) |
| [learning-product-enclosure.dxf](learning-product-enclosure.dxf) | 产品设计 · 扩展坞外观与接口布局图 | 1:1 | [产品设计要点](../references/industry-learning/product-design.md) |
| [learning-interior-bedroom.dxf](learning-interior-bedroom.dxf) | 空间设计 · 客房及卫生间平面布置图 | 1:25 | [空间设计要点](../references/industry-learning/spatial-design.md) |
| [learning-environment-wayfinding.dxf](learning-environment-wayfinding.dxf) | 环境设计 · 文化广场导视总平面及点位图 | 1:300 | [环境设计要点](../references/industry-learning/environment-design.md) |
| [learning-landscape-grading.dxf](learning-landscape-grading.dxf) | 景观设计 · 口袋公园竖向与排水设计图 | 1:200 | [景观设计要点](../references/industry-learning/landscape.md) |
| [learning-food-bakery.dxf](learning-food-bakery.dxf) | 食品加工 · 面包坊车间工艺平面布置图 | 1:100 | [食品加工要点](../references/industry-learning/food-processing.md) |
| [learning-samples.json](learning-samples.json) | 上述 6 张示例图的元数据、标准 ID 与自检索引 | — | [行业学习索引](../references/industry-learning/index.md) |

校验与预览命令（在仓库根目录执行）：

```sh
uv run --no-sync python scripts/build_learning_samples.py check
uv run --no-sync python scripts/build_learning_samples.py preview --output outputs/learning-previews
```

### 3. 三维实体与可选 CAD 内核示例

| 文件 | 用途 | 前置条件 / 说明 |
| --- | --- | --- |
| [solid-mounting-plate.py](solid-mounting-plate.py) | 参数化安装板三维脚本（配合 `workbench_solid`） | 需按 [三维实体建模与量测验收](../references/solid-model-review.md) 准备独立实体运行时 |
| [solid-plate-contract.json](solid-plate-contract.json) | 安装板包围盒与体积校验期望 | 与 `solid-mounting-plate.py` 配套使用 |
| [solid-plate-requirements.json](solid-plate-requirements.json) | 安装板特征与实体数量要求 | 与 `solid-mounting-plate.py` 配套使用 |
| [cadquery-part.py](cadquery-part.py) | CadQuery 原装参数化板件最小脚本 | 需安装可选 CadQuery 内核（见 [内核运行](../references/cad-engine-usage.md)） |
| [ifc-openings.py](ifc-openings.py) | IfcOpenShell 墙体洞口布尔最小脚本 | 需安装可选 IfcOpenShell 内核 |
| [freesewing-settings.json](freesewing-settings.json) | FreeSewing 服装纸样测量与余量设置 | 需准备 FreeSewing 运行环境 |

### 4. 节点构造与暖通训练输入

| 文件 | 用途 | 运行命令 |
| --- | --- | --- |
| [fan-coil-training.json](fan-coil-training.json) | 风机盘管吊装、冷凝水与水力训练输入 | `uv run --no-sync python scripts/train_fan_coil.py`（参见 [风盘训练记录](../references/fan-coil-training-2026-11-04.md)） |
| [pipe-node-training.json](pipe-node-training.json) | 管口材料分支与节点应用训练输入 | `uv run --no-sync python scripts/train_pipe_node.py`（参见 [管口训练记录](../references/pipe-node-application-training.md)） |

## 常用前置自检

在运行示例前，可先在仓库根目录执行离线预检或服务健康检查：

```sh
python scripts/preflight.py --mode offline
uv run --no-sync python scripts/entry.py health
```

## 相关链接

[项目首页](../README.md) · [English README](../README.en.md) · [Skill 入口](../SKILL.md) · [能力真源](../capabilities.yaml) · [参考文档总索引](../references/INDEX.md)
