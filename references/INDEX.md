# 参考文档总索引（references）

日期：2026-11-28

摘要：按“接入上手 → 交付与标准 → 专业制图 → 参考复绘与识读 → 三维内核与研究方法 → 行业学习与节点训练 → 版本实测记录”整理 `references/` 下全部文档，方便人类维护者与 Agent 按需查阅。实际能力等级、依赖与限制以 [能力真源](../capabilities.yaml) 为准。

## 1. 我要开始（安装、接入与工作流）

- [MCP 使用与验收范围](usage.md) — Skill 目录、stdio MCP 服务、CLI 接入方式与离线/实机验证范围
- [模型调用流程与平面交付检查](model-workflow.md) — `cad_adapt_session` 任务路由与交付核查边界
- [独立交付验收子代理的安装与调用](reviewer-installation.md) — `luomu-cad-reviewer` 在 Codex / Claude Code / CodeBuddy 的安装与校验
- [Luomu CAD 1.0.0 发布说明与验证范围](release-validation-1.0.md) — 当前 1.0.0 版本实测记录与适用边界
- [离线 MCP 性能基准](offline-benchmark.md) — 固定样本的工具描述、生成和 DXF 审查耗时
- [WorkBuddy 市场包的手动构建](workbuddy.md) — 手动构建 WorkBuddy 市场包的说明

## 2. 交付验收、标准依据与任务协调

- [客户需求、行业标准与独立交付验收](customer-delivery.md) — 冻结客户要求、分行业选标、`workbench_delivery` 与独立审查门禁
- [独立审查后台作业接口](review-agent-jobs.md) — `workbench_review_prepare` / `workbench_review_start` / `workbench_review_status`（及兼容旧入口 `workbench_review_agent`）后台作业规范
- [CAD 标准基础与交付依据](standards-foundation.md) — 地区/专业/阶段/用途定标与 `scripts/verify_standards.py` 依据绑定
- [分行业 CAD 交付与验收索引](industry-delivery-index.md) — 29 个行业的图种、检查项与标准白名单说明
- [共享 CAD 任务、操作授权与审查状态](cad-task-coordination.md) — 多任务共用 AutoCAD 与多实例并行协调协议
- [原生 CAD 运行验收](native-validation.md) — Windows 本机 AutoCAD 启动、读写、预览、DWG 另存与重开流程

## 3. 分专业绘图、图册、组件与排布

- [分专业绘图与可测量验收](professional-cad.md) — 13 类专业配置、`workbench_professional` 测量与线重检查
- [专业能力验证记录](professional-validation.md) — 专业配置与纸面线重测量验证范围
- [共享项目与房间图册联动](shared-project-atlas.md) — `workbench_project` 多视图生成、目录与原地修订
- [柜体共享尺寸与多视图出图](casework-multiview.md) — `workbench_casework` 柜体平立剖与板件剖面
- [Luomu CAD 构件库与门墙连接](house-plan-components.md) — `workbench_components` 门窗切洞与家具简化图块
- [自由设计中的家具关系与使用空间](furniture-placement.md) — 靠墙关系、通行净距与 `furnished_plan` 声明
- [曲墙、源清单复绘与文件执行工具](execution-tools.md) — 圆弧墙、固定比例 PDF、源清单复绘与显式 CAD 接口
- [中文显示与尺寸界线](text-and-dimensions.md) — 字体映射、短界线参数与宿主显示校验
- [LibreCAD 无头 DWG 后端（可选）](librecad-dwg-bridge.md) — `workbench_dwg_bridge` 外部 CLI 互换约束（当前 `blocked`）

## 4. 参考图复绘、矢量 PDF 与图像识读

- [CAD 参考图读取与核对](cad-source-intake.md) — `workbench_source_inventory` 与 `workbench_dimension_chains` 源图核对
- [忠实复绘与标注验收](faithful-redraw.md) — 1:1 复绘尺度、内容忠实与增量局改检查
- [复绘源图清单与交付检查](redraw-source-gate.md) — 独立源清单、`reference_map` 与 `verify_redraw.py` 门禁
- [矢量 PDF 的测量提取与可编辑复绘](pdf-source-import.md) — `workbench_pdf_inventory` 提取源对象与两方向校准
- [PDF 文字、线宽与填充转换](pdf-presentation.md) — 字形、物理线宽、透明度与复合填充孔洞转换
- [栅格参考复绘与交互性能检查](raster-redraw-quality.md) — 未定尺栅格源坐标与只读性能快照
- [Luomu CAD 图像识读](image-reading.md) — OCR、局部放大、空间定位与 PDF 读取入口
- [GitHub 视觉能力来源与拆解](vision-upstream-sources.md) — 视觉能力上游来源说明
- [图像识读模块实测](vision-upstream-validation.md) — 视觉模块样例实测记录
- [视觉集成上游许可](vision-upstream-license.md) — 视觉依赖的上游开源许可说明

