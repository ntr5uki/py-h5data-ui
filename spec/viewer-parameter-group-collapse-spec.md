# Viewer Parameter Group Collapse Spec

更新时间：2026-03-30  
状态：Implemented（含 2026-03-30 补充约束）  
关联计划：
- [plan/parameter-attr-collapse-qfluentwidgets-research.md](/home/mypc/code/pyproject/PY-h5data-ui/plan/parameter-attr-collapse-qfluentwidgets-research.md)
- [plan/viewer-source-panel-migration-plan.md](/home/mypc/code/pyproject/PY-h5data-ui/plan/viewer-source-panel-migration-plan.md)
- [plan/2026-03-30-viewer-parameter-path-group-and-dataset-meta-fix-plan.md](/home/mypc/code/pyproject/PY-h5data-ui/plan/2026-03-30-viewer-parameter-path-group-and-dataset-meta-fix-plan.md)

## 0. 2026-03-30 实施补充（覆盖项）

以下补充为已落地实现，若与下文原始条款冲突，以本节为准：

1. 参数分组键由 `attr_key` 调整为 `path`（例如 `/Parameters/ScanParameters`）。
2. 组头显示由“属性名 + 数量”调整为“路径 + 数量”。
3. 组内子项显示由 `path + summary + Open` 调整为 `attr_key + summary + Open`。
4. 服务层分组函数主入口为 `build_parameter_path_groups()`；`build_parameter_attr_groups()` 保留为兼容别名。
5. Dataset 卡片元信息固定为两行：`shape: ...`、`dtype: ...`。
6. Dataset 卡片增加稳定高度，避免在右侧 Source 区被压扁导致文本不可读。
7. `Datasets` 与 `Parameters` 两个分组在右侧改为紧凑布局，默认从上到下贴紧，不随容器高度产生异常空白间隔。
8. 本轮验证：
   - 相关测试与全量 `unittest discover` 均通过（34 passed）。

## 1. 背景与问题

`Viewer` 右侧 Source 面板已经支持：

1. `dataset` 卡片缩略图；
2. `parameter` 卡片的摘要和值直出；
3. source-aware 预览跳转。

但当前 `parameter` 仍按 `(path, attr_key)` 完全平铺展示。当多个节点拥有相同属性名时，右侧列表会出现大量重复项，导致：

1. 滚动成本高；
2. 相同属性难以横向比较；
3. `parameter` 区域信息噪声大于 `dataset` 区域；
4. 大文件下 Source 面板可读性快速下降。

目标是在不改变现有预览链路的前提下，将 `parameter` 区域升级为“按属性名分组、支持展开/收缩”的展示模型。

## 2. 目标与非目标

### 2.1 目标（Goals）

1. 仅对 `Viewer` 右侧 `parameter` 区域引入分组折叠。
2. 分组键固定为 `attr_key`。
3. 分组默认全部收起。
4. 每个组头仅显示属性名和数量，不显示值摘要。
5. 展开后每个子项显示 `path + 摘要 + Open`。
6. 点击参数子项后，所属分组自动展开，且子项保留轻量选中态。
7. 保持现有 `dataset` 卡片样式、默认 source 选择规则和 `Preview` 打开接口不回退。

### 2.2 非目标（Non-goals）

1. `dataset` 区域改造成分组折叠结构。
2. source 搜索、筛选、虚拟滚动、批量展开/收起。
3. parameter 高级可视化（树形、表格、JSON 编辑器、图表）。
4. parameter 预览能力增强；`PreviewPage` 仍保持占位提示。
5. 展开状态持久化到配置文件。

## 3. 范围（Scope）

### 3.1 In Scope

1. `Viewer` 右侧 source 面板拆分为 `Datasets` 与 `Parameters` 两个区块。
2. `Parameters` 区块使用 `QFluentWidgets` 折叠卡体系承载按 `attr_key` 的分组。
3. 新增 parameter 分组视图模型与摘要生成逻辑。
4. 新增 parameter 分组组件与组内子项组件。
5. 为 parameter 分组逻辑与摘要规则补充 `unittest`。

### 3.2 Out of Scope

1. `MainWindow` 与 `PreviewPage` 跨页信号签名调整。
2. `list_h5_selectable_sources()` 的基础返回结构调整。
3. 对 `dataset` 与 `parameter` 的排序规则做破坏式改动。
4. `H5SourceCard` 的 `dataset` 展示重构。

## 4. 术语与定义

