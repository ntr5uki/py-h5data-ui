# Viewer 页 Source 栏迁移计划（从 Preview 迁出）

更新时间：2026-03-05  
状态：Draft（仅规划，未开始实现）

## 1. 目标与范围

目标：将 `Preview` 页里的 `source` 选择能力迁移到 `Viewer` 页，在 `Viewer` 的“数据预览卡片栏”右侧新增一个 `source` 信息栏，并在用户点击打开时，优先在该 `source` 栏以卡片形式展示数据来源信息。

In Scope：

1. `Preview` 页移除 `Source + Reload` 顶部行，不再承担 source 列表管理。
2. `Viewer` 页改为左右双栏：
   - 左栏：现有 H5 文件卡片列表（data preview cards）。
   - 右栏：新增 source 卡片栏（按当前选中文件显示数据来源）。
3. “点击打开”交互改造：
   - 先在右栏生成并展示 source 信息卡片。
   - 再基于默认 source 发起预览打开（或等待用户在 source 卡片中确认打开，见第 4 节）。
4. 现有 `dataset/parameter` 两类 source 的表达保持一致，均在右栏卡片展示。
5. `parameter` 类型中“简单参数”直接显示值：
   - 当可展示值条目数 `<= 5` 时，卡片内直出值内容。
6. `dataset` 类型卡片显示预览图（缩略图）。

Out of Scope（本轮不做）：

1. 参数项（parameter）高级可视化（复杂嵌套对象、长文本完整展开）。
2. source 卡片搜索、分组折叠、虚拟滚动优化。
3. 多文件并行 source 比较视图。

## 2. 现状与问题

### 2.1 当前结构

1. `ViewerPage` 负责扫描文件并显示 `H5FileCard`，点击后发 `sig_preview_requested(file_path)`。
2. `PreviewPage` 顶部存在 `source_combo + reload_button`，在 `open_file(file_path)` 后内部扫描 source。
3. source 数据由 `list_h5_selectable_sources(file_path)` 提供（dataset + parameter）。

### 2.2 当前痛点

1. source 选择发生在 `Preview` 页，用户在 `Viewer` 无法提前看到文件结构信息。
2. “文件卡片 -> 打开”后需要再切页再选 source，交互链路偏长。
3. source 信息展示形式是下拉项，不利于承载更多数据字段（类型、路径、形状等）。
4. parameter 与 dataset 在信息密度上不平衡，当前无法直观看到“简单参数值”与“dataset 内容概览”。

## 3. 目标交互（用户视角）

以“点击某个 H5 文件卡片的打开按钮”为起点：

1. `Viewer` 左栏维持文件卡片列表。
2. 右栏立即刷新为该文件的 source 卡片列表（先展示信息）。
3. 默认 source（优先 `/OCT` dataset）被高亮。
4. 根据最终确认策略执行预览跳转：
   - 策略A（推荐，保持当前直达体验）：自动使用默认 source 打开 `Preview`。
   - 策略B（更显式）：用户点击右栏某个 source 卡片的“Open”后再跳转 `Preview`。

说明：为满足“点击打开时首先在 source 栏显示信息”，无论采用 A/B，第一步都应先完成右栏卡片渲染与状态更新。

右栏卡片内容补充：

1. `dataset` 卡片显示缩略预览图（优先中间帧）。
2. `parameter` 卡片在值条目较少时（`<=5`）直接显示键值；超出时显示摘要（如“12 items”）。

## 4. 方案决策

### 4.1 布局方案

`ViewerPage` 使用横向双栏容器：

1. 左栏（主栏）：扫描工具条 + 文件卡片滚动区（保持现状）。
2. 右栏（侧栏）：`Source` 标题 + 当前文件摘要 + source 卡片滚动区。

建议宽度占比：左:右 = `1:1`（支持最小宽度保护，避免 source 文本截断过度）。

### 4.2 “打开”时序（采用策略A）

采用策略A，理由：最小行为回归，用户仍“一键打开”。

时序：

1. 用户点击某文件卡片 `Open`。
2. `ViewerPage` 扫描并填充右栏 source 卡片（同步/短耗时）。
3. `ViewerPage` 选中默认 source 并更新右栏状态（“已选默认 source”）。
4. `ViewerPage` 发出新的预览信号（包含 `file_path + source_path + source_kind`）。
5. `MainWindow` 切换到 `PreviewPage`，调用新入口加载对应 source。

