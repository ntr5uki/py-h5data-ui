# 实施清单（目标 1）

## A. 依赖层

1. [ ] 在 `pyproject.toml` 中添加 `pyside6-fluent-widgets`
2. [ ] 使用 `uv` 同步锁文件与依赖
3. [ ] 确认未混装其他 Qt 绑定版本的 Fluent 包

## B. 入口层

1. [ ] 保持 `main.py` 轻量：仅导入并调用 `run()`
2. [ ] 确保直接执行时可正确找到本地 `src/` 包
3. [ ] 事件循环退出码能正确返回给进程

## C. 应用层

1. [ ] 创建 `src/py_h5_data_ui/app.py`
2. [ ] 创建唯一 `QApplication` 实例
3. [ ] 设置应用名并启动 `MainWindow`

## D. 窗口层

1. [ ] 在 `main_window.py` 中创建 `MainWindow(MSFluentWindow)`
2. [ ] 固定初始化流程：
   - [ ] `_init_pages()`
   - [ ] `_init_navigation()`
   - [ ] `_init_window()`
3. [ ] 注册子页面：
   - [ ] Home（顶部）
   - [ ] Viewer（顶部）
   - [ ] Config（底部）
4. [ ] 设置默认当前项为 Home

## E. 页面层

1. [ ] 创建 `pages/base_page.py`
2. [ ] 创建 `home_page.py`
3. [ ] 创建 `viewer_page.py`
4. [ ] 创建 `config_page.py`
5. [ ] 确保每个页面 `objectName` 唯一

## F. 验证层

1. [ ] 运行 `uv run python main.py`
2. [ ] 验证应用可启动
3. [ ] 验证导航切换正常
4. [ ] 验证关闭窗口后进程正常退出

## G. 文档层

1. [ ] 保持根 `README.md` 与 spec 文档入口一致
2. [ ] 若参考源变更，更新 `spec/reference-map.md`
3. [ ] 记录与本清单不一致的实现偏差