1. `Parameter Group`：同一 `attr_key` 下的所有 parameter 子项集合。
2. `Parameter Group Item`：组内单个可点击 parameter 子项，对应一个 `(path, attr_key)`。
3. `Summary Text`：组内子项的单行摘要文本，用于替代多行 value 展示。
4. `Lightweight Selection`：参数子项的轻量选中态，视觉强度低于 `H5SourceCard` 的蓝色边框选中态。

## 5. 用户流程（User Flows）

### 5.1 打开文件后的 Source 面板流程

1. 用户在 `Viewer` 点击某个文件卡片 `Open`。
2. 系统读取该文件全部 selectable sources。
3. 系统继续按现有规则选择默认 source：`/OCT dataset` > 第一个 `dataset` > 第一个 source。
4. 右侧面板按以下顺序刷新：
   - `Datasets` 区：继续渲染普通 source 卡片；
   - `Parameters` 区：按 `attr_key` 聚合后渲染折叠组。
5. 因默认 source 仍优先 dataset，所以打开文件后默认通常只会高亮 `dataset` 卡片，parameter 组默认保持收起。

### 5.2 参数分组展开流程

1. 用户展开某个 parameter group。
2. 系统显示该组下全部参数子项。
3. 每个子项展示：
   - 标题：`path`
   - 摘要：单行 `Summary Text`
   - 操作：`Open`

### 5.3 参数子项打开流程

1. 用户点击某个 parameter 子项的 `Open`。
2. 系统确保其所属分组处于展开状态。
3. 系统将该子项设为当前参数选中项，并清除其它参数子项选中态。
4. 系统发出既有预览请求：`sig_preview_requested(file_path, source_path, "parameter")`。
5. `PreviewPage` 仍进入 parameter 占位提示，不做新的参数预览实现。

### 5.4 Dataset 打开后的联动规则

1. 用户点击某个 `dataset` 卡片 `Open`。
2. 系统继续使用现有 card 选中态高亮该 dataset。
3. 系统清除 parameter 区中已有的子项选中态。
4. 系统不主动折叠或展开任何 parameter group。

## 6. 功能需求（Functional Requirements）

### FR-001 参数区分组展示

系统必须将右侧 `parameter` 区域按 `attr_key` 分组展示，而非按 `(path, attr_key)` 平铺展示。

验收：

1. 相同 `attr_key` 的 parameter 必须归入同一组。
2. 不同 `attr_key` 的 parameter 必须分属不同组。

### FR-002 分组默认收起

系统必须让所有 parameter group 在刷新后默认处于收起状态。

验收：

1. 打开文件后 parameter 组默认不展开。
2. 即使组内仅有 1 个子项，也默认收起。

### FR-003 组头内容约束

系统必须将每个 group header 限制为“属性名 + 数量”。

验收：

1. 标题为 `attr_key`。
2. 摘要格式为 `(<count>)`。
3. 不显示 parameter 值、示例值或“一致值/多值”文本。

### FR-004 组内子项信息密度

系统必须让每个 parameter 子项显示以下信息：

1. `path`
2. 单行摘要 `Summary Text`
3. `Open` 按钮

系统不得在组内默认展示当前 `value_lines` 的多行完整文本。

### FR-005 摘要生成规则

系统必须按以下优先级生成 parameter 子项摘要：

1. 若 `value_summary` 非空，直接使用 `value_summary`；
2. 否则使用 `value_lines` 通过 ` · ` 拼接为单行文本；
3. 若拼接结果为空，则使用 `-` 作为保底摘要。

### FR-006 参数子项选中联动

系统必须在参数子项被打开时执行以下联动：

1. 所属分组保持展开；
2. 当前子项显示轻量选中态；
3. 其它参数子项清除选中态。

### FR-007 Dataset 与 Parameter 选中态隔离

系统必须保持 dataset 与 parameter 两个区块的选中态互不冲突。

验收：

1. 打开 dataset 时，parameter 子项选中态清空。
2. 打开 parameter 时，dataset 卡片选中态按既有逻辑更新。
3. parameter 的选中样式不得复用 dataset 卡片的重边框高亮。

### FR-008 保持现有预览接口

系统必须保持以下接口与行为不变：

1. `ViewerPage.sig_preview_requested = Signal(str, str, str)`
2. `PreviewPage.open_source(file_path, source_path, source_kind)`
3. `PreviewPage` 对 `parameter` 的占位处理分支

## 7. 非功能需求（Non-functional Requirements）

### NFR-001 风格一致性

1. parameter 分组组件必须沿用 `QFluentWidgets` 的折叠卡体系。
2. 不引入与当前 Fluent 风格明显冲突的树控件样式。

### NFR-002 可维护性

1. parameter 分组逻辑必须独立于 `ViewerPage` 页面组装代码。
2. 摘要生成与分组排序规则必须可通过单元测试验证。

