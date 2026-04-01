# Monorepo 三子库拆分迁移手册

## 1. 背景与目标

当项目同时包含基础业务能力、可复用 UI 组件、以及演示/集成应用时，建议拆分为同仓多包（monorepo）三层结构：

1. `base`：纯业务与数据能力，禁止依赖 UI 框架。
2. `ctrlui`：可复用页面/控件，依赖 `base`。
3. `testui`：示例应用，依赖 `ctrlui`。

适用场景：
1. 需要把 UI 复用于多个外部仓库。
2. 需要稳定的分层边界来降低耦合。
3. 需要在一个仓库统一开发、测试、发布多个包。

不建议使用本方案的场景：
1. 项目规模很小，且短期没有复用诉求。
2. 团队暂时无法维护跨包版本边界。

完成标准：团队成员能清楚回答每层“负责什么、依赖谁、不能依赖谁”。

## 2. 三层职责与依赖边界

推荐依赖方向固定为：

`testui -> ctrlui -> base`

职责划分：
1. `oct-h5-base`
纯 Python 业务能力（例如数据扫描、解析、状态流转、配置持久化），不引入 Qt 依赖。
2. `oct-h5-ctrlui`
页面与控件库，只做 UI 组织、信号连接、状态展示；通过接口调用 `oct-h5-base`。
3. `oct-h5-testui`
示例启动器与演示集成，不作为对外公共基础库。

硬性边界：
1. `base` 不可导入 `ctrlui` 或 `testui`。
2. `ctrlui` 不可导入 `testui`。
3. 页面类不直接承载重业务逻辑，业务逻辑应下沉到 `base`。

完成标准：任何模块导入关系都能落在 `testui -> ctrlui -> base` 单向链路内。

## 3. 标准目录模板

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
docs/
spec/
plan/
```

说明：
1. 公共可发布包放在 `packages/`。
2. 示例应用放在 `apps/`，避免与公共库混淆。
3. 统一测试放在根 `tests/`，便于跨包回归。

完成标准：目录层级能让新成员在 1 分钟内定位到“业务逻辑、UI、示例应用”。

## 4. 根工作区配置（uv workspace）

用途：在一个仓库内统一管理多子项目依赖与开发流程。

```toml
[project]
name = "oct-h5-data-workspace"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = [
    "oct-h5-base",
    "oct-h5-testui",
]

[tool.uv.workspace]
members = ["packages/base", "packages/ctrlui", "apps/testui"]

[tool.uv.sources]
oct-h5-base = { workspace = true }
oct-h5-ctrlui = { workspace = true }
oct-h5-testui = { workspace = true }
```

完成标准：在仓库根目录执行 `uv sync` 后，三个子项目都可被正确解析。

## 5. 子项目最小配置片段

用途：定义每一层的发布单元与依赖边界。

`packages/base/pyproject.toml`：

```toml
[project]
name = "oct-h5-base"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = [
    "h5py>=3.15.1",
    "numpy>=2.3.3",
]
```

`packages/ctrlui/pyproject.toml`：

```toml
[project]
name = "oct-h5-ctrlui"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = [
    "oct-h5-base",
    "pyqtgraph>=0.14.0",
    "pyside6>=6.10.2",
    "pyside6-fluent-widgets>=1.11.1",
]
```

`apps/testui/pyproject.toml`：

```toml
[project]
name = "oct-h5-testui"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = ["oct-h5-ctrlui"]

[project.scripts]
oct-h5-testui = "oct_h5_testui.app:main"
```

完成标准：`testui` 只依赖 `ctrlui`，`ctrlui` 只依赖 `base`，没有反向依赖。

## 6. 从单体仓库迁移到三子库的步骤

1. 建立目录骨架：`packages/base`、`packages/ctrlui`、`apps/testui`。
2. 在根 `pyproject.toml` 启用 `tool.uv.workspace` 与 `tool.uv.sources`。
3. 迁移纯业务模块（services/controllers）到 `base`。
4. 迁移页面、控件、主窗口到 `ctrlui`，并把业务调用切到 `base`。
5. 迁移启动入口到 `testui`，示例应用只负责组装和演示。
6. 全仓替换旧导入路径，按新包名归位。
7. 调整测试：业务逻辑优先覆盖 `base`，UI 相关覆盖 `ctrlui`。
8. 删除旧单体包目录与失效入口，保留可追溯迁移记录。
9. 更新 README/docs，写清三层职责与外部集成方式。

完成标准：完成后没有旧包残留导入，且迁移记录可被后续项目复用。

## 7. 外部仓库集成（Git + subdirectory）

用途：外部仓库按子目录精确依赖 `ctrlui/base`，避免整体仓库耦合。

```toml
[project]
dependencies = ["oct-h5-ctrlui"]

[tool.uv.sources]
oct-h5-ctrlui = { git = "https://your.git/PY-h5data-ui.git", rev = "v0.1.0", subdirectory = "packages/ctrlui" }
oct-h5-base = { git = "https://your.git/PY-h5data-ui.git", rev = "v0.1.0", subdirectory = "packages/base" }
```

建议：
1. `rev` 固定为 tag/commit，不使用浮动分支。
2. 当 `ctrlui` 依赖边界升级时，同步更新 `base` 的 `rev`。
3. 外部仓库通常不需要依赖 `testui`。

完成标准：外部仓库可独立安装并运行 `ctrlui`，无需复制源码。

## 8. 验收与回归检查清单

开发与回归命令：

```bash
uv sync
uv run python main.py
QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME='' uv run python -m unittest discover -s tests -v
QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME='' uv run python -m unittest tests.test_layering_boundaries -v
```

验收清单：
1. 分层边界成立：`base` 无 Qt 依赖，导入方向单向。
2. 示例应用可启动，核心流程可冒烟（扫描、打开、预览）。
3. 全量测试通过，分层边界测试通过。
4. 文档完整：README 与 docs 中的命令、路径、包名一致。

常见反模式：
1. 在 `ctrlui` 里直接写大量数据解析/状态机逻辑。
2. `base` 为图省事引入 UI 依赖。
3. 外部仓库直接依赖 `testui`，导致演示代码进入生产依赖链。

完成标准：新项目可直接按本手册执行拆分，且无需额外口头补充即可落地。
