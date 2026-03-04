# Preview 页增强 V2 代码生成规范（Spec）

更新时间：2026-03-02  
状态：Ready for code generation  
来源计划：`plan/preview-page-v2-enhancement-plan.md`

## Design Plan

### 1. Goal and scope

目标：在现有 `Viewer -> Preview` 主流程不回退的前提下，增强 `Preview` 页的可控性（转置、灰度策略）与可用性（可发现数据源下拉），并释放垂直空间给图像区域。

In Scope：

1. 新增转置显示开关，仅影响渲染方向，不修改原始数据。
2. 新增灰度显示策略：
   - `GrayMode = Auto | Manual`
   - `Manual` 支持百分位阈值输入 `x%/y%`（默认 `1/99`）。
   - **百分位计算方式**：基于当前帧所有像素灰度值的统计百分位（`np.percentile`），而非线性映射。
   - **Manual 模式行为**：用户点击 Apply 后，根据当前帧计算出**绝对灰度值范围**（如 `low=1000, high=65030`），后续翻页时保持此绝对范围不变，直到用户再次点击 Apply 重新计算。
   - 阈值仅影响显示映射（`ImageItem.setLevels`），不写回 `numpy` 数据。
3. 将 `dataset` 文本输入升级为来源下拉，来源包含两类：
   - `dataset`（可渲染）
   - `parameter`（本期仅占位，不渲染图像）
4. `Preview` 页隐藏 `BasePage` 头部（title/description），并使用紧凑边距。

Out of Scope：

1. parameter 的真实可视化组件。
2. 自动播放、伪彩、窗宽窗位模板管理。
3. 灰度参数持久化到配置文件。
4. H5 来源异步扫描（本期保持同步遍历）。

默认值与假设（锁定实现）：

1. 百分位默认：`x=1`，`y=99`。
2. Gray Mode 默认：`Auto`。
3. **Manual 模式灰度范围锁定**：Apply 后计算的绝对灰度值 `(low_level, high_level)` 缓存于 `PreviewPage`，翻页时直接复用，不重新计算。切换 dataset 或切回 Auto 时清除缓存。
3. 来源下拉默认优先：`/OCT` dataset > 第一个 dataset > 第一个 parameter。
4. parameter 定义范围：H5 文件内所有节点 `attrs`，展示格式固定为 `path@attr`。

### 2. Chosen layout pattern and why

布局模式：保持现有 `MSFluentWindow` 路由结构（`home/viewer/preview/config`），仅改 `Preview` 页内部为"两行紧凑工具栏 + 主图像画布"。

结构：

1. 第一行（来源行）：`Source ComboBox` + `Reload`。
2. 第二行（显示行）：`Transpose` + `GrayMode` + `x%` + `y%` + `Apply` + 翻页控件。
3. 主体：`pyqtgraph.ImageView` 最大化显示。
4. 状态区：最小必要信息（文件路径、模式、错误摘要）。

原因：

1. 当前交互均围绕单文件预览，单页紧凑布局最直接。
2. 瓶颈是图像可视面积，隐藏 header 可直接提升有效空间。
3. 路由不变可降低回归风险。

### 3. Screen list and responsibilities

1. `MainWindow`：保持现有路由与信号连接，不新增导航页，不改 route key。
2. `ViewerPage`：保持发出 `sig_preview_requested(file_path)` 的职责不变。
3. `BasePage`：新增可选 header 隐藏与紧凑边距能力，供 `PreviewPage` 使用。
4. `PreviewPage`：本期核心改造，负责：
   - 来源下拉管理（dataset/parameter）
   - 显示策略管理（transpose + gray mode + percentiles）
   - dataset 渲染与 parameter 占位切换
   - 翻页行为与显示策略复用

### 4. Component mapping table