### NFR-003 稳定性

1. 任意 parameter 摘要生成失败不得导致整个面板崩溃。
2. 单个 group/row 的渲染异常不得影响其它 source 区域显示。

## 8. 设计与接口契约

### 8.1 新增数据模型

建议在 service 层新增：

```python
@dataclass(frozen=True, slots=True)
class ParameterGroupItemData:
    path: str
    attr_key: str
    source_kind: Literal["parameter"]
    summary_text: str


@dataclass(frozen=True, slots=True)
class ParameterAttrGroupData:
    attr_key: str
    count: int
    items: list[ParameterGroupItemData]
```
```

约束：

1. `ParameterGroupItemData` 仅表示 parameter 组内可点击项，不承载 dataset 信息。
2. `summary_text` 必须是 UI 可直接使用的单行文本。
3. `count == len(items)`。

### 8.2 新增服务函数

建议新增：

```python
def build_parameter_attr_groups(
    sources: Sequence[H5SourceCardData],
) -> list[ParameterAttrGroupData]:
    ...
```
```

约束：

1. 仅消费 `kind == "parameter"` 的 card data。
2. dataset 项若混入输入，必须被忽略，而不是抛错。
3. 输出 group 顺序按 `attr_key` 升序。
4. group 内 item 顺序按 `path` 升序。

### 8.3 ViewerPage 渲染结构

`ViewerPage` 右侧 source 面板渲染结构调整为：

```text
Source
├── File: <name>
├── Status: <summary>
├── Datasets
│   ├── H5SourceCard
│   └── H5SourceCard
└── Parameters
    ├── ParameterAttrGroupCard(attr_key=A)
    ├── ParameterAttrGroupCard(attr_key=B)
    └── ...
```

约束：

1. `Datasets` 与 `Parameters` 都放在同一个滚动区内，保证整体滚动一致。
2. `Datasets` 标题和 `Parameters` 标题需明确可见。
3. 当某一区为空时，应展示该区缺省文案，避免纯空白。

### 8.4 组件契约

建议新增组件：

1. `ParameterAttrGroupCard`
   - 基于 `SimpleExpandGroupSettingCard`
   - 一个实例对应一个 `attr_key` 分组
   - 对外发出 `sig_open_source(path, kind)`
   - 提供设置展开状态与当前选中项的方法

2. `ParameterGroupItemRow`
   - 展示 `path + summary + Open`
   - 提供轻量选中态切换
   - 对外发出打开信号

### 8.5 现有组件约束

1. `H5SourceCard` 继续负责 dataset 卡片展示。
2. `H5SourceCard` 的 parameter 展示分支不再作为 `ViewerPage` 默认路径。
3. 若保留 `H5SourceCard` 的 parameter 分支，仅视为兼容代码，不再扩展其交互复杂度。

## 9. 测试要求

### 9.1 服务层单元测试

至少覆盖：

1. 相同 `attr_key` 的 parameter 被正确分组。
2. 不同 `attr_key` 生成多个组，且组排序正确。
3. 组内子项按 `path` 排序。
4. `value_summary` 优先级高于 `value_lines`。
5. `value_lines` 能被正确拼接成单行摘要。
6. dataset 项混入时被忽略。
7. 空摘要场景回退为 `-`。

### 9.2 组件/页面行为测试

至少覆盖：

1. parameter group 默认收起。
2. 点击参数子项 `Open` 时发出正确 signal。
3. 选中参数子项后，所属分组展开且选中态正确。
4. 点击 dataset 后 parameter 选中态被清空。

若当前仓库缺少成熟的 Qt widget 测试基础设施，可优先保证服务层测试完整，并在实现说明中记录 UI 侧 smoke 验证步骤。

## 10. 风险与对策

1. 风险：parameter 数量极大时，组内仍可能很长。  
   对策：首版只做分组折叠，不额外引入搜索/虚拟化。

2. 风险：组头若显示值会误导“同属性名 = 同值”。  
   对策：组头只显示数量，不显示值摘要。

3. 风险：复用 `H5SourceCard` 强行加折叠会让职责混乱。  
   对策：新增独立 parameter 分组组件。

4. 风险：组内多行摘要会导致高度失控。  
   对策：组内统一改为单行摘要文本。

## 11. 归档关系

本规范接替原先的 Source 面板迁移规范中关于 parameter 展示的后续演进内容：

- 旧文档已归档至：
  `spec/archive/2026-03-07-viewer-source-panel-pre-group-collapse/viewer-source-panel-migration-spec.md`

旧文档中的“source 列表搜索、虚拟滚动、分组折叠为非目标”约束，对本规范不再生效。
