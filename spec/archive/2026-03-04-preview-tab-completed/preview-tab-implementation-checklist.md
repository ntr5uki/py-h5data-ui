# Preview 独立页改造执行清单

更新时间：2026-03-04

## A. 文档与结构准备

1. [x] 归档旧 `spec` 到 `spec/archive/2026-02-26-pre-preview-tab/`
2. [x] 新建并归档本轮计划文档 `spec/archive/2026-03-04-preview-tab-completed/preview-tab-implementation-plan.md`
3. [x] 更新 `spec/README.md` 指向新文档

## B. 控制器与测试先行

1. [x] 新增 `src/py_h5_data_ui/controllers/preview_session_controller.py`
2. [x] 新增 `tests/test_preview_session_controller.py`
3. [x] 通过 `uv run python -m unittest discover -s tests -v`

## C. 页面实现

1. [x] 新增 `src/py_h5_data_ui/pages/preview_page.py`
2. [x] `PreviewPage` 集成内嵌 `pyqtgraph.ImageView`
3. [x] 增加 dataset 输入与 Reload 入口
4. [x] 增加 Prev/Next + SpinBox + 键盘翻页
5. [x] 二维单帧状态禁用翻页控件

## D. Viewer 与主窗口联动

1. [x] 修改 `src/py_h5_data_ui/pages/viewer_page.py`：
2. [x] 新增 `sig_preview_requested(str)` 信号
3. [x] 移除外部 `OctPlotterController` 调用路径
4. [x] 修改 `src/py_h5_data_ui/main_window.py`：
5. [x] 注册 `Preview` 导航项
6. [x] 接线 `viewer_page.sig_preview_requested -> _open_preview_for_file()`
7. [x] 在 `_open_preview_for_file()` 中执行 `switchTo(preview_page)`

## E. 导出与文档同步

1. [x] 更新 `src/py_h5_data_ui/pages/__init__.py` 导出 `PreviewPage`
2. [x] 更新 `src/py_h5_data_ui/controllers/__init__.py` 导出新控制器
3. [x] 更新根 `README.md` 预览行为描述（改为 Preview 页内嵌）
4. [x] 补充阶段性状态文档：`spec/archive/2026-03-04-preview-tab-completed/final-status.md`

## F. 验收

1. [x] 自动化测试全部通过
2. [x] 手工验证 Open 跳转 Preview 成功
3. [x] 手工验证三维翻页三种交互全部可用
4. [x] 手工验证 dataset 错误提示与稳定性
