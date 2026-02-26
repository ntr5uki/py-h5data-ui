# 实施清单（目标 1 + 目标 2）

## A. 依赖层

1. [x] 在 `pyproject.toml` 中添加 `pyside6-fluent-widgets`
2. [x] 使用 `uv` 同步锁文件与依赖
3. [x] 确认未混装其他 Qt 绑定版本的 Fluent 包

## B. 入口层

1. [x] 保持 `main.py` 轻量：仅导入并调用 `run()`
2. [x] 确保直接执行时可正确找到本地 `src/` 包
3. [x] 事件循环退出码能正确返回给进程

## C. 应用层

1. [x] 创建 `src/py_h5_data_ui/app.py`
2. [x] 创建唯一 `QApplication` 实例
3. [x] 设置应用名并启动 `MainWindow`

## D. 窗口层

1. [x] 在 `main_window.py` 中创建 `MainWindow(MSFluentWindow)`
2. [x] 固定初始化流程：
   - [x] `_init_pages()`
   - [x] `_init_navigation()`
   - [x] `_init_window()`
3. [x] 注册子页面：
   - [x] Home（顶部）
   - [x] Viewer（顶部）
   - [x] Config（底部）
4. [x] 设置默认当前项为 Home

## E. 页面层

1. [x] 创建 `pages/base_page.py`
2. [x] 创建 `home_page.py`
3. [x] 创建 `viewer_page.py`
4. [x] 创建 `config_page.py`
5. [x] 确保每个页面 `objectName` 唯一

## F. 验证层

1. [x] 运行 `uv run python main.py`（以自动退出冒烟脚本替代人工挂起运行）
2. [x] 验证应用可启动
3. [x] 验证导航切换相关窗口对象可正常实例化
4. [x] 验证关闭窗口后进程正常退出

## G. 文档层

1. [x] 保持根 `README.md` 与 spec 文档入口一致
2. [x] 若参考源变更，更新 `spec/reference-map.md`
3. [x] 记录与本清单不一致的实现偏差

## 偏差记录

1. `uv run python main.py` 会进入 GUI 事件循环并持续运行，本次在自动化验证中使用了“创建窗口后定时退出”的冒烟脚本进行等效验证。

## H. 目标 2 / Step-1（代码迁移与解耦）

1. [x] 在 `pyproject.toml` 中补充 `h5py` 与 `numpy` 依赖
2. [x] 新增 `src/py_h5_data_ui/services/` 包
3. [x] 新增 `file_scan_service.py`（按目录扫描 `.h5`，支持递归）
4. [x] 新增 `h5_thumbnail_service.py`（主/备 dataset 回退缩略图）
5. [x] 新增 `h5_meta_service.py`（读取 `Parameters/ModeParameters`）
6. [x] 新增 `settings_service.py`（缩略图 dataset 配置持久化）
7. [x] 新增 `src/py_h5_data_ui/widgets/` 包
8. [x] 新增 `h5_file_card.py`（去患者字段卡片）
9. [x] 改造 `pages/viewer_page.py`（路径扫描 + 递归 + 卡片渲染）
10. [x] 改造 `pages/config_page.py`（主/备 dataset 配置项）
11. [x] 验证 `compileall src` 通过
12. [x] 验证窗口冒烟测试通过（自动退出）
13. [x] 确认未引入 `appState`/患者数据库/采集线程耦合

## I. 目标 2 / Step-2（Viewer 打开与交互）

1. [x] 接入 `octploter.ImagePlotter` 打开卡片对应数据
2. [x] 在 Viewer 中接入 `qfluentwidgets` `SpinBox` 翻页控制
3. [x] 将“打开卡片”从占位提示升级为真实图像显示
4. [x] 评估并实现大目录异步扫描（避免 UI 阻塞）
5. [x] 补充针对 services 的最小自动化测试

## J. Step-2 验证记录

1. [x] `uv run python -m compileall src` 通过
2. [x] `uv run python -m unittest discover -s tests -v` 通过
3. [x] `ViewerPage` 可正常实例化并触发异步扫描流程
4. [x] `OctPlotterController` 在具备 `octploter` 环境时可用；缺失依赖时有可读错误提示
