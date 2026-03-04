## PY h5-data UI

桌面工具，基于 `PySide6 + QFluentWidgets`，用于扫描本地 H5 文件并在应用内完成图像预览。

### 先阅读

1. `spec/README.md`
2. `spec/archive/2026-03-04-preview-tab-completed/preview-tab-implementation-plan.md`
3. `spec/archive/2026-03-04-preview-tab-completed/preview-tab-implementation-checklist.md`

### 当前状态

1. `Viewer` 页已完成扫描与卡片渲染，点击 `Open` 会发起预览请求。
2. `Preview` 独立导航页已接入，主窗口会自动切换并加载目标 H5 数据集。
3. `Preview` 页支持 dataset 输入、`Reload`、`Prev/Next`、`SpinBox`、左右方向键翻页。
4. `Config` 页缩略图主/备 dataset 配置与持久化保持可用。

### 已实现能力

1. Viewer 页支持目录选择、递归扫描、卡片渲染。
2. 卡片支持缩略图主/备 dataset 回退（默认 `/HD` -> `/OCT`）。
3. Config 页支持主/备 dataset 配置并持久化到 `~/.py_h5_data_ui/settings.json`。
4. 卡片点击 `Open` 后自动跳转 `Preview` 页并内嵌渲染数据（默认 dataset `/OCT`）。
5. 三维数据支持页码翻页；二维单帧数据自动禁用翻页控件。
6. dataset 错误、文件不存在、H5 读取异常可通过 `InfoBar` 和状态文本反馈。
7. 扫描流程采用后台线程执行，减少大目录场景下 UI 阻塞。
8. 自动化测试覆盖 `services` 和 `preview session controller`。

### 依赖状态说明

1. 预览主路径已切换为内嵌 `pyqtgraph.ImageView`。
2. `octploter` 依赖仍暂时保留在 `pyproject.toml`，用于历史兼容和后续清理任务。

### 本地运行

```bash
uv sync
uv run python main.py
```

### 测试

```bash
uv run python -m unittest discover -s tests -v
```
