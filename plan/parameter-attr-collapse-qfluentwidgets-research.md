# 参数同属性分组折叠方案调研（QFluentWidgets）

日期：2026-03-07

## 1. 目标

希望在 `Viewer` 右侧的 source/parameter 面板中，把“相同属性名（`attr_key`）”的参数归并到同一组里，并支持展开 / 收缩，降低参数列表重复度。

更具体地说：

1. 现在 H5 中每个 `attrs` 都被平铺成一个单独 parameter 项；
2. 当很多节点都带有相同属性名时，右侧列表会非常长；
3. 期望按“属性名”分组，例如把所有 `ScanMode`、`CenterWavelength`、`FrameRate` 放到各自分组里；
4. 默认只看到分组头，展开后再看到这个属性名对应的所有路径项。


## 2. 当前项目现状

### 2.1 参数来源目前是“完全平铺”的

当前 `list_h5_selectable_sources()` 会递归扫描 group / dataset 上的 `attrs`，并把每一个 `(path, attr_key)` 直接追加到 `parameters` 列表中，没有“按属性名分组”的中间层。

关键位置：

- `src/py_h5_data_ui/services/h5_selectable_source_service.py:38`
- `src/py_h5_data_ui/services/h5_selectable_source_service.py:70`
- `src/py_h5_data_ui/services/h5_selectable_source_service.py:76`
- `src/py_h5_data_ui/services/h5_selectable_source_service.py:100`

这意味着：

- 数据层已经能拿到所有 parameter；
- 但 UI 层拿到的是“扁平列表”，不是“属性名 -> 多个项”的结构；
- 所以当前 UI 没法天然做折叠分组。


### 2.2 当前 parameter 卡片也没有折叠能力

`H5SourceCard` 目前对 parameter 分支的处理方式是：

- 显示标题；
- 显示 `path@attr_key`；
- 显示摘要 / 若干 `value_lines`；
- 右侧一个 `Open` 按钮。

关键位置：

- `src/py_h5_data_ui/widgets/h5_source_card.py:52`
- `src/py_h5_data_ui/widgets/h5_source_card.py:85`
- `src/py_h5_data_ui/widgets/h5_source_card.py:97`

当前卡片是“一个 source 对应一个 card”，并没有组容器、头部展开按钮或子项区域。


## 3. QFluentWidgets 调研结果

### 3.1 当前项目使用版本

项目依赖里已经声明：

- `pyside6-fluent-widgets>=1.11.1`：`pyproject.toml:10`

当前本地虚拟环境中的包版本也是：

- `1.11.1`：`.venv/lib/python3.13/site-packages/qfluentwidgets/__init__.py:15`


### 3.2 QFluentWidgets 里有现成的“手风琴/折叠卡”体系

官方 API 文档和本地源码都能确认，相关组件至少包括：

1. `ExpandSettingCard`
2. `ExpandGroupSettingCard`
3. `SimpleExpandGroupSettingCard`
4. `SettingCardGroup`

参考：

- 官方 API 总览：<https://pyqt-fluent-widgets.readthedocs.io/en/latest/autoapi/qfluentwidgets/components/settings/index.html>
- 展开卡 API：<https://pyqt-fluent-widgets.readthedocs.io/zh-cn/stable/autoapi/qfluentwidgets/components/settings/expand_setting_card/index.html>
- 卡组 API：<https://pyqt-fluent-widgets.readthedocs.io/zh_CN/stable/autoapi/qfluentwidgets/components/settings/setting_card_group/index.html>


### 3.3 各组件适配度判断

#### A. `ExpandSettingCard`

这是基础的“可展开设置卡”。

从源码看：

- 继承自 `QScrollArea`；
- 内部维护 `viewLayout`；
- 通过 `setExpand()` / `toggleExpand()` 控制展开；
- 头部自带展开按钮和动画；
- `wheelEvent()` 里直接 `ignore()`，说明它放在外层 `ScrollArea` 中时，不会强行吞掉滚轮事件。

关键位置：

- `.venv/lib/python3.13/site-packages/qfluentwidgets/components/settings/expand_setting_card.py:198`
- `.venv/lib/python3.13/site-packages/qfluentwidgets/components/settings/expand_setting_card.py:254`
- `.venv/lib/python3.13/site-packages/qfluentwidgets/components/settings/expand_setting_card.py:257`

适用性判断：

