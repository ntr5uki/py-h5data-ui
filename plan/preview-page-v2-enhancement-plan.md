# Preview 页增强计划（V2）

更新时间：2026-02-27  
状态：Draft（仅规划，未开始实现）

## Design Plan

### 1. Goal and scope

目标：在现有 `Preview` 页基础上，完成以下增强，并保持主流程稳定（`Viewer -> Preview`）。

In Scope：

1. 功能1：新增“转置显示”开关，影响显示方向，不改变原始数据。
2. 功能2：新增灰度初始化策略：
   - `Auto` 模式。
   - 两个百分位输入（`x%`、`y%`）作为当前显示数据上下阈值。
   - 阈值仅影响 `pyqtgraph` 显示映射，不做数据重新归一化。
3. 功能3：`dataset` 输入从 `LineEdit` 改为下拉框，列出 H5 中可选项：
   - 数据集（`dataset`）。
   - 参数项（`parameter`，先占位，不渲染图像）。
4. 调整1：`Preview` 页移除无用 title/description 占位，尽量把垂直空间留给图像显示区。

Out of Scope（本轮不做）：

1. 参数项的实际可视化渲染（仅占位提示）。
2. 自动播放、伪彩、窗宽窗位模板管理。
3. 灰度参数持久化到配置文件。

假设与默认值（为避免实现阶段再决策）：

1. 百分位默认值：`x=1`，`y=99`。
2. `Auto` 默认开启。
3. 参数项范围定义为：H5 内所有属性（`attrs`），以 “参数项” 展示；数据集仍按路径展示。
4. 下拉默认优先选择 `/OCT`（若存在）；否则选择第一个数据集项。

### 2. Chosen layout pattern and why

采用“紧凑工具栏 + 主画布”的单页模式（保持 `MSFluentWindow` 导航结构不变）：

1. 顶部保留两行紧凑控制区：
   - 数据源行：来源下拉 + Reload。
   - 显示行：Transpose + GrayMode(Auto/Manual) + X% + Y% + Apply + 分页控件。
2. 下方主体为最大化图像区（`pyqtgraph.ImageView`）。
3. `Preview` 页隐藏 `BasePage` 头部标题区，减少无效留白。

原因：

1. 当前交互全部围绕“单文件预览”展开，不需要多层布局。
2. 预览体验瓶颈在可视面积，优先让图像区占比最大。
3. 保持现有路由和窗口骨架，降低回归风险。

### 3. Screen list and responsibilities

1. `MainWindow`（不改路由）：继续负责 `Viewer` 到 `Preview` 跳转。
2. `ViewerPage`（不改职责）：继续发出 `sig_preview_requested(file_path)`。
3. `PreviewPage`（本轮核心改造）：
   - 管理数据源下拉（dataset + parameter）。
   - 管理转置与灰度阈值显示策略。
   - 处理 dataset 渲染与 parameter 占位状态切换。
4. `BasePage`（轻量改造）：
   - 支持页级隐藏 header（title/description）。

### 4. Input sheet（requirements normalized）

1. Goal：
   - 让预览页更可控（方向、灰度阈值）且更省空间。
   - 让数据源选择从手输路径升级为可发现的下拉选择。
2. Screens：
   - 仅涉及 `Preview` 页面布局与交互增强。
3. Core interactions：
   - 选择来源项 -> dataset 渲染或 parameter 占位。
   - 翻页时保持当前显示策略（transpose + level）。
   - 修改灰度策略后实时应用到当前帧。
4. Data volume and constraints：
   - 数据量中到大；帧切换必须保持 UI 流畅。
   - 需要分页（已存在）。
   - 异步扫描来源项可先不引入，首版同步读取（单文件内遍历通常可接受）。
5. Scope：
   - 见第 1 节 In Scope/Out of Scope。
6. Acceptance：
   - 见第 7 节验收标准。

### 5. Component mapping table