| Requirement | Chosen component | Doc URL | Example path | Adaptation notes |
|---|---|---|---|---|
| 主窗口导航骨架（保持不变） | `MSFluentWindow` | https://pyqt-fluent-widgets.readthedocs.io/zh-cn/latest/autoapi/qfluentwidgets/window/fluent_window/index.html | https://github.com/zhiyiYo/PyQt-Fluent-Widgets/tree/PySide6/examples/window/ms_fluent_window | 仅改 `Preview` 页内容，不改路由注册 |
| 来源下拉（dataset/parameter） | `ComboBox` | https://qfluentwidgets.com/zh/pages/components/combobox/ | https://github.com/zhiyiYo/PyQt-Fluent-Widgets/tree/PySide6/examples/basic_input | 显示文本前缀 `[D]`/`[P]`，并保存 metadata |
| 转置开关 | `SwitchButton` | https://qfluentwidgets.com/zh/pages/components/switchbutton/ | https://github.com/zhiyiYo/PyQt-Fluent-Widgets/tree/PySide6/examples/basic_input | 默认关闭；切换后立即重渲染当前帧 |
| 灰度模式选择 | `ComboBox`（`Auto`,`Manual`） | https://qfluentwidgets.com/zh/pages/components/combobox/ | https://github.com/zhiyiYo/PyQt-Fluent-Widgets/tree/PySide6/examples/basic_input | `Auto` 时禁用 `x%/y%` 与 `Apply` |
| 百分位输入 | `SpinBox`（0..100） | https://pyqt-fluent-widgets.readthedocs.io/zh-cn/stable/autoapi/qfluentwidgets/components/widgets/spin_box/ | https://github.com/zhiyiYo/PyQt-Fluent-Widgets/tree/PySide6/examples/basic_input | 首版使用整数百分位 |
| 非阻塞提示 | `InfoBar` | https://qfluentwidgets.com/zh/pages/components/infobar/ | https://github.com/zhiyiYo/PyQt-Fluent-Widgets/tree/PySide6/examples/status_info | 非法输入、来源读取失败、parameter 占位提示统一走 InfoBar |
| 图像渲染与 levels | `pyqtgraph.ImageView` + `ImageItem.setLevels` | https://pyqtgraph.readthedocs.io/en/latest/api_reference/widgets/imageview.html | https://github.com/pyqtgraph/pyqtgraph/tree/master/pyqtgraph/examples | 仅调整显示 levels，不修改原始数组 |

### 5. Risks and mitigations

1. 风险：H5 节点太多导致下拉过长、首次读取慢。  
   对策：首版全量同步，固定排序（dataset 在前）；后续迭代再加筛选。
2. 风险：parameter 范围歧义（group attrs/dataset attrs）。  
   对策：首版统一"全 attrs"，格式固定 `path@attr`。
3. 风险：噪声帧下 manual 百分位波动明显。  
   对策：保留 `Auto` 快速回退，并标注当前模式状态。
4. 风险：小屏下两行工具栏拥挤。  
   对策：关键按钮固定宽度，翻页控件右对齐，状态文本单行摘要。

### 6. Acceptance criteria

1. 转置开关：
   - 开启后图像方向变化可见，关闭后恢复；
   - 页码逻辑与 frame 顺序不改变。
2. 灰度策略：
   - `Auto` 可生效；
   - `Manual` 下修改 `x/y` 并 `Apply` 后映射变化可见；
   - **Apply 后翻页保持灰度范围**：如基于 `[2,:,:]` 计算得 `(1000, 65030)`，切换到 `[3,:,:]`、`[4,:,:]` 时显示范围仍为 `(1000, 65030)`；
   - `x>=y` 时弹 `InfoBar` 且不崩溃；
   - 数据本体不被修改（仅显示 levels 变化）。
3. 来源下拉：
   - 可看到 dataset/parameter 两类条目；
   - 选 dataset 可正常渲染；
   - 选 parameter 显示占位，不触发图像加载异常。
4. 页面空间：
   - `Preview` header 隐藏成功；
   - 图像区高度明显增加。
5. 回归：
   - `Viewer -> Preview` 跳转可用；
   - Prev/Next/SpinBox/左右键逻辑不回退。

## Code Plan

### 1. File tree

本期目标文件边界（按增量改造）：

