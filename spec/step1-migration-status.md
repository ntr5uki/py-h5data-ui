# 目标 2 / Step-1 迁移状态（当前进度）

## 1. 阶段目标

将 `PY_uiV850Fluent/app` 中可复用的“读取 + 卡片预览”能力迁移到 `PY_h5-data-ui`，形成独立、低耦合的基础层，为后续完整功能实现做准备。

本阶段明确不做：

1. 患者数据库接入
2. `appState` 全局状态系统迁移
3. 采集线程、硬件流程、保存/删除记录流程
4. `octploter + SpinBox` 完整联动

## 2. 已完成迁移（Done）

## 2.1 服务层

1. `src/py_h5_data_ui/services/file_scan_service.py`
   - 提供目录扫描 `.h5` 文件能力
   - 支持递归与非递归
2. `src/py_h5_data_ui/services/h5_thumbnail_service.py`
   - 从 H5 读取缩略图
   - 支持主/备 dataset 路径回退
   - 缩略图失败时返回默认灰底图
3. `src/py_h5_data_ui/services/h5_meta_service.py`
   - 读取 `Parameters/ModeParameters`（预览最小元信息）
4. `src/py_h5_data_ui/services/settings_service.py`
   - 管理主/备 dataset 配置
   - 配置持久化到用户目录：
     - `~/.py_h5_data_ui/settings.json`
5. `src/py_h5_data_ui/services/__init__.py`
   - 统一导出服务接口

## 2.2 组件层

1. `src/py_h5_data_ui/widgets/h5_file_card.py`
   - 去患者字段卡片组件
   - 显示文件名、路径、模式、修改时间、缩略图
   - 暴露 `sig_open_h5(path)` 信号
2. `src/py_h5_data_ui/widgets/__init__.py`
   - 导出卡片组件

## 2.3 页面层

1. `src/py_h5_data_ui/pages/viewer_page.py`
   - 从占位页升级为实际扫描预览页
   - 提供目录输入、目录选择、递归复选框、扫描按钮
   - 渲染 H5 卡片列表
   - 卡片打开目前是占位回调（显示选中的路径）
2. `src/py_h5_data_ui/pages/config_page.py`
   - 新增缩略图主/备 dataset 配置输入
   - 支持保存与恢复默认值

## 2.4 依赖与文档

1. `pyproject.toml` 已补充：
   - `h5py`
   - `numpy`
2. `README.md` 已补充 Step-1 迁移进度说明

## 3. 本阶段验证记录

已执行并通过：

1. `uv run python -m compileall src`
2. 导入验证（`services` / `pages`）
3. GUI 冒烟验证（创建 `MainWindow` 后定时自动退出）
4. 临时 H5 样本验证：
   - 扫描
   - Mode 参数读取
   - 缩略图生成

## 4. 当前代码目录入口（便于后续按文件夹推进）

后续进入项目可优先关注以下目录：

1. `src/py_h5_data_ui/services/`
   - 继续扩展数据读取与异常策略
2. `src/py_h5_data_ui/widgets/`
   - 继续优化卡片样式与交互
3. `src/py_h5_data_ui/pages/viewer_page.py`
   - 接入 `octploter` 与 `SpinBox` 的核心页面
4. `src/py_h5_data_ui/pages/config_page.py`
   - 扩展 Viewer 相关可配置项

## 5. 下一阶段待做（Next）

1. 接入 `octploter.ImagePlotter` 打开选中 H5 文件
2. 在 Viewer 接入 `qfluentwidgets` `SpinBox` 控制页号
3. 将卡片“打开”从占位提示升级为真实显示流程
4. 视数据量评估异步扫描（QThread/QRunnable）
5. 增加最小自动化测试（至少覆盖 services）

## 6. 风险提示

1. 仓库名 `octplotter` 与导入名 `octploter` 不一致，接入时需显式验证导入路径。
2. 大目录扫描当前为同步实现，目录过大时可能阻塞 UI。
3. 不同 H5 数据集维度可能不一致，下一阶段需收敛读取契约并给出 UI 错误提示。
