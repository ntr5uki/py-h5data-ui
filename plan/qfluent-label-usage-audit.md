# QFluent Label 使用调研（2026-02-26）

## 1. 调研目标

确认当前项目中是否已经覆盖使用以下 QFluent Label 类型：

1. `FluentLabelBase`（抽象基类）
2. `CaptionLabel`
3. `BodyLabel`
4. `StrongBodyLabel`
5. `SubtitleLabel`
6. `TitleLabel`
7. `LargeTitleLabel`
8. `DisplayLabel`

并补充检查是否已有“Label 颜色自定义”相关代码。

## 2. 调研方法

在 `src/` 和 `tests/` 目录执行关键字检索：

1. `rg -n "\b<LabelClass>\b" src tests`
2. `rg -l "\b<LabelClass>\b" src tests`
3. `rg -n "setTextColor|setStyleSheet\(|qproperty-textColor|textColor" src/py_h5_data_ui`

## 3. 调研结果

### 3.1 覆盖情况总表

1. `FluentLabelBase`: 0（未直接使用，符合其抽象基类定位）
2. `CaptionLabel`: 13（已使用）
3. `BodyLabel`: 13（已使用）
4. `StrongBodyLabel`: 8（已使用）
5. `SubtitleLabel`: 2（已使用）
6. `TitleLabel`: 0（未使用）
7. `LargeTitleLabel`: 0（未使用）
8. `DisplayLabel`: 0（未使用）

### 3.2 当前已使用的 Label 主要分布

1. `CaptionLabel`：
   - `src/py_h5_data_ui/widgets/h5_file_card.py`
   - `src/py_h5_data_ui/pages/config_page.py`
   - `src/py_h5_data_ui/pages/viewer_page.py`
   - `src/py_h5_data_ui/pages/preview_page.py`
2. `BodyLabel`：
   - `src/py_h5_data_ui/widgets/h5_file_card.py`
   - `src/py_h5_data_ui/pages/base_page.py`
   - `src/py_h5_data_ui/pages/home_page.py`
   - `src/py_h5_data_ui/pages/config_page.py`
   - `src/py_h5_data_ui/pages/viewer_page.py`
   - `src/py_h5_data_ui/pages/preview_page.py`
3. `StrongBodyLabel`：
   - `src/py_h5_data_ui/widgets/h5_file_card.py`
   - `src/py_h5_data_ui/pages/home_page.py`
   - `src/py_h5_data_ui/pages/config_page.py`
   - `src/py_h5_data_ui/pages/preview_page.py`
4. `SubtitleLabel`：
   - `src/py_h5_data_ui/pages/base_page.py`

### 3.3 颜色自定义代码检查

1. 未检索到针对 Label 的 `setTextColor` / `textColor` 自定义代码。
2. 当前仅发现一处与 `ScrollArea` 相关的 `setStyleSheet`，不属于 Label 文本色定制。

## 4. 结论

当前项目**没有**把这组 Label 全部使用上：

1. 已使用：`CaptionLabel`、`BodyLabel`、`StrongBodyLabel`、`SubtitleLabel`
2. 未使用：`TitleLabel`、`LargeTitleLabel`、`DisplayLabel`
3. `FluentLabelBase` 作为抽象基类未直接实例化，属于正常情况。

## 5. 后续建议（可选）

1. 若后续引入层级更强的页面标题，可在 `Home/Preview` 页评估 `TitleLabel` 或 `LargeTitleLabel`。
2. 若需要强调大数字或醒目提示，再考虑 `DisplayLabel`，避免无场景强行引入。
3. 若要实现主题差异化文本色，再按组件级别补充 Label 颜色策略。
