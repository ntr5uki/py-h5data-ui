## PY h5-data UI

桌面工具，基于 `PySide6 + QFluentWidgets`，用于扫描本地 H5 文件并进行卡片预览与图像打开。

### 先阅读

1. `spec/README.md`
2. `spec/ui-skeleton-spec.md`
3. `spec/implementation-checklist.md`
4. `spec/reference-map.md`
5. `spec/step1-migration-status.md`

### 当前状态

1. 目标 1（UI 骨架）已完成。
2. 目标 2 Step-1（读取与卡片预览迁移）已完成。
3. 目标 2 Step-2（`octploter` 打开 + `SpinBox` 翻页）已接入基础可用流程。

### 已实现能力

1. Viewer 页支持目录选择、递归扫描、卡片渲染。
2. 卡片支持缩略图主/备 dataset 回退（默认 `/HD` -> `/OCT`）。
3. Config 页支持主/备 dataset 配置并持久化到 `~/.py_h5_data_ui/settings.json`。
4. 卡片点击 `Open` 后可读取目标数据集（默认 `/OCT`）并打开 `ImagePlotter`。
5. Viewer 页支持 `SpinBox` 切换页号，驱动 plotter 实时刷新。
6. 扫描流程已改为后台线程执行，减少大目录场景下 UI 阻塞。
7. 提供最小 `services` 自动化测试：`tests/test_services.py`。

### octploter 依赖说明

1. `octploter` 源仓库：`https://gitea.v6.evomedi.cn/mypc/octplotter`
2. 项目已在 `pyproject.toml` 中配置 git 源依赖（`[tool.uv.sources]`）。
3. 运行 `uv sync` 后默认可直接 `import octploter`。
4. 若环境安装异常，Viewer 会给出可读错误提示，不会导致页面崩溃。

### 本地运行

```bash
uv sync
uv run python main.py
```

### 测试

```bash
uv run python -m unittest discover -s tests -v
```
