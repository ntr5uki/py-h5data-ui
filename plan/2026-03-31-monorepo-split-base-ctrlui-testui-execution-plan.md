# 2026-03-31 Monorepo 拆分执行计划（oct-h5-base + oct-h5-ctrlui + oct-h5-testui）

## 目标
在同一个仓库内完成三层拆分：
- `oct-h5-base`：无界面基础库
- `oct-h5-ctrlui`：可复用控件/页面库（依赖 `oct-h5-base`）
- `oct-h5-testui`：示例应用（依赖 `oct-h5-ctrlui`）

并满足：外部仓库 `py850ui` 后续只依赖 `oct-h5-ctrlui`。

## 已确认策略
- 交付方式：Git 直接依赖
- 命名策略：一次性全量改名（不保留旧导入别名）
- testui 定位：示例应用 app，不作为对外公共库

## 执行步骤
1. 建立新目录结构：`packages/base`、`packages/ctrlui`、`apps/testui`。
2. 创建 3 个子项目 `pyproject.toml`，并在根目录启用 `uv workspace` 管理。
3. 迁移 `services/controllers` 到 `oct_h5_base`。
4. 迁移 `pages/widgets/main_window` 到 `oct_h5_ctrlui`，改为依赖 `oct_h5_base`。
5. 迁移启动入口到 `oct_h5_testui`，运行主窗体来自 `oct_h5_ctrlui`。
6. 全仓替换导入路径：`py_h5_data_ui` -> `oct_h5_base` / `oct_h5_ctrlui` / `oct_h5_testui`。
7. 调整测试：
   - 纯逻辑测试指向 `oct_h5_base`
   - UI 测试指向 `oct_h5_ctrlui`
8. 删除旧包目录 `src/py_h5_data_ui` 与旧根项目入口。
9. 回归验证：`unittest` 全量通过，`testui` 可启动。
10. 更新 README：三层职责、运行方式、外部依赖示例。

## 验收标准
- `oct-h5-base` 不引入 Qt 依赖。
- `oct-h5-ctrlui` 正常导入并可构建 UI。
- `oct-h5-testui` 能启动主窗口。
- 全部测试通过。
- 根仓库结构清晰，可直接供 `py850ui` 用 Git 依赖集成。