## 5. 三维实体、可选内核、方法蒸馏与经审阅工作方法

- [三维实体建模与量测验收](solid-model-review.md) — `workbench_solid` 独立实体运行时、STEP 回读与四视图检查
- [Luomu CAD 技术参考与实现](cad-method-distillation.md) — 结构表示、语义评测与原装内核入口
- [Luomu CAD 内核运行](cad-engine-usage.md) — CadQuery、IfcOpenShell、FreeSewing 独立环境说明
- [CAD 能力实测](cad-engine-validation.md) — 原装内核、几何回读与评测验证记录
- [公开图纸资料与方法学习](drawing-research.md) — `workbench_research` 检索边界、robots 与来源记录
- [经审阅的工作方法总览](learned/index.md) — 经审阅方法条目汇总：
  - [来源和视图交叉核对](learned/source-and-view-crosschecks.md)
  - [景观视图分解](learned/landscape-view-decomposition.md)
  - [电气参考判断](learned/electrical-reference-separation.md)
  - [现状、当前方案与未来选项核对](learned/project-state-and-scenario-gates.md)
  - [排布求解器的真实边界与能力核对](learned/layout-geometry-capability-gates.md)
  - [源图构件身份与尺寸引用核对](learned/source-components-and-dimension-references.md)

## 6. 行业学习要点、技术知识卡与专项训练

- [行业制图与标准学习要点总览](industry-learning/index.md) — 6 个行业的制图要点与官方全文入口：
  - [机械制图学习要点](industry-learning/mechanical.md)
  - [产品设计学习要点](industry-learning/product-design.md)
  - [空间设计学习要点（室内）](industry-learning/spatial-design.md)
  - [环境设计学习要点](industry-learning/environment-design.md)
  - [景观设计学习要点](industry-learning/landscape.md)
  - [食品加工学习要点](industry-learning/food-processing.md)
- [CAD 专业主题与验证范围](professional-learning.md) — 读图、构造、材料、施工方法与主题考核标准
- [节点、工法与专业系统知识总览](technical/index.md) — `workbench_technical` 技术卡目录
- 专项训练与研读记录：
  - [管口材料分支与节点应用训练](pipe-node-application-training.md)
  - [管根界面与完成面变化训练](pipe-root-training-2026-11-05.md)
  - [膜材管口与检验诊断训练](membrane-interface-training-2026-11-05.md)
  - [管口安装剖面与接口材料诊断](penetration-section-training-2026-11-06.md)
  - [风盘吊装、冷凝水与水力计算训练](fan-coil-training-2026-11-04.md)
  - [四管制风机盘管接口学习与条件错题](hvac-interface-study-2026-11-04.md)
  - [墙地交界防水：从资料到离线示意与错误题](waterproof-training-2026-11-04.md)
  - [首批节点构造与专业系统学习记录](technical-study-2026-11-04.md)
  - [读图学习与工具应用记录](learning-review-2026-11-04.md)

## 7. 历史版本验证记录

- [0.15 制图与独立验收验证记录](release-validation-0.15.md)
- [Luomu CAD 0.16.0 发布说明与验证范围](release-validation-0.16.md)
- [Luomu CAD 0.17.1 发布说明与验证范围](release-validation-0.17.md)

## 8. 机器可读索引文件

- [standards-catalogue.json](standards-catalogue.json) — 98 条已查证标准题录与 7 条行业增补标准
- [industry-delivery.json](industry-delivery.json) — 29 个行业的图种、检查内容与标准白名单
- [industry-sources.json](industry-sources.json) — 行业标准来源与核实级别记录
- [professional-profiles.json](professional-profiles.json) — 13 类专业绘图配置
- [component-catalogue.json](component-catalogue.json) — 建筑平面门窗、家具与洁具构件库

## 相关链接

[项目首页](../README.md) · [English README](../README.en.md) · [示例目录说明](../examples/README.md) · [Skill 入口](../SKILL.md) · [能力真源](../capabilities.yaml)
