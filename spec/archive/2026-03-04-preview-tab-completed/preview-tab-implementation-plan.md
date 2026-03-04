# Preview 独立页改造实施计划

更新时间：2026-02-26  
状态：Approved for implementation

## 1. 目标与范围

### 1.1 目标

将当前“在 `Viewer` 页点击 `Open` 后弹出外部 `ImagePlotter` 窗口”的方式，改造为：

1. 新增独立导航页 `Preview`（与 `Home/Viewer/Config` 同级）。
2. `Open` 后自动切换到 `Preview` 页进行内嵌预览。
3. 对三维（多帧）图像提供页切换能力。

### 1.2 In Scope

1. 新增 `Preview` 页面和导航入口。
2. `Viewer` 页面只负责扫描与发出“预览请求”。
3. 内嵌 `pyqtgraph` 图像渲染。
4. 翻页交互：上一页、下一页、`SpinBox`、左右方向键。
5. 统一异常提示与页面状态文本。

### 1.3 Out of Scope

1. 自动播放（play/pause）与速度控制。
2. 预览参数持久化到配置文件。
3. 复杂图像增强（伪彩、窗宽窗位策略配置等）。
4. 立即删除 `octploter` 依赖（依赖清理另开任务）。

## 2. 页面与路由方案

## 2.1 路由键

1. `home`
2. `viewer`
3. `preview`
4. `config`

### 2.2 页面职责

1. `Home`：保持现状。
2. `Viewer`：目录扫描、卡片展示、发起预览请求，不再承载图像显示。
3. `Preview`：文件加载、dataset 切换、图像渲染、页切换。
4. `Config`：保持当前缩略图 dataset 配置逻辑。

## 3. 关键交互与行为定义

### 3.1 卡片打开行为

1. 用户在 `Viewer` 卡片点击 `Open`。
2. `ViewerPage` 发出信号 `sig_preview_requested(file_path)`。
3. `MainWindow` 接收信号后调用 `switchTo(preview_page)`。
4. 切换完成后调用 `preview_page.open_file(file_path)` 加载图像。

### 3.2 翻页行为（0-based）

1. UI 页码显示为 `0..N-1`（按已确认偏好）。
2. `SpinBox` 范围为 `0` 到 `N-1`。
3. `Prev` 在页码 `0` 时禁用；`Next` 在页码 `N-1` 时禁用。
4. 左右方向键分别等价于 `Prev/Next`。
5. 二维图像（仅 1 帧）时禁用翻页控件，页码固定 `0`。

### 3.3 dataset 交互

1. `Preview` 页提供 dataset 输入框，默认 `/OCT`。
2. 用户可回车或点击 Reload 重新加载当前文件。
3. 输入为空时回退默认 `/OCT`。

## 4. 模块边界与接口变更

### 4.1 新增模块

1. `src/py_h5_data_ui/pages/preview_page.py`
2. `src/py_h5_data_ui/controllers/preview_session_controller.py`
3. `tests/test_preview_session_controller.py`

### 4.2 修改模块

1. `src/py_h5_data_ui/main_window.py`
2. `src/py_h5_data_ui/pages/viewer_page.py`
3. `src/py_h5_data_ui/pages/__init__.py`
4. `src/py_h5_data_ui/controllers/__init__.py`
5. `README.md`（行为说明）

### 4.3 公开接口（新增/调整）

1. `ViewerPage.sig_preview_requested = Signal(str)`  
   用于发出预览请求文件路径。
2. `PreviewPage.open_file(file_path: str) -> None`  
   由主窗口调用，打开目标文件。
3. `PreviewPage.reload_current() -> None`  
   在 dataset 变化后重新加载当前文件。
4. `PreviewSessionController`  
   负责预览状态、页码边界、帧访问，作为可测试业务内核。

## 5. 数据流与渲染方案

### 5.1 数据流

1. `PreviewPage` 调用 `load_viewer_volume(file_path, dataset_path)`。
2. 服务层统一输出 `numpy.ndarray`，shape 为 `[frames, height, width]`。
3. `PreviewSessionController` 保存 volume 与 current_page。
4. `PreviewPage` 渲染 `current_frame` 到 `pyqtgraph.ImageView`。

### 5.2 渲染策略

1. 使用内嵌 `pyqtgraph.ImageView`。
2. 每次翻页执行 `setImage(current_frame, autoLevels=False)`。
3. 首次加载或切换文件时重置页码到 `0`。

## 6. 错误处理策略

1. 失败类型覆盖：
   - `FileNotFoundError`
   - `KeyError`（dataset 不存在）
   - `OSError`（H5 读取异常）
   - `ValueError`（空数据/维度异常）
2. 表现形式：
   - `InfoBar.error` 展示短错误摘要
   - 页面状态标签显示详细错误
   - 预览区进入占位态，不崩溃
3. 无当前文件时点击 Reload：
   - 显示 `InfoBar.warning`，提示先从 Viewer 打开文件

## 7. 测试与验收

### 7.1 自动化测试

1. 保留并继续通过：`tests/test_services.py`
2. 新增：`tests/test_preview_session_controller.py`，至少覆盖：
   - 3D 载入后页数正确
   - `set_page` 越界夹紧
   - `step(+1/-1)` 边界行为
   - 2D 数据归一到 1 帧
   - dataset 缺失异常路径

### 7.2 手工烟测

1. `Viewer` 点击 `Open` 后自动切换 `Preview`。
2. 三维图像可按钮翻页、SpinBox 翻页、左右键翻页。
3. 二维图像翻页控件禁用。
4. dataset 错误时给出可读错误提示且界面不崩溃。

## 8. 实施顺序

1. 新增 `PreviewSessionController` 与单元测试。
2. 新增 `PreviewPage`（先搭 UI，再接数据）。
3. 改造 `ViewerPage` 为“发信号，不弹外部窗口”。
4. 改造 `MainWindow` 注册 `Preview` 并打通跳转。
5. 更新文档与验收记录。

## 9. 默认值与假设

1. 页码显示为 `0-based`。
2. dataset 默认路径为 `/OCT`。
3. 当前阶段不提供外部 `ImagePlotter` 打开入口。
4. 当前阶段不做自动播放和配置持久化扩展。

## 10. 参考映射

1. `MSFluentWindow`：
   https://pyqt-fluent-widgets.readthedocs.io/zh-cn/latest/autoapi/qfluentwidgets/window/fluent_window/index.html
2. `MSFluentWindow` 示例：
   https://github.com/zhiyiYo/PyQt-Fluent-Widgets/tree/PySide6/examples/window/ms_fluent_window
3. `LineEdit`：
   https://qfluentwidgets.com/zh/pages/components/lineedit/
4. `InfoBar`：
   https://qfluentwidgets.com/zh/pages/components/infobar/
5. `SpinBox`：
   https://pyqt-fluent-widgets.readthedocs.io/zh-cn/stable/autoapi/qfluentwidgets/components/widgets/spin_box/
6. `pyqtgraph.ImageView`：
   https://pyqtgraph.readthedocs.io/en/latest/api_reference/widgets/imageview.html
