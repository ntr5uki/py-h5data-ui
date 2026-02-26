# 目标 2 进度状态（Step-1 已完成，Step-2 基础功能已落地）

## 1. Step-1 阶段目标回顾

将 `PY_uiV850Fluent/app` 中可复用的“读取 + 卡片预览”能力迁移到 `PY_h5-data-ui`，形成独立、低耦合基础层。

Step-1 明确不做：

1. 患者数据库接入
2. `appState` 全局状态系统迁移
3. 采集线程、硬件流程、保存/删除记录流程
4. `octploter + SpinBox` 完整联动

## 2. Step-1 已完成项（Done）

## 2.1 服务层

1. `src/py_h5_data_ui/services/file_scan_service.py`
2. `src/py_h5_data_ui/services/h5_thumbnail_service.py`
3. `src/py_h5_data_ui/services/h5_meta_service.py`
4. `src/py_h5_data_ui/services/settings_service.py`
5. `src/py_h5_data_ui/services/__init__.py`

## 2.2 组件层

1. `src/py_h5_data_ui/widgets/h5_file_card.py`
2. `src/py_h5_data_ui/widgets/__init__.py`

## 2.3 页面层

1. `src/py_h5_data_ui/pages/viewer_page.py`（路径扫描 + 卡片渲染）
2. `src/py_h5_data_ui/pages/config_page.py`（缩略图主/备 dataset 配置）

## 3. Step-2 增量实现（本次更新）

1. 新增 `src/py_h5_data_ui/services/h5_preview_service.py`
   - 读取 Viewer 数据集（默认 `/OCT`）
   - 统一归一为 `[frames, height, width]`
2. 新增 `src/py_h5_data_ui/controllers/octplotter_controller.py`
   - 封装 `octploter.ImagePlotter` 生命周期
   - 提供页号切换与刷新
   - 缺失依赖时返回可读错误信息
3. 改造 `src/py_h5_data_ui/pages/viewer_page.py`
   - 卡片 `Open` 从占位提示升级为真实打开
   - 接入 `SpinBox` 控制页号并驱动 plotter 更新
   - 扫描流程改为后台线程（`QThreadPool + QRunnable`）
4. 依赖更新
   - `pyproject.toml` 补充 `pyqtgraph`（`octploter` 运行依赖）
   - `pyproject.toml` 通过 `tool.uv.sources` 接入 gitea `octploter` git 源
5. 自动化测试
   - 新增 `tests/test_services.py`（扫描、参数读取、viewer dataset 读取）

## 4. 当前验证记录

1. `uv run python -m compileall src` 通过
2. `uv run python -m unittest discover -s tests -v` 通过
3. `ViewerPage` 可实例化并运行扫描流程
4. `OctPlotterController` 可正确报告可用性状态

## 5. 下一阶段建议（Next）

1. 将 Viewer 数据集路径（当前默认 `/OCT`）提升为 Config 可配置项并持久化
2. 评估“缩略图 + 元数据读取”批量异步化，进一步降低大量文件时首屏等待
3. 增加针对 `h5_thumbnail_service` 与 `octplotter_controller` 的测试覆盖

## 5.1 依赖状态更新

1. 已接入 gitea git 源依赖：
   - `octploter = { git = "https://gitea.v6.evomedi.cn/mypc/octplotter", rev = "master" }`
2. `uv sync` 后可直接导入 `octploter`，不再依赖本地临时路径方案。

## 6. 风险提示

1. 仓库名 `octplotter` 与导入名 `octploter` 不一致，环境安装时需要显式核对
2. 若环境未安装 `octploter`，Viewer 会退化为提示模式（不会崩溃）
3. 不同 H5 数据集维度和大小差异较大，读取与内存占用策略需继续收敛