### 4.3 Preview 页职责收敛

`PreviewPage` 仅负责渲染，不再负责 source 列表发现与选择 UI。

保留能力：

1. 渲染 dataset 帧、分页、转置、灰度策略。
2. parameter 类型的占位提示（沿用当前逻辑）。

移除能力：

1. `source_combo`
2. `reload_button`
3. `_refresh_sources_for_file()`、`_find_default_source_index()` 这类 source 管理流程。

### 4.4 Source 卡片渲染规则（新增细化）

统一原则：右栏用于“快速决策”，展示可读且有上限的信息量。

1. `dataset` 卡片：
   - 必显：类型、路径、`shape`、`dtype`。
   - 预览图：基于该 dataset 生成缩略图并显示在卡片左侧或顶部。
   - 预览采样策略：
     - 2D：直接使用整帧。
     - 3D：取中间帧（`frame_count // 2`）。
     - 4D+：先展平到 `[frames, h, w]` 后取中间帧。
2. `parameter` 卡片：
   - 必显：类型、路径、`attr_key`。
   - 值展示策略：
     - 若“可展示条目数” `<=5`，直接逐行显示值（例如 `key: value`）。
     - 若 `>5`，显示摘要（如 `N items`）+ 截断预览（前 2-3 项）。
3. 可展示条目数定义：
   - 标量（str/int/float/bool）：记为 `1`。
   - list/tuple：记为元素个数。
   - dict：记为 key 个数。
   - 其他对象：按 `1` 处理，仅显示类型与简短 `repr`。
4. 文本截断规则：
   - 单值字符串超过 80 字符截断并加 `...`。
   - 多行值最大展示 5 行，避免卡片无限增高。

## 5. 代码改动清单（计划）

1. 修改 `src/py_h5_data_ui/pages/viewer_page.py`
   - 新增右栏容器与 source 卡片列表。
   - 改造 `_on_open_h5`：先渲染 source 栏，再发预览信号。
   - 扩展信号签名为 source-aware（见第 6 节）。
2. 修改 `src/py_h5_data_ui/main_window.py`
   - 接收新的预览请求参数，转发给 `PreviewPage` 新接口。
3. 修改 `src/py_h5_data_ui/pages/preview_page.py`
   - 删除 source 工具条与相关状态字段。
   - 新增/调整入口：按指定 source 打开并渲染。
4. 新增 `src/py_h5_data_ui/widgets/h5_source_card.py`
   - 单个 source 的卡片组件（类型、路径、简要信息、打开按钮/选中态）。
   - 支持 dataset 缩略图区域。
   - 支持 parameter 值直出区域（<=5 条）。
5. 修改 `src/py_h5_data_ui/widgets/__init__.py`
   - 导出 `H5SourceCard`。
6. 视情况调整 `src/py_h5_data_ui/services/h5_selectable_source_service.py`
   - 补充字段（例如 `shape`、`dtype`、`preview_frame_hint`）用于 dataset 卡片展示。
   - 补充 parameter 原始值读取/摘要能力（用于“<=5 直出”判断）。
7. 可选新增 `src/py_h5_data_ui/services/h5_source_card_service.py`
   - 将 source 元数据转换为卡片展示模型（包含 value_lines、summary、thumbnail）。
8. 新增或调整测试文件
   - `tests/test_viewer_source_selection_flow.py`（建议）
   - `tests/test_h5_selectable_source_service.py`（若字段扩展）
   - `tests/test_source_card_view_model.py`（建议，覆盖参数值展示阈值逻辑）

## 6. 接口变更计划

### 6.1 信号签名

现状：

1. `ViewerPage.sig_preview_requested = Signal(str)`，仅 `file_path`。

计划：

1. 改为 `Signal(str, str, str)`（`file_path`, `source_path`, `source_kind`）。
2. 或使用轻量 dataclass 作为 payload（可读性更好，改动略大）。

推荐先用多参数信号，后续再抽象 payload。

补充：若需要把 parameter 预览值直接传给右栏卡片，可在 `Viewer` 内部消费，不进入跨页信号，避免主窗口信号过重。

### 6.2 Preview 打开接口

现状：

1. `PreviewPage.open_file(file_path: str)` 内部再做 source 扫描和选择。

计划：