1. 修改 `src/py_h5_data_ui/pages/base_page.py`
2. 修改 `src/py_h5_data_ui/pages/preview_page.py`
3. 新增 `src/py_h5_data_ui/services/h5_selectable_source_service.py`
4. 修改 `src/py_h5_data_ui/services/__init__.py`
5. 新增 `tests/test_h5_selectable_source_service.py`
6. 新增 `tests/test_preview_display_policy.py`

### 2. Public interfaces or classes or functions to add

#### 2.1 `BasePage`（扩展）

构造函数新增参数：

```python
class BasePage(QWidget):
    def __init__(
        self,
        route_key: str,
        title: str,
        description: str,
        parent: QWidget | None = None,
        show_header: bool = True,
        compact_margins: tuple[int, int, int, int] | None = None,
    ) -> None: ...
```

行为约束：

1. `show_header=False` 时不占据标题区布局空间（不是仅隐藏文字）。
2. `compact_margins` 仅作用当前页面，默认保持现有边距（兼容旧页）。

#### 2.2 `H5SelectableSource`（新增）

```python
from dataclasses import dataclass
from typing import Literal

@dataclass(frozen=True, slots=True)
class H5SelectableSource:
    kind: Literal["dataset", "parameter"]
    path: str
    attr_key: str | None
    display_text: str
```

字段约束：

1. `dataset` 条目：`attr_key is None`。
2. `parameter` 条目：`attr_key` 非空。
3. `display_text`：
   - dataset：`[D] {path}`
   - parameter：`[P] {path}@{attr_key}`

#### 2.3 来源枚举服务（新增）

```python
def list_h5_selectable_sources(file_path: str | Path) -> list[H5SelectableSource]:
    ...
```

实现约束：

1. 文件不存在抛 `FileNotFoundError`。
2. H5 打开失败抛 `OSError`（附带简要上下文）。
3. 遍历规则：
   - 所有 `h5py.Dataset` 生成 dataset 条目。
   - 所有节点 `attrs`（group + dataset）生成 parameter 条目。
4. 排序规则：dataset 在前，parameter 在后；同类按 `display_text` 升序。
5. 路径标准化：统一前导 `/` 形式。

#### 2.4 `PreviewPage`（扩展）

新增或替换控件字段：

1. `source_combo`
2. `gray_mode_combo`
3. `low_pct_spin`
4. `high_pct_spin`
5. `apply_levels_button`
6. `transpose_toggle`

新增方法：

```python
def _refresh_sources_for_file(self, file_path: str) -> None: ...
def _on_source_changed(self, index: int) -> None: ...
def _apply_display_policy(self, frame: np.ndarray) -> None: ...
def _render_parameter_placeholder(self, source: H5SelectableSource) -> None: ...
```

内部状态建议（减少分支耦合）：

1. `_current_sources: list[H5SelectableSource]`
2. `_selected_source: H5SelectableSource | None`
3. `_gray_mode: Literal["auto", "manual"]`
4. `_transpose_enabled: bool`
5. `_manual_levels: tuple[float, float] | None`  # Manual 模式下缓存的绝对灰度范围，Apply 时写入，Auto/切换 dataset 时清空

### 3. Initialization and data flow sequence

1. `ViewerPage` 发出 `sig_preview_requested(file_path)`（现有逻辑保持）。
2. `MainWindow._open_preview_for_file(file_path)` 切页后调用 `PreviewPage.open_file(file_path)`（现有逻辑保持）。
3. `PreviewPage.open_file`：
   - 缓存当前 `file_path`
   - `_refresh_sources_for_file(file_path)` 填充下拉
   - 选择默认来源（`/OCT` dataset 优先）
   - 触发 `_on_source_changed()`
4. `_on_source_changed`：
   - 若 `dataset`：`_session.open_file(..., dataset_path=selected.path)` -> `_render_current_frame()`
   - 若 `parameter`：`_session.clear_volume()` -> `_render_parameter_placeholder()`
5. `_render_current_frame`：
   - 读取当前帧
   - 应用 transpose（`frame` 或 `frame.T`）
   - `image_view.setImage(transformed, autoLevels=False)`
   - `_apply_display_policy(transformed)`：
     - 若 `Auto`：`levels = (np.min(frame), np.max(frame))` 或 pyqtgraph 自动
     - 若 `Manual` 且 `_manual_levels` 已缓存：直接使用缓存值
     - 若 `Manual` 且无缓存（首次或刚切换）：暂用 Auto，等待用户 Apply
