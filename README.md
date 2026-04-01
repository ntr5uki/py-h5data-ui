## PY850 UI Workspace

单仓多包（monorepo）结构，包含三层：

1. `oct-h5-base`：无 Qt 依赖的基础能力（H5 扫描、解析、预览会话逻辑等）
2. `oct-h5-ctrlui`：可复用 Qt/QFluentWidgets 页面与控件库（依赖 `oct-h5-base`）
3. `oct-h5-testui`：示例应用（依赖 `oct-h5-ctrlui`）

外部仓库（如 `py850ui`）推荐直接依赖 `oct-h5-ctrlui`。

### 快速开始

1. 安装依赖：

```bash
uv sync
```

2. 启动示例应用：

```bash
uv run python main.py
```

3. 运行测试：

```bash
QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME='' uv run python -m unittest discover -s tests -v
```

### 当前功能状态

1. `浏览`页支持目录选择、递归扫描、卡片渲染。
2. 卡片支持缩略图主/备 dataset 回退（默认 `/HD` -> `/OCT`）。
3. 点击`打开`后自动切换到`预览`页并加载目标 source。
4. `预览`支持 dataset/source 选择、页码输入、方向键翻页、灰度模式切换。
5. 二维数据自动按单帧显示，三维数据支持逐帧浏览。
6. `设置`页支持主/备 dataset 配置并持久化到 `~/.oct_h5_ctrlui/settings.json`（兼容读取旧路径 `~/.py850_ctrlui/settings.json` 与 `~/.py_h5_data_ui/settings.json`）。
7. 常见错误（路径不存在、dataset 缺失、H5 读取失败）会通过 UI 状态和提示反馈。

### 项目结构

```text
main.py
packages/
  base/
    pyproject.toml
    src/oct_h5_base/
  ctrlui/
    pyproject.toml
    src/oct_h5_ctrlui/
apps/
  testui/
    pyproject.toml
    src/oct_h5_testui/
tests/
spec/
plan/
```

### py850ui 集成示例

在外部仓库 `py850ui` 中可通过 git 依赖 `oct-h5-ctrlui`，并固定 tag/commit：

```toml
[project]
dependencies = ["oct-h5-ctrlui"]

[tool.uv.sources]
oct-h5-ctrlui = { git = "https://your.git/PY-h5data-ui.git", rev = "v0.1.0", subdirectory = "packages/ctrlui" }
oct-h5-base = { git = "https://your.git/PY-h5data-ui.git", rev = "v0.1.0", subdirectory = "packages/base" }
```

说明：
1. 建议 `rev` 使用固定 tag/commit，避免跟随浮动分支。
2. 当 `ctrlui` 升级依赖边界时，同步更新 `oct-h5-base` 的 `rev`。