- **能做折叠**；
- 但它更像一个“基础容器”；
- 如果要在里面装很多同构 parameter 行，需要自己维护 item widget、分隔线和布局细节；
- **可用，但不是这次需求的最优直接方案**。


#### B. `ExpandGroupSettingCard`

这是更贴近当前需求的组件。

从源码看：

- 它继承自 `ExpandSettingCard`；
- 提供 `addGroupWidget()`，可以往展开区域塞任意自定义子项；
- 提供 `addGroup()`，可以快速创建一行“图标 + 标题 + 描述 + 右侧 widget”；
- 自动插入 `GroupSeparator` 分隔线；
- 支持 `removeGroupWidget()`。

关键位置：

- `.venv/lib/python3.13/site-packages/qfluentwidgets/components/settings/expand_setting_card.py:383`
- `.venv/lib/python3.13/site-packages/qfluentwidgets/components/settings/expand_setting_card.py:393`
- `.venv/lib/python3.13/site-packages/qfluentwidgets/components/settings/expand_setting_card.py:404`
- `.venv/lib/python3.13/site-packages/qfluentwidgets/components/settings/expand_setting_card.py:428`

适用性判断：

- **非常适合“一个分组头 + 多个 parameter 行”的场景**；
- 如果 parameter 子项只需要“路径 + 简短说明 + Open 按钮”，直接 `addGroup()` 就够；
- 如果 parameter 子项仍需保留当前多行摘要展示，可以用 `addGroupWidget(custom_widget)`，灵活度更高。


#### C. `SimpleExpandGroupSettingCard`

这是 `ExpandGroupSettingCard` 的一个简化变种。

源码差异主要在 `_adjustViewSize()`：

- `ExpandGroupSettingCard` 用 `sum(w.sizeHint().height() + 3 for w in self.widgets)` 计算高度；
- `SimpleExpandGroupSettingCard` 则直接用 `self.viewLayout.sizeHint().height()`。

关键位置：

- `.venv/lib/python3.13/site-packages/qfluentwidgets/components/settings/expand_setting_card.py:454`
- `.venv/lib/python3.13/site-packages/qfluentwidgets/components/settings/expand_setting_card.py:463`

适用性判断：

- **如果子项高度比较规则，两个都能用**；
- **如果子项里有自动换行文本、不同高度的自定义 widget，`SimpleExpandGroupSettingCard` 更稳一些**。

这条判断是基于源码行为做的工程推断，不是官方明确结论。


#### D. `SettingCardGroup`

这是“卡片组”容器，不是折叠卡本身。

从源码看：

- 提供标题；
- 内部用 `ExpandLayout` 管理多个 setting card；
- 支持 `addSettingCard()` / `addSettingCards()`。

关键位置：

- `.venv/lib/python3.13/site-packages/qfluentwidgets/components/settings/setting_card_group.py:12`
- `.venv/lib/python3.13/site-packages/qfluentwidgets/components/settings/setting_card_group.py:35`

适用性判断：

- 适合做外层容器，例如：
  - 一个 `Datasets` 组
  - 一个 `Parameters` 组
- 但它自己**不负责展开/收缩**。


## 4. 推荐方案

## 4.1 推荐结论

**推荐组合：`SettingCardGroup` + `SimpleExpandGroupSettingCard`。**

建议结构如下：

1. 右侧面板保持 dataset / parameter 分区；
2. dataset 继续沿用当前 `H5SourceCard`；
3. parameter 改成“按 `attr_key` 分组”的折叠卡；
4. 每个 `attr_key` 对应一个 `SimpleExpandGroupSettingCard`；
5. 分组展开后，里面列出该属性名对应的所有 `(path, attr_key)` 项；
6. 每个子项保留 `Open` 能力，点击后仍然走当前 `sig_open_source` 流程。


### 4.2 为什么推荐它

原因有四个：

1. **和需求语义最贴近**：
   - 需求是“同属性参数分组后可展开/收缩”；
   - `ExpandGroupSettingCard` 本来就是“一个头 + 多个组项”的手风琴卡。

2. **避免重复造轮子**：
   - 展开按钮、旋转动画、边框形态、展开高度计算、组分隔线，库里已经有；
   - 没必要再在 `CardWidget` 上自己做一套折叠动画。

3. **更容易控制复杂度**：
   - 当前 `H5SourceCard` 是单卡模型；
   - 如果硬在它上面加折叠，会把“单项展示”和“分组容器”揉在一起；
   - 用单独的 group card，职责更清晰。