6. 翻页、Reload、转置切换、灰度模式切换、Apply 点击：
   - 全部走统一重渲染路径，避免策略散落。
7. Apply 点击：
   - 读取当前帧，计算 `low = np.percentile(frame, x)`，`high = np.percentile(frame, y)`
   - 缓存 `_manual_levels = (low, high)`
   - 调用 `_apply_display_policy()` 应用新范围
8. 切换 dataset（`_on_source_changed`）：
   - 清空 `_manual_levels = None`，避免跨 dataset 复用不合理范围

### 4. Error handling strategy

1. 来源枚举失败：`InfoBar.error` + 保持占位态。
2. 无 dataset 但有 parameter：默认进入 parameter 占位，提示"当前文件无可渲染数据集"。
3. 百分位非法（`x>=y`）：`InfoBar.warning`，拒绝应用，保留上一次有效显示。
4. 常量帧或异常帧（上下限不可用）：降级到 `Auto` 并提示一次。
5. parameter 选中：`InfoBar.info`（一次性）+ 状态栏说明"参数预览待实现"。
6. 文件读取错误：沿用现有 `Open failed / Reload failed` 路径，不引入阻塞弹窗。

### 5. Test scenarios (smoke plus behavior)

自动化（`unittest`）：

1. `tests/test_h5_selectable_source_service.py`
   - 同时枚举 dataset 与 attrs；
   - `display_text` 格式正确；
   - dataset/parameter 排序规则正确；
   - 异常路径：文件不存在、无效 H5。
2. `tests/test_preview_display_policy.py`（纯逻辑，无 Qt 事件循环）
   - transpose 形状变换正确；
   - manual 百分位计算正确（使用 `np.percentile`）；
   - `x>=y` 正确拒绝；
   - 常量帧正确降级为 auto；
   - **缓存复用测试**：Apply 后切换帧，验证 levels 不变。

手工烟测：

1. 打开 3D dataset 可翻页，转置后仍可翻页。
2. Auto/Manual 切换后灰度映射变化可见。
3. 选择 parameter 后进入占位，不报错退出。
4. Preview 页隐藏 header 后图像区变大。
5. 左右键翻页在文本输入聚焦时不误触发。

### 6. Rollout order

1. 第一步：改 `BasePage` 支持 `show_header/compact_margins`（低风险布局变更）。
2. 第二步：改 `PreviewPage` UI（新增控件但先不接来源服务）。
3. 第三步：实现 `h5_selectable_source_service` 并接入 `source_combo`。
4. 第四步：接入 parameter 占位分支与 display policy 统一渲染路径。
5. 第五步：补测试与回归，更新文档索引。

### 7. Minimal runnable code block requirement

每一步都必须保持可运行：

1. 入口：`main.py` 启动方式不变。
2. 主窗口：`src/py_h5_data_ui/main_window.py` 路由与信号链不变。
3. 页面：`src/py_h5_data_ui/pages/preview_page.py` 任一中间态都可打开页面（即使显示占位）。
4. 通过命令：`uv run python -m unittest discover -s tests -v` 后再推进下一步。

## Code Generation Constraints (执行约束)

1. 不修改现有 route key：`home/viewer/preview/config`。
2. 不引入异步来源扫描；首版保持同步读取。
3. 不删除现有翻页交互（按钮、SpinBox、左右键）。
4. 不在本期引入持久化配置迁移。
5. 新增逻辑优先纯函数化，便于 `unittest` 覆盖。

## Generation Checklist (用于逐步提交)

1. 提交 1：`BasePage` 可选 header/margins，现有页面回归通过。
2. 提交 2：`PreviewPage` 控件骨架完成，旧功能可用。
3. 提交 3：来源枚举服务 + 下拉接入 + 默认项策略完成。
4. 提交 4：灰度策略与转置策略全触发点接入。
5. 提交 5：新增测试通过，手工烟测记录完成。
