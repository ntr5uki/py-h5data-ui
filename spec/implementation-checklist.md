# 实施清单（目标 1）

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