4. **适合未来继续扩展**：
   - 后续如果要在组头上加“计数 / 批量展开 / 筛选命中数 / 异常提示”，更自然；
   - 后续如果 parameter 预览做出来，也能在分组中保留 path 粒度的选择入口。


## 5. 推荐的信息架构

建议右侧参数区的层次改成：

```text
Parameters
├── ScanMode (12)
│   ├── /Parameters/Scan@ScanMode
│   ├── /Parameters/ModeA@ScanMode
│   └── /Data/Raw@ScanMode
├── CenterWavelength (4)
│   ├── /Parameters/OCT@CenterWavelength
│   └── ...
└── FrameRate (2)
    ├── /Config@FrameRate
    └── /OCT@FrameRate
```

组头建议展示：

- 标题：`attr_key`
- 副标题：`{count} 个位置` / `示例值：xxx`

组内子项建议展示：

- 标题：`path`
- 副标题：当前 value 的摘要
- 右侧：`Open`


## 6. 具体实现建议

### 6.1 数据层不要直接改平铺接口，建议新增“分组视图模型”

不建议一上来就改 `list_h5_selectable_sources()` 的返回结构，因为当前 dataset/parameter 打开流程已经依赖它。

更稳妥的办法是：

1. 保留原始 `H5SelectableSource` 平铺列表；
2. 保留现有 `build_source_card_data()`；
3. 新增一层专门给 UI 的 parameter 分组函数。

建议新增的数据结构：

```python
@dataclass(frozen=True, slots=True)
class ParameterGroupItemData:
    path: str
    attr_key: str
    title: str
    subtitle: str
    value_summary: str | None
    value_lines: list[str]


@dataclass(frozen=True, slots=True)
class ParameterAttrGroupData:
    attr_key: str
    count: int
    header_summary: str | None
    items: list[ParameterGroupItemData]
```
```

建议新增函数：

```python
def build_parameter_attr_groups(
    sources: Sequence[H5SourceCardData],
) -> list[ParameterAttrGroupData]:
    ...
```
```

分组键：

- 直接用 `attr_key`

组内排序建议：

- 先按 `path`
- 再按现有原始顺序或字典序

组头摘要建议：

- 如果组内所有值文本一致，可显示该值；
- 如果不一致，只显示 `count`，或显示“多值”；
- 不建议把第一条值直接当成“组头真实值”，否则容易误导。


### 6.2 UI 层建议新增独立 widget，而不是硬改 `H5SourceCard`

建议新增：

- `src/py_h5_data_ui/widgets/parameter_attr_group_card.py`

建议职责：

- 一个 widget 负责一个 `attr_key` 分组；
- 继承 `SimpleExpandGroupSettingCard`；
- 通过 `addGroupWidget()` 注入自定义 parameter 行；
- 对外暴露 `sig_open_source(path, kind)`，和当前 `H5SourceCard` 接口尽量保持一致。


### 6.3 组内子项建议自定义 row widget

有两种实现方式：

#### 方案 A：直接用 `addGroup()`

适合子项内容很简单时：

- 标题：`path`
- 描述：一行摘要
- 右侧：`Open`

优点：

- 代码最少；
- 完全复用现成样式。

缺点：

- 如果你想保留当前 `value_lines` 的多行信息，表达能力有限。


#### 方案 B：用 `addGroupWidget(custom_widget)`

适合当前项目，因为 parameter 现在本身已经有：

- `value_summary`
- `value_lines`
- 可能出现自动换行文本

优点：

- 能保留现有 parameter 信息密度；
- 更容易复用 `H5SourceCardData` 的展示数据；
- 更容易在后续加“当前选中高亮”。

缺点：

- 需要多写一个轻量 row widget。

**结论：本项目更推荐方案 B。**


### 6.4 Viewer 页面的接入方式

建议不要把 dataset 和 parameter 混在同一个列表里渲染。

建议改成：

1. dataset 仍渲染为一串 `H5SourceCard`
2. parameter 单独渲染为一个 `SettingCardGroup("Parameters")`
3. 该 group 内部添加多个 `ParameterAttrGroupCard`

这样做的好处：

- dataset 仍然保留“缩略图卡片”的视觉特征；
- parameter 使用“手风琴组卡”的信息层级；
- 两种 source 的交互模型更清晰。


## 7. 默认交互建议

建议默认行为如下：

1. **初始全部收起**
   - 当 parameter 量很大时，信息密度更可控。

2. **若当前选中的 parameter 属于某组，则该组自动展开**
   - 便于用户知道自己当前定位在哪一组。

