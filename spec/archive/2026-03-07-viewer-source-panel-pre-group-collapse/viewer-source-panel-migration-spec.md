# Viewer Source Panel Migration Spec

更新时间：2026-03-05  
状态：Ready for implementation  
关联计划：[plan/viewer-source-panel-migration-plan.md](/home/mypc/code/pyproject/PY-h5data-ui/plan/viewer-source-panel-migration-plan.md)

## 1. 背景与问题

当前 `source` 选择发生在 `Preview` 页，存在以下问题：

1. 用户在 `Viewer` 无法提前看到文件的 source 结构。
2. “点击打开 -> 切到 Preview -> 再选 source”链路长，决策延迟。
3. `source` 以 `ComboBox` 表达，信息密度低，无法承载 `parameter` 值和 `dataset` 预览图。

目标是将 source 决策前移到 `Viewer`，缩短路径并提升可读性。

## 2. 目标与非目标

### 2.1 目标（Goals）

1. 将 `Preview` 页的 source 选择 UI 完整迁移到 `Viewer` 右侧栏。
2. `Viewer` 点击文件卡片 `Open` 时，先展示 source 卡片，再打开预览。
3. `parameter` 若值条目数 `<=5`，在卡片直接显示值。
4. `dataset` 卡片展示缩略预览图（2D/3D/4D+均可出图或安全降级）。
5. 保持原有预览能力不回退（分页、转置、灰度策略）。

### 2.2 非目标（Non-goals）

1. parameter 的高级可视化（图表、树形编辑器、完整 JSON 展开）。
2. source 列表搜索、虚拟滚动、分组折叠。
3. 多文件 source 对比分析。
4. 新增持久化配置格式迁移。

## 3. 范围（Scope）

### 3.1 In Scope

1. `Viewer` 改为双栏：左侧文件卡片列表，右侧 source 卡片列表。
2. 新增 `H5SourceCard` 组件，支持 `dataset` 与 `parameter` 两种展示形态。
3. `MainWindow` 预览信号链升级为 source-aware。
4. `PreviewPage` 移除 source 发现/切换 UI，仅执行指定 source 渲染。

### 3.2 Out of Scope

1. `Viewer` 页路由和导航结构调整（保持现状）。
2. H5 读取全链路异步化（只对必要重操作做局部异步）。
3. 覆盖所有异常 H5 变体的解析兼容（仅保证安全失败与降级提示）。

## 4. 术语与定义

1. `Source`：可被用户选择用于预览的数据来源，类型为 `dataset` 或 `parameter`。
2. `Simple Parameter`：值条目数 `<=5` 的 parameter，可卡片直出值。
3. `Value Count`：
   - scalar -> `1`
   - list/tuple -> `len(value)`
   - dict -> `len(keys)`
   - other -> `1`
4. `Source-first Open`：点击文件打开后，先更新右栏 source 卡片状态，再发起预览跳转。

## 5. 用户流程（User Flows）

### 5.1 主流程（Source-first Open）

1. 用户在 `Viewer` 点击某个 `H5FileCard` 的 `Open`。
2. 系统读取该文件可选 sources，刷新右栏 source 卡片。
3. 系统选中默认 source（`/OCT` dataset 优先）并高亮。
4. 系统发出预览请求（包含 `file_path + source_path + source_kind`）。
5. 跳转 `Preview` 并渲染对应 source。

### 5.2 参数展示流程

1. source 类型为 `parameter`。
2. 计算 `value_count`。
3. `value_count <= 5`：直接显示格式化 value lines。
4. `value_count > 5`：显示 `N items` + 截断预览（最多前 3 项）。

### 5.3 数据集展示流程

1. source 类型为 `dataset`。
2. 读取 `shape`/`dtype`。
3. 生成缩略图：
   - 2D：直接渲染
   - 3D：取中间帧
   - 4D+：展平为 `[frames, h, w]` 后取中间帧
4. 失败时显示占位图，不影响打开流程。

## 6. 功能需求（Functional Requirements）

### FR-001 Viewer 双栏布局

系统必须将 `Viewer` 页面布局改为左右双栏，左栏为文件卡片列表，右栏为 source 卡片栏。

验收：

1. 扫描后左栏行为与当前一致。
2. 右栏可滚动显示 source 卡片。

### FR-002 Source-first Open 顺序保证

系统必须在触发预览跳转前，先完成右栏 source 状态更新。

验收：

1. 点击 `Open` 后右栏先可见新文件 source 信息。
2. 然后进入 `Preview`。

### FR-003 默认 source 选择

系统必须按以下顺序选择默认 source：

1. `dataset` 且 `path == "/OCT"`
2. 第一个 `dataset`
3. 第一个 source

### FR-004 Parameter 值直出规则

对于 parameter source：

1. `value_count <= 5` 时，卡片必须展示具体值。
2. `value_count > 5` 时，卡片必须展示摘要，不做完整展开。

### FR-005 Dataset 预览图

对于 dataset source，卡片必须展示缩略图；失败时展示默认占位图。

### FR-006 Preview 去 source 选择 UI

`Preview` 页必须移除 source 下拉与 reload，改为被动接收 source 参数渲染。

### FR-007 Source-aware 预览接口

系统必须支持 source-aware 打开接口：

1. `open_source(file_path, source_path, source_kind)`
2. 保留兼容 `open_file(file_path)` fallback

## 7. 非功能需求（Non-functional Requirements）

### NFR-001 响应性

1. 点击文件 `Open` 到右栏内容首屏可见，目标 < 300ms（常规文件，局域磁盘）。
2. 缩略图生成不得阻塞主线程长时间；文本内容优先渲染。

### NFR-002 稳定性

1. 任意 source 读取失败不得导致崩溃。
2. 失败后 UI 仍可继续切换其他文件与 source。

