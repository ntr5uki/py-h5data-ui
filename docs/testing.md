# Testing Guide

## 测试框架

使用 Python 内置 `unittest`。

## 运行方式

1. 全量测试：

```bash
QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME='' uv run python -m unittest discover -s tests -v
```

2. 单模块测试：

```bash
QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME='' uv run python -m unittest tests.test_preview_session_controller -v
```

3. 分层边界检查：

```bash
QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME='' uv run python -m unittest tests.test_layering_boundaries -v
```

## 当前测试覆盖重点

1. `services` 层数据处理与边界行为。
2. `preview_session_controller` 的分页、归一化和异常流程。
3. 部分 widget/layout 行为（offscreen 模式）。

## 新增测试建议

1. 行为变更优先补 `services`/`controllers` 单测。
2. UI 变更尽量抽离可测试逻辑再测试，避免重度依赖事件循环。
3. 测试命名保持 `tests/test_*.py`，方法名保持 `test_*`。

## 常见失败排查

1. `ModuleNotFoundError`：
确认已执行 `uv sync`，并在仓库根目录运行测试命令。
2. Qt 平台插件相关报错（无显示环境）：
对 UI 测试启用 `QT_QPA_PLATFORM=offscreen`。
3. H5 样例数据构造失败：
优先使用临时目录和最小数据集，避免依赖外部文件。

## 回归前检查

1. 至少运行受影响模块测试。
2. 合并前运行一次全量测试。
3. 若变更涉及 UI 交互，补充最小手工冒烟记录（启动、扫描、打开预览）。
4. 若变更涉及包边界，必须通过 `tests.test_layering_boundaries`。
