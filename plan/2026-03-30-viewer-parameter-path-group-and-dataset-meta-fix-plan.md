# Viewer 参数按 Path 分组 + Dataset 元信息展示修正计划

更新时间：2026-03-30
状态：Completed（2026-03-30）

## 1. 目标

1. 将 Viewer 右侧 Parameters 从“按 attr_key 分组”改为“按 path 分组”。
2. 让同一 `path` 下的多个参数（不同 `attr_key`）聚合到同一个折叠组选项卡。
3. 修正 Dataset 卡片元信息展示可读性：`shape` 与 `dtype` 分两行显示。
4. 保持现有预览链路不变（`sig_preview_requested(file, source, kind)`）。

## 2. 实现策略

### 2.1 参数分组策略

1. 分组键：`source.path`
2. 组头显示：`<path>` + `(<count>)`
3. 组内项显示：`attr_key`（标题） + `summary_text`（摘要） + `Open`
4. 组排序：`path` 升序
5. 组内排序：`attr_key` 升序（缺失时按空串参与排序）

### 2.2 选中联动

1. 参数项打开时按 `(source_path, attr_key)` 匹配选中。
2. 命中组自动展开。
3. Dataset 打开时清空所有参数项选中态。

### 2.3 Dataset 元信息展示

1. Dataset 卡片中单独渲染两条 Caption：
   - `shape: (...)`
   - `dtype: ...`
2. 避免将 shape/dtype 挤压在同一行造成可读性问题。

## 3. 影响范围

1. `services/h5_source_card_service.py`
   - 新增/调整 path 分组数据模型与分组构建函数。
2. `widgets/parameter_attr_group_card.py`
   - 组头语义改为 path，组内标题改为 attr_key。
3. `pages/viewer_page.py`
   - 渲染 Parameters 时调用 path 分组构建逻辑。
4. `widgets/h5_source_card.py`
   - Dataset 元信息改为两行。
5. `tests/test_source_card_service.py`
   - 分组单测从 attr_key 分组改为 path 分组。
6. `tests/test_parameter_attr_group_card.py`
   - 组件行为断言更新为 path 分组语义。

## 4. 验收标准

1. 同路径参数被聚合到同一个折叠组选项卡。
2. 不同路径参数分属不同组选项卡。
3. 组内项标题为 attr_key，点击 Open 信号正确。
4. 参数项选中后所属组自动展开，其他项取消选中。
5. Dataset 卡片中 shape/dtype 分两行展示。
6. 全量 `unittest` 通过。

## 5. 风险与对策

1. 风险：变更分组键后旧测试断言失效。
   - 对策：同步更新服务层与组件层测试。
2. 风险：UI 文案调整影响既有视觉密度。
   - 对策：仅调整 dataset 元信息行，不改缩略图尺寸和主布局。

## 6. 实施结果（2026-03-30）

### 6.1 已完成项

1. Parameters 分组由 `attr_key` 调整为 `path`，组内按 `attr_key` 排序。
2. 组头显示 `group_path + (count)`，组内显示 `attr_key + summary + Open`。
3. Dataset 卡片元信息改为两行：`shape: ...` 与 `dtype: ...`。
4. Dataset 卡片增加稳定高度，修复右侧面板压扁导致文本不可读问题。
5. Datasets 与 Parameters 分组布局改为紧凑模式，修复两组之间大间隔问题。

### 6.2 兼容性说明

1. 保留 `build_parameter_attr_groups()` 作为兼容别名；实际行为已切换为按 `path` 分组。
2. 预览链路保持不变：`sig_preview_requested(file, source, kind)` 与 `PreviewPage.open_source(...)` 未改签名。

### 6.3 验证结果

1. 相关测试通过：
   - `uv run python -m unittest tests.test_source_card_service tests.test_parameter_attr_group_card tests.test_h5_source_card_widget tests.test_viewer_layout_spacing -v`
2. 全量测试通过：
   - `uv run python -m unittest discover -s tests -v`
   - 结果：`34 passed`