### NFR-003 可维护性

1. source 元数据解析与卡片 view model 转换必须与 UI 层解耦（服务层/适配层函数）。
2. 关键规则（默认选择、`<=5` 阈值）必须有单元测试。

### NFR-004 兼容性

1. 不改变现有路由 key（`home/viewer/preview/config`）。
2. 不破坏已有 `unittest` 测试入口和运行方式。

## 8. 设计与接口契约

### 8.1 结构改动

目标文件：

1. `src/py_h5_data_ui/pages/viewer_page.py`
2. `src/py_h5_data_ui/main_window.py`
3. `src/py_h5_data_ui/pages/preview_page.py`
4. `src/py_h5_data_ui/widgets/h5_source_card.py`（新增）
5. `src/py_h5_data_ui/widgets/__init__.py`
6. `src/py_h5_data_ui/services/h5_selectable_source_service.py`（扩展）
7. `src/py_h5_data_ui/services/h5_source_card_service.py`（建议新增）

### 8.2 信号与接口

`ViewerPage`：

```python
sig_preview_requested = Signal(str, str, str)
# file_path, source_path, source_kind
```

`PreviewPage`：

```python
def open_source(self, file_path: str, source_path: str, source_kind: str) -> None: ...
def open_file(self, file_path: str) -> None: ...  # backward compatible
```

### 8.3 Source Card ViewModel（建议）

```python
@dataclass(frozen=True, slots=True)
class H5SourceCardModel:
    kind: Literal["dataset", "parameter"]
    path: str
    attr_key: str | None
    title: str
    subtitle: str
    shape_text: str | None
    dtype_text: str | None
    value_count: int | None
    value_lines: list[str]
    value_summary: str | None
    thumbnail: QPixmap | None
```

约束：

1. `dataset`：`thumbnail` 可空但 UI 必须有占位图。
2. `parameter`：`value_lines` 最多 5 行。

### 8.4 核心算法约束

默认 source 选择：

```text
if has dataset '/OCT': choose it
elif has any dataset: choose first dataset
else: choose first source
```

parameter 展示格式化：

1. scalar -> `str(value)`
2. list/tuple -> 每项一行，最多 5 行
3. dict -> `key: value`，最多 5 行
4. 长文本单行截断到 80 字符

dataset 缩略图生成：

1. 转为 `float32` 并归一化到 8bit 显示域
2. 统一缩放到卡片尺寸（例如 `80x80`）
3. 异常回退默认图

## 9. 错误处理与降级策略

1. 文件不存在/不可读：右栏显示错误卡片 + `InfoBar.error`。
2. source 枚举失败：保留左栏可用，右栏显示失败原因。
3. dataset 缩略图失败：显示占位图，不中断预览流程。
4. parameter 值不可序列化：显示类型摘要（如 `<object>`）。
5. `Preview` 收到无效 source：显示占位与错误状态，不崩溃。

## 10. 可观测性（Logging/Debug）

建议最小日志点：

1. `viewer.open_clicked`：file_path
2. `viewer.source_loaded`：source_count, dataset_count, parameter_count, elapsed_ms
3. `viewer.preview_emit`：file_path, source_path, source_kind
4. `preview.open_source_failed`：error_type, message

日志级别：默认 `INFO`，异常为 `ERROR`。

## 11. 测试策略

### 11.1 单元测试

1. 默认 source 选择规则测试（覆盖 `/OCT` 优先）。
2. parameter `value_count` 计算与 `<=5` 展示阈值测试。
3. parameter 格式化与截断测试（长字符串、多行、dict/list）。
4. dataset 缩略图采样测试（2D/3D/4D+）。

### 11.2 集成测试（轻量）

1. `Viewer` 点击 `Open` 后，先刷新 source，再发预览信号。
2. `MainWindow` 能正确转发 source-aware 参数到 `Preview`。
3. `Preview` dataset/parameter 两条路径均可运行。

### 11.3 手工冒烟

1. 右栏滚动与布局在小窗口下不重叠。
2. parameter 少量值可直接读取，大量值显示摘要。
3. dataset 预览图可见，失败可回退。
4. 分页、转置、灰度策略行为不回退。

## 12. 发布与回滚

### 12.1 发布顺序

1. 上线 `Viewer` 右栏骨架与 source card（不改 preview 信号）。
2. 上线 source-aware 信号与 `Preview.open_source`。
3. 移除 `Preview` 旧 source UI 与冗余逻辑。
4. 运行全量 `unittest` 并执行手工冒烟。

### 12.2 回滚策略

若出现严重回归，可临时回滚到旧信号链：

1. `Viewer` 恢复发 `sig_preview_requested(file_path)`。
2. `Preview` 使用 `open_file(file_path)` 内部默认 source。
3. 右栏保留为只读增强，不阻断主流程。

## 13. 验收标准（Definition of Done）

1. 所有 FR（FR-001 ~ FR-007）通过。
2. 单元测试与集成测试通过。
3. 手工冒烟通过，且无崩溃、无阻塞性卡顿。
4. `spec` 与 `plan` 一致，关键决策可追溯。

## 14. 风险清单

1. 大文件导致缩略图慢：
   - 先文本后图片，必要时异步补图。
2. parameter 值复杂导致 UI 负担：
   - 严格阈值与截断，超出仅摘要。
3. 信号签名变更带来的回归：
   - 保留兼容入口并补集成测试。

## 15. 待确认项（Open Questions）

1. parameter 值来源是否只读 `attrs`（当前建议：是）。
2. dataset 卡片是否需要“点击即切 source”能力（当前建议：后续迭代）。
3. 缩略图生成是否首版即异步（当前建议：先同步，保留异步扩展点）。
