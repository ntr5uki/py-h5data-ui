# octploter 使用情况调研

- 调研时间：2026-03-07
- 调研范围：当前仓库静态代码、依赖声明、README 与现有计划/归档文档
- 调研关键词：`octploter`、`OctPlotterController`、`ImagePlotter`

## 结论

**当前仓库中 `octploter` 没有被主业务流程实际使用。**

更准确地说：

1. 仓库里仍然**保留了 `octploter` 依赖声明**。
2. 仓库里仍然**保留了一个专门的 `OctPlotterController` 封装文件**。
3. 但当前应用真正执行的预览链路已经切换到**内嵌 `pyqtgraph.ImageView` + `PreviewSessionController`**。
4. 经过全仓搜索，**没有发现任何页面、主窗口、测试或启动入口实际实例化/调用 `OctPlotterController`**。

因此，若问题是“目前这个仓库运行起来时，`octploter` 还在不在实际使用”，答案是：

**目前未在当前主预览流程中使用；它现在更像是保留中的历史兼容依赖/遗留代码。**

## 证据

### 1. 依赖层面：`octploter` 仍被声明

`pyproject.toml` 中仍保留：

- `dependencies` 包含 `octploter`
- `tool.uv.sources` 为 `octploter` 指向内部 git 源

对应文件：

- `pyproject.toml:10`
- `pyproject.toml:21`

这说明它**仍是项目依赖的一部分**，但这本身并不能证明运行时主流程一定在使用它。

### 2. 代码层面：存在 `OctPlotterController`

仓库中有专门的控制器文件：

- `src/py_h5_data_ui/controllers/octplotter_controller.py`

该文件会尝试：

- `from octploter import ImagePlotter`
- 封装 `show()` / `refresh()` / 页码状态等逻辑

关键位置：

- `src/py_h5_data_ui/controllers/octplotter_controller.py:10`
- `src/py_h5_data_ui/controllers/octplotter_controller.py:23`
- `src/py_h5_data_ui/controllers/octplotter_controller.py:101`

这说明仓库里**确实保留了对 `octploter` 的接入代码**。

### 3. 导出层面：控制器仍被包导出

控制器包 `__init__` 里仍然导出了 `OctPlotterController`：

- `src/py_h5_data_ui/controllers/__init__.py:3`

这表示它还没有被删除，但也**不代表已被实际调用**。

### 4. 当前真实预览链路：已改为内嵌 `pyqtgraph.ImageView`

`PreviewPage` 当前直接：

- 使用 `PreviewSessionController`
- 创建 `pg.ImageView`
- 在 `open_source()` 中调用 `self._session.open_file(...)`

关键位置：

- `src/py_h5_data_ui/pages/preview_page.py:28`
- `src/py_h5_data_ui/pages/preview_page.py:50`
- `src/py_h5_data_ui/pages/preview_page.py:153`
- `src/py_h5_data_ui/pages/preview_page.py:204`
- `src/py_h5_data_ui/pages/preview_page.py:220`

这表明当前 UI 的预览实现走的是**内嵌图像预览方案**，不是 `octploter.ImagePlotter` 窗口方案。

### 5. 主窗口链路：Viewer 直接切到 PreviewPage

主窗口里：

- 初始化的是 `PreviewPage`
- `viewer_page.sig_preview_requested` 连接到 `_open_preview_for_file`
- `_open_preview_for_file()` 内部直接 `switchTo(self.preview_page)` 并调用 `self.preview_page.open_source(...)`

关键位置：

- `src/py_h5_data_ui/main_window.py:23`
- `src/py_h5_data_ui/main_window.py:27`
- `src/py_h5_data_ui/main_window.py:58`
- `src/py_h5_data_ui/main_window.py:59`

这进一步证明当前用户点击 `Open` 后走的是 `PreviewPage`，而不是 `OctPlotterController`。

### 6. 全仓引用搜索：未发现 `OctPlotterController` 被实际使用

针对以下模式做了搜索：

- `OctPlotterController(`
- `from ... import OctPlotterController`
- `octplotter_controller`

结果：

- **未发现 `src/`、`tests/` 中有任何实际实例化或调用命中**

因此，从静态代码角度看，`OctPlotterController` 当前处于**存在但未接线**状态。

### 7. README 已明确说明当前状态

README 中已经直接写明：

1. 预览主路径已切换为内嵌 `pyqtgraph.ImageView`
2. `octploter` 依赖仍暂时保留在 `pyproject.toml`，用于历史兼容和后续清理任务

对应位置：

- `README.md:31`
- `README.md:32`

这与本次代码扫描结果一致。

## 研判

基于当前静态代码扫描，可以将 `octploter` 在本仓库中的状态归类为：

- **依赖仍保留**：是
- **接入代码仍保留**：是
- **当前主功能流程实际调用**：否
- **测试覆盖中实际使用**：否（未搜索到相关测试）
- **更像什么状态**：历史兼容/遗留待清理

## 建议

如果后续要进一步收敛仓库，可以考虑分两步：

1. 先确认是否还有外部环境或人工运行流程依赖 `OctPlotterController`。
2. 若确认没有，再清理：
   - `pyproject.toml` 中的 `octploter`
   - `tool.uv.sources.octploter`
   - `src/py_h5_data_ui/controllers/octplotter_controller.py`
   - `src/py_h5_data_ui/controllers/__init__.py` 中对应导出

## 本次调研使用的关键命令

```bash
rg -n -i "octploter|octplotter|ImagePlotter" .
rg -n "OctPlotterController|octplotter_controller|ImagePlotter|plotter" src tests README.md pyproject.toml
rg -n "from py_h5_data_ui.controllers import OctPlotterController|from \\.?controllers import OctPlotterController|OctPlotterController\\(" src tests
```