| Requirement | Chosen component | Doc URL | Example path | Adaptation notes |
|---|---|---|---|---|
| 数据源下拉选择（dataset/parameter） | `ComboBox` | https://qfluentwidgets.com/zh/pages/components/combobox/ | https://github.com/zhiyiYo/PyQt-Fluent-Widgets/tree/PySide6/examples/basic_input | 项文本增加前缀标识：`[D]`/`[P]`，并保存 item metadata |
| 灰度百分位输入 | `SpinBox`（0-100） | https://pyqt-fluent-widgets.readthedocs.io/zh-cn/stable/autoapi/qfluentwidgets/components/widgets/spin_box/ | https://github.com/zhiyiYo/PyQt-Fluent-Widgets/tree/PySide6/examples/basic_input | 先用整数百分位，后续若要小数再升级 `DoubleSpinBox` |
| Auto/Manual 模式切换 | `ComboBox`（`Auto`,`Manual`） | https://qfluentwidgets.com/zh/pages/components/combobox/ | https://github.com/zhiyiYo/PyQt-Fluent-Widgets/tree/PySide6/examples/basic_input | 选 `Auto` 时禁用 `x%/y%` 输入 |
| 非阻塞错误提示 | `InfoBar` | https://qfluentwidgets.com/zh/pages/components/infobar/ | https://github.com/zhiyiYo/PyQt-Fluent-Widgets/tree/PySide6/examples/status_info | 输入非法、数据源不可读、参数占位提示均使用 |
| 图像显示与阈值映射 | `pyqtgraph.ImageView` + `ImageItem.setLevels()` | https://pyqtgraph.readthedocs.io/en/latest/api_reference/widgets/imageview.html | https://github.com/pyqtgraph/pyqtgraph/tree/master/pyqtgraph/examples | 只调整显示 levels，不改 `numpy` 原数据 |
| 主窗口导航骨架（保持不变） | `MSFluentWindow` | https://pyqt-fluent-widgets.readthedocs.io/zh-cn/latest/autoapi/qfluentwidgets/window/fluent_window/index.html | https://github.com/zhiyiYo/PyQt-Fluent-Widgets/tree/PySide6/examples/window/ms_fluent_window | 不改路由，仅改 `Preview` 页面内容 |

### 6. Interaction and behavior specification

#### 6.1 功能1：转置显示

1. 新增 `Transpose` 开关（默认关闭）。
2. 渲染时：
   - 关闭：显示 `frame`。
   - 开启：显示 `frame.T`。
3. 转置仅影响显示，不回写控制器 volume，不影响页码逻辑。

#### 6.2 功能2：灰度初始化 + Auto + 百分位阈值

1. 新增 `Gray Mode`：`Auto` / `Manual`。
2. 新增 `x%`、`y%` 输入框，范围 `0..100`。
3. `Manual` 模式：
   - 从“当前显示帧”计算百分位：
     - `low = percentile(frame, x)`
     - `high = percentile(frame, y)`
   - 调用 `ImageItem.setLevels((low, high))`。
4. `Auto` 模式：
   - 使用 pyqtgraph 自动 levels（或等价的 min/max levels）。
5. 约束：
   - 若 `x >= y`，阻止应用并提示错误。
   - 若 frame 为空或常量帧导致上下限无效，降级为 `Auto` 并提示。
6. 渲染触发点：
   - 打开文件成功后。
   - Reload 成功后。
   - 翻页后。
   - 切换转置状态后。
   - 点击 Apply 或模式切换后。

#### 6.3 功能3：dataset 改为下拉，包含 dataset + parameter

1. 打开文件后，读取可选来源项并刷新下拉框。
2. 下拉项类型：
   - `dataset`：H5 内所有 `h5py.Dataset` 路径。
   - `parameter`：H5 节点属性项（`attrs`），显示为 `path@attr_key`。
3. 选择行为：
   - 选中 `dataset`：按当前流程加载并渲染。
   - 选中 `parameter`：进入占位视图，显示“参数预览待实现”及选中键名。
4. Reload 行为：
   - 对 `dataset`：重新加载并渲染。
   - 对 `parameter`：刷新占位文本，不调用图像加载。

#### 6.4 调整1：Preview 页去 title，释放空间

1. `Preview` 页隐藏 `BasePage` 头部（title + description）。
2. `Preview` 页边距改为紧凑值（例如 `12,12,12,12`），保持其它页面不变。
3. 在状态文本上保留最小可用信息（文件路径、当前模式、错误摘要）。

### 7. Risks and mitigations

1. 风险：H5 节点过多导致下拉过长、首开延迟。
   - 对策：首版保持全量，后续再加搜索过滤；先按类型分组排序（dataset 在前）。
2. 风险：参数项定义歧义（group attrs / dataset attrs / Parameters 子树）。
   - 对策：首版统一使用“全 attrs”；显示格式固定为 `path@attr`，避免二义性。
3. 风险：灰度百分位在噪声帧上波动明显。
   - 对策：保留 `Auto` 一键回退；并在状态栏显示当前 levels 来源（Auto/Manual）。
4. 风险：页面压缩后控件拥挤（小屏）。
   - 对策：两行工具栏，关键按钮固定宽度，分页控件靠右。

### 8. Acceptance criteria

1. 功能1：
   - 开关转置后，图像行列方向变化可见；再次关闭可恢复。
2. 功能2：
   - `Auto` 可生效。
   - `Manual` 下修改 `x/y` 并 Apply 后，图像灰度映射变化可见。
   - 输入非法（`x>=y`）有 `InfoBar` 提示且不崩溃。
   - 数据本体不被归一化重写（仅显示 levels 改变）。
3. 功能3：
   - 下拉中可看到 dataset 和 parameter 两类条目。
   - 选 dataset 可正常显示图像。
   - 选 parameter 时显示占位，不报错退出。