3. **只有 1 项的小组也可以保持收起**
   - 保持交互一致性；
   - 如果希望减少点击，可考虑对 `count == 1` 的组默认展开。

4. **组头显示数量**
   - 如 `ScanMode (12)`；
   - 用户能快速感知“展开值不值”。

5. **组头摘要只显示“安全摘要”**
   - 示例值 / 多值 / 计数；
   - 避免把第一项值误认为整组值。


## 8. 为什么不推荐的替代方案

### 8.1 直接在 `H5SourceCard` 上加展开按钮

不推荐原因：

- `H5SourceCard` 目前语义是“一个 source 的展示卡”；
- 你要做的是“多个 source 的组容器”；
- 如果在原卡片里塞子列表，会让职责变混乱；
- 展开动画、边框过渡、分隔线也得自己补。


### 8.2 只用 `ExpandSettingCard` 自己拼子项

不推荐作为首选原因：

- 虽然能做，但还得自己补“组项行”模型；
- `ExpandGroupSettingCard` 已经把这层抽象准备好了；
- 直接跳过它，收益不大。


### 8.3 改成树控件（如 `TreeWidget` / `TreeView`）

不推荐作为第一步原因：

- 树控件当然也能实现分组折叠；
- 但当前页面整体是 card 风格，不是树/表风格；
- UI 风格会突然变掉；
- 迁移成本也高于 setting card 体系。


## 9. 风险与注意点

### 9.1 “同属性名”不等于“同值”

这是这次需求里最容易踩坑的点。

例如：

- `/A@ScanMode = Fast`
- `/B@ScanMode = Slow`

它们可以归为同一个 `ScanMode` 组，但**不能**在组头上直接显示 `ScanMode = Fast`，否则会造成误导。

建议组头只显示：

- `12 个位置`
- 或 `多值`
- 或 `示例：Fast`


### 9.2 长路径和多行文本的高度计算

parameter 的 `path` 很可能较长，摘要也可能换行。

因此更推荐：

- `SimpleExpandGroupSettingCard`
- 配合自定义 row widget

这样高度由 layout 的 `sizeHint()` 统一收敛，通常会比手工累加固定行高更稳。


### 9.3 当前 Preview 页对 parameter 仍是占位逻辑

当前 `PreviewPage` 在选中 `parameter` 时还是占位提示，不是真正预览。

因此本次“折叠分组”主要影响的是：

- Viewer 右侧 source 面板的可读性
- 参数选择效率

而不会改变 parameter 的渲染能力边界。


## 10. 建议实施顺序

建议按下面顺序落地：

1. 新增 parameter 分组 view model / service
2. 为该 service 增加 `unittest`
3. 新增 `ParameterAttrGroupCard`
4. 在 `ViewerPage` 中把 parameter 区改接到新组件
5. 保持 dataset 卡片逻辑不动
6. 最后再补“默认展开当前选中组”的交互优化


## 11. 我给出的最终建议

**最佳实现方向：**

- 数据层：新增“按 `attr_key` 分组”的 parameter view model
- 组件层：新增 `ParameterAttrGroupCard(SimpleExpandGroupSettingCard)`
- 页面层：在 `ViewerPage` 右侧把 parameter 区改成 `SettingCardGroup + 多个折叠组卡`

这条路线的优点是：

- 改动聚焦；
- 不破坏现有 dataset 卡片；
- 风格与 QFluentWidgets 体系一致；
- 后续可继续做搜索、高亮、默认展开、组头统计。

如果只是问“QFluentWidgets 有没有现成办法能做”，答案是：

**有，而且 `ExpandGroupSettingCard` / `SimpleExpandGroupSettingCard` 就是这次需求最贴近的现成基础件。**


## 12. 参考链接

- QFluentWidgets settings API：<https://pyqt-fluent-widgets.readthedocs.io/en/latest/autoapi/qfluentwidgets/components/settings/index.html>
- QFluentWidgets expand setting card API：<https://pyqt-fluent-widgets.readthedocs.io/zh-cn/stable/autoapi/qfluentwidgets/components/settings/expand_setting_card/index.html>
- QFluentWidgets setting card group API：<https://pyqt-fluent-widgets.readthedocs.io/zh_CN/stable/autoapi/qfluentwidgets/components/settings/setting_card_group/index.html>
- QFluentWidgets 仓库：<https://github.com/zhiyiYo/PyQt-Fluent-Widgets>