1. 新入口：`open_source(file_path: str, source_path: str, source_kind: str) -> None`
2. 兼容入口：`open_file(file_path: str)` 保留但作为 fallback（使用默认 `/OCT` dataset）。

## 7. Source 卡片信息模型

每张 source 卡片建议展示：

1. `kind`：`dataset` / `parameter`（可用标签区分）。
2. `path`：如 `/OCT`、`/Parameters/Mode`。
3. `attr_key`：parameter 时显示 `@key`。
4. `dataset` 扩展信息：
   - `shape`、`dtype`
   - `thumbnail`（QPixmap，卡片显示）
5. `parameter` 扩展信息：
   - `value_kind`（scalar/list/dict/other）
   - `value_count`（用于 `<=5` 判定）
   - `value_lines`（最多 5 行的已格式化展示文本）
   - `value_summary`（超阈值时显示）

默认排序：`dataset` 在前、`parameter` 在后（保持当前服务行为）。

## 8. 验收标准

1. `Viewer` 页面出现左右双栏；右栏可显示 source 卡片列表。
2. `Preview` 页面不再出现 source 下拉和 reload 按钮。
3. 点击文件卡片 `Open` 后，右栏先显示该文件 source 信息卡片。
4. 默认 source 选择规则生效：优先 `/OCT` dataset，否则首个 dataset，否则首项。
5. `parameter` 当值条目数 `<=5` 时，卡片可直接看到具体值；`>5` 时显示摘要与截断预览。
6. `dataset` source 卡片显示预览图，且不阻塞主界面交互。
7. 预览仍可正常打开，分页/转置/灰度能力不回退。
8. 选择 parameter source 时，`Preview` 进入占位提示，不崩溃。

## 9. 风险与对策

1. 风险：source 数量较多时右栏卡顿。
   - 对策：首版先完成功能；后续加分页或搜索过滤。
2. 风险：信号签名变更引发联动回归。
   - 对策：保留兼容入口并补充信号流测试。
3. 风险：`Preview` 移除 source 后，无法在预览页快速切换 source。
   - 对策：首版接受此约束；后续可加“返回 Viewer 选 source”快捷入口。
4. 风险：dataset 缩略图生成导致 `Open` 响应变慢。
   - 对策：优先显示文本卡片，再异步补图；失败时回退默认占位图。
5. 风险：parameter 值包含大对象或不可序列化对象导致 UI 卡顿。
   - 对策：统一做长度与行数截断，异常时只显示类型摘要。

## 10. 实施阶段（建议）

### M1：Viewer 右栏骨架 + Source 卡片组件

1. 新增 `H5SourceCard` 组件。
2. `ViewerPage` 完成双栏布局与右栏滚动区。
3. 文件 `Open` 时刷新 source 卡片列表（仅展示，不跳转）。
4. 完成 dataset 卡片缩略图渲染（可先同步，后续再异步优化）。
5. 完成 parameter `<=5` 值直出与 `>5` 摘要显示。

### M2：信号链路改造 + Preview 接口切换

1. `sig_preview_requested` 改为带 source 参数。
2. `MainWindow` 改为调用 `PreviewPage.open_source(...)`。
3. 验证 dataset/parameter 两类 source 打开行为。

### M3：清理 Preview 旧 source UI + 回归测试

1. 删除 `Preview` 页 source 工具条与无用状态。
2. 保留并校验分页、转置、灰度策略。
3. 运行单测并补充手工冒烟记录。

## 11. 测试计划

自动化：

1. source 默认选择函数单测（`/OCT` 优先逻辑）。
2. Viewer 打开动作触发顺序测试：
   - 先更新 source 栏状态。
   - 再发预览信号。
3. Preview source-aware 打开测试：
   - dataset 正常渲染。
   - parameter 走占位分支。
4. parameter 值展示阈值测试：
   - 标量、list、dict 在 `<=5` 时直出。
   - `>5` 时进入摘要模式。
5. dataset 缩略图测试：
   - 2D/3D/4D 输入都能得到可显示预览（失败时回退占位图）。

手工冒烟：

1. 扫描目录后，点击不同文件，右栏 source 卡片随之切换。
2. 点击 `Open` 后能进入 `Preview` 且文件与 source 对应正确。
3. parameter 少量值可直接读到；大量值仅显示摘要。
4. dataset 卡片可见缩略图，且滚动不卡顿。
5. 小窗口宽度下布局不重叠，滚动区可用。