4. 调整1：
   - `Preview` 页 header 不再占用空间，图像区域高度明显增加。
5. 回归：
   - `Viewer -> Preview` 跳转仍可用。
   - 翻页按钮、SpinBox、左右键逻辑不回退。

## Code Plan

### 1. File tree

计划修改/新增如下：

1. 修改 `src/py_h5_data_ui/pages/base_page.py`
2. 修改 `src/py_h5_data_ui/pages/preview_page.py`
3. 新增 `src/py_h5_data_ui/services/h5_selectable_source_service.py`
4. 修改 `src/py_h5_data_ui/services/__init__.py`
5. 新增 `tests/test_h5_selectable_source_service.py`
6. 新增 `tests/test_preview_display_policy.py`（纯逻辑，不依赖 Qt 事件循环）

### 2. Public interfaces to add or change

1. `BasePage`（调整）
   - 新增可选参数：`show_header: bool = True`
   - 新增可选参数：`compact_margins: tuple[int, int, int, int] | None = None`
2. 新增 `H5SelectableSource`（dataclass）
   - 字段：`kind`（`dataset`/`parameter`）、`path`、`attr_key`、`display_text`
3. 新增服务函数：
   - `list_h5_selectable_sources(file_path: str | Path) -> list[H5SelectableSource]`
4. `PreviewPage`（调整）
   - UI 控件：`source_combo`, `gray_mode_combo`, `low_pct_spin`, `high_pct_spin`, `apply_levels_button`, `transpose_toggle`
   - 新增方法：
     - `_refresh_sources_for_file(file_path: str) -> None`
     - `_on_source_changed(index: int) -> None`
     - `_apply_display_policy(frame: np.ndarray) -> None`
     - `_render_parameter_placeholder(source: H5SelectableSource) -> None`

### 3. Initialization and data flow sequence

1. `Viewer` 发起 `open_file(file_path)`。
2. `PreviewPage.open_file`：
   - 保存当前文件路径。
   - 调用 `list_h5_selectable_sources()` 刷新下拉。
   - 选择默认项（优先 `/OCT` dataset）。
3. 用户选择来源项：
   - `dataset` -> 调用 `PreviewSessionController.open_file(..., dataset_path=...)` -> `_render_current_frame()`
   - `parameter` -> `clear_volume()` + 占位文本
4. `_render_current_frame()`：
   - 获取 frame -> 应用 transpose -> `image_view.setImage(..., autoLevels=False)`。
   - 根据灰度模式应用 levels（Auto/Manual）。
5. 翻页与快捷键：
   - 继续复用当前 `PreviewSessionController`。
   - 每次页变更都复用第 4 步显示策略。

### 4. Error handling strategy

1. H5 来源遍历失败：
   - `InfoBar.error` + 保持占位态。
2. 无 dataset 但有 parameter：
   - 默认进入 parameter 占位态，提示“当前文件无可渲染数据集”。
3. 百分位非法：
   - `x>=y` 或超范围时直接提示并拒绝应用。
4. 参数项占位：
   - `InfoBar.info`（一次性）+ 状态文本说明“后续实现参数展示”。
5. 渲染异常（文件损坏、读取失败）：
   - 延续现有 `Open failed / Reload failed` 处理路径。

### 5. Test scenarios

自动化（行为逻辑）：

1. `tests/test_h5_selectable_source_service.py`
   - 能同时枚举 dataset 与 attrs 参数项。
   - 路径与显示文本格式正确（`path@attr`）。
2. `tests/test_preview_display_policy.py`
   - transpose 开关输出形状正确。
   - `Manual(x,y)` 计算 levels 正确。
   - `x>=y` 触发异常或返回错误状态。
   - 常量帧降级策略正确。

手工烟测（UI）：

1. 打开 3D dataset，翻页可用，转置后仍可翻页。
2. `Auto/Manual` 切换后图像灰度变化可见。
3. 选择 parameter 条目后进入占位，界面稳定。
4. `Preview` 页头部消失，图像区变大。

### 6. Rollout order

1. 第一步：改 `BasePage` 支持 `Preview` 隐藏 header（纯布局，低风险）。
2. 第二步：在 `PreviewPage` 增加转置与灰度策略控件，先接到当前 dataset 流程。
3. 第三步：新增 H5 来源枚举服务，替换 dataset 输入为下拉。
4. 第四步：接入 parameter 占位分支。
5. 第五步：补测试、回归、更新 `README/spec checklist`。

### 7. Minimal runnable skeleton requirement

本次是增量改造，不新增入口程序；要求每一步都可独立运行：

1. 入口文件：`main.py` 不改启动方式。
2. 主窗口：`src/py_h5_data_ui/main_window.py` 路由不改。
3. 页面模块：`src/py_h5_data_ui/pages/preview_page.py` 每个阶段保持可打开、可回退占位。
4. 测试命令：`uv run python -m unittest discover -s tests -v` 全通过后再进入下一步。

