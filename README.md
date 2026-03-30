## PY h5-data UI

基于 `PySide6 + QFluentWidgets` 的桌面工具，用于扫描本地 H5 文件并完成数据预览。

### 快速开始

1. 安装依赖：

```bash
uv sync
```

2. 启动应用：

```bash
uv run python main.py
```

3. 运行测试：

```bash
uv run python -m unittest discover -s tests -v
```

### 当前功能状态

1. `Viewer` 页支持目录选择、递归扫描、卡片渲染。
2. 卡片支持缩略图主/备 dataset 回退（默认 `/HD` -> `/OCT`）。
3. 点击 `Open` 后自动切换到 `Preview` 页并加载目标 source。
4. `Preview` 支持 dataset/source 选择、`Reload`、`Prev/Next`、页码输入和方向键翻页。
5. 二维数据自动按单帧显示，三维数据支持逐帧浏览。
6. `Config` 页支持主/备 dataset 配置并持久化到 `~/.py_h5_data_ui/settings.json`。
7. 常见错误（路径不存在、dataset 缺失、H5 读取失败）会通过 UI 状态和提示反馈。

### 项目结构

```text
main.py
src/py_h5_data_ui/
  app.py
  main_window.py
  pages/
  controllers/
  services/
  widgets/
tests/
spec/
plan/
```

### 文档导航

1. 需求与规格入口：`spec/README.md`
2. 开发约定：`docs/development.md`
3. 测试说明：`docs/testing.md`
4. 规划文档：`plan/`

### 依赖说明

1. 预览主路径使用 `pyqtgraph.ImageView`。
2. `octploter` 依赖暂时保留在 `pyproject.toml`，用于历史兼容与后续清理任务。
