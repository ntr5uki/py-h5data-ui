# PY_h5-data-ui 方案计划：基于文件夹扫描的 H5 卡片预览与 OCTPlotter 打开

## 1. 目标与范围

本计划只覆盖你提出的这组需求，不引入患者管理逻辑：

1. 新建“按文件夹路径扫描 H5 并预览”的流程（不依赖患者信息）。
2. 提供“递归扫描子文件夹”的复选框。
3. 保持卡片式预览。
4. 卡片中不显示患者信息。
5. 缩略图主/备数据集路径可在界面配置（默认主 `/HD`，备 `/OCT`）。
6. 点击卡片后，通过 `octplotter` 显示图像，并用 `qfluentwidgets` 的 `SpinBox` 调整页数。

非目标（本阶段不做）：

1. 不接入数据库。
2. 不做患者维度统计。
3. 不做打包发布。
4. 不做远程文件系统索引。

## 2. 现状与约束

### 2.1 当前项目状态

`py_modules/PY_h5-data-ui` 目前是 UI 骨架（三页面 Home/Viewer/Config），`ViewerPage` 仅占位。

### 2.2 依赖与接入约束

1. 你给的仓库地址是 `https://gitea.v6.evomedi.cn/mypc/octplotter`。
2. 现有项目里实际包名是 `octploter`（单 `t`），并提供 `ImagePlotter`：
   - `from octploter import ImagePlotter`
3. `ImagePlotter` 是独立绘图窗口（基于 `pyqtgraph`），可通过 `getDataFn()` + `update()` 实时切换显示帧。
4. 这意味着我们可在本 UI 里用 `SpinBox` 控制当前页，再调用 plotter `update()` 刷新画面。

## 3. 总体设计

## 3.1 页面分工

1. `Viewer` 页负责：
   - 路径输入与扫描
   - 递归选项
   - 卡片列表预览
   - 点击卡片打开 plotter
   - SpinBox 翻页
2. `Config` 页负责：
   - 缩略图数据集主路径配置（默认 `/HD`）
   - 缩略图数据集备用路径配置（默认 `/OCT`）

## 3.2 核心流程

1. 用户在 Viewer 输入目录路径，点击“扫描”。
2. 根据复选框决定是否递归，扫描所有 `.h5/.H5`。
3. 生成卡片列表：
   - 缩略图（主路径失败则回退备用路径）
   - 文件名
   - 文件路径
   - 修改时间
4. 用户点“打开”后：
   - 读取该 H5 用于显示的数据集（默认 `OCT`，后续可扩展）
   - 初始化 `ImagePlotter`（若未初始化）
   - `SpinBox` 范围绑定页数（0 ~ N-1）
   - 调整 `SpinBox` 即切换页并触发 `plotter.update()`

## 3.3 模块拆分（建议）

1. `services/file_scan_service.py`
   - 输入：root_path, recursive
   - 输出：h5 文件路径列表（按名称/时间排序）
2. `services/h5_preview_service.py`
   - 读取缩略图
   - 读取页数（用于 SpinBox）
   - 提供 dataset path 读取与回退机制
3. `models/viewer_state.py`
   - 保存当前扫描结果、当前文件、当前页索引
4. `widgets/h5_record_card.py`
   - 卡片 UI（无患者信息）
5. `controllers/octplotter_controller.py`
   - 封装 `ImagePlotter` 生命周期与 `update()` 调用

## 4. 详细功能设计

### 4.1 文件夹扫描（仅路径）

UI 控件（Viewer 页顶部工具栏）：

1. `LineEdit`：目录路径。
2. `PushButton`：选择目录。
3. `CheckBox`：递归扫描子目录。
4. `PrimaryPushButton`：开始扫描。
5. `CaptionLabel`：结果统计（如“共找到 132 个 h5 文件”）。

行为：

1. 非递归：只扫当前目录。
2. 递归：`rglob`/`os.walk` 扫全子树。
3. 过滤扩展名：`.h5`（大小写不敏感）。
4. 路径不存在或无权限时给出 InfoBar 错误提示。

实现建议：

1. 扫描放入 `QThread`/`QRunnable`，避免大目录卡 UI。
2. 结果加载后一次性刷新卡片列表。

### 4.2 卡片预览（去患者信息）

每张卡片建议字段：

1. 缩略图（80x80 或 96x96）。
2. 文件名。
3. 完整路径（可截断显示，悬浮显示全路径）。
4. 修改时间。
5. 打开按钮。

明确不显示：

1. 患者名。
2. 眼别。
3. 患者 ID。
4. 任何数据库字段。

### 4.3 缩略图主/备数据集可配置

配置项（Config 页）：

1. `thumbnail_primary_dataset`，默认 `/HD`
2. `thumbnail_fallback_dataset`，默认 `/OCT`

读取策略：

1. 先尝试主路径。
2. 不存在或数据无效时尝试备路径。
3. 若备路径是 3D 数据（如 OCT），取中间帧。
4. 两者都失败则显示默认灰底缩略图。

持久化建议：

1. 首版用 `json` 本地配置文件（如 `config/ui_settings.json`）。
2. 后续可迁移到 `QConfig`。

### 4.4 卡片打开 + OCTPlotter + SpinBox 翻页

Viewer 页底部或右侧增加“Plot 控制区”：

1. `SpinBox`：页号。
2. `BodyLabel`：`/ max_page`。
3. 可选：上一页/下一页按钮。

打开流程：

1. 点击卡片“打开”。
2. 加载该文件的目标数据集（建议首版固定 `OCT`，若不存在则提示）。
3. 保存 `current_volume` 到内存（numpy ndarray）。
4. 构造 `ImagePlotter(getDataFn=...)`：
   - `getDataFn` 返回 `current_volume[current_page]`。
5. 调 `showWindow()` + `update()` 显示。
6. `SpinBox.valueChanged` 更新 `current_page` 并调用 `update()`。

边界处理：

1. 若页数为 1，SpinBox 固定在 0 且禁用调节。
2. 打开新文件时重置 SpinBox 范围。
3. 若 plotter 窗口被关闭，再调 `showWindow()` 可重新打开。

## 5. 文件改动计划

建议新增/修改如下（以最小侵入方式）：

1. 修改：`src/py_h5_data_ui/pages/viewer_page.py`
   - 从占位页改为“路径扫描 + 卡片列表 + SpinBox 控制”主页面。
2. 修改：`src/py_h5_data_ui/pages/config_page.py`
   - 增加缩略图主/备数据集设置 UI。
3. 新增：`src/py_h5_data_ui/services/file_scan_service.py`
4. 新增：`src/py_h5_data_ui/services/h5_preview_service.py`
5. 新增：`src/py_h5_data_ui/services/settings_service.py`
6. 新增：`src/py_h5_data_ui/controllers/octplotter_controller.py`
7. 新增：`src/py_h5_data_ui/widgets/h5_record_card.py`
8. 修改：`pyproject.toml`
   - 增加 `octploter` 依赖（git 源或固定版本）。
9. 修改：`README.md`
   - 增加新功能运行说明与使用步骤。

## 6. 实施阶段（里程碑）

### M1: 扫描与卡片基础

1. 实现路径扫描（含递归复选框）。
2. 输出文件列表并渲染卡片。
3. 卡片字段仅保留文件相关信息。

验收：

1. 指定目录可扫描到 `.h5`。
2. 勾选递归后结果数增加（若子目录有 h5）。
3. 卡片无患者信息字段。

### M2: 缩略图可配置

1. Config 页新增主/备数据集路径输入。
2. Viewer 卡片缩略图应用主备回退策略。
3. 配置可持久化，重启后生效。

验收：

1. 修改主路径后可见缩略图来源变化。
2. 主路径缺失时能回退备用路径。
3. 双失败时显示默认图，不崩溃。

### M3: OCTPlotter 打开与翻页

1. 集成 `octploter.ImagePlotter`。
2. 卡片打开文件后显示图像窗口。
3. SpinBox 调页，plotter 同步切页更新。

验收：

1. 点击任一卡片能打开显示。
2. SpinBox 范围与页数一致。
3. 调节页数能实时更新图像。

## 7. 风险与对策

1. 风险：`octplotter` 仓库名与包名不一致（仓库 `octplotter`，import 为 `octploter`）。
   - 对策：在依赖文档中明确 import 名；CI/启动时做可用性检查。
2. 风险：大目录扫描阻塞 UI。
   - 对策：扫描异步化 + 扫描中禁用按钮。
3. 风险：不同 H5 数据集维度不一致（2D/3D/4D）。
   - 对策：首版只支持 2D 与 3D；其他维度给出错误提示。
4. 风险：`ImagePlotter` 是独立窗口，非嵌入式。
   - 对策：首版采用独立窗口方案；后续再评估嵌入式绘图控件替代。

## 8. 验收标准（对应你的原始需求）

1. 已提供“仅文件夹路径”扫描入口，不出现患者信息。  
2. 已提供复选框控制“是否递归扫描子目录”。  
3. 卡片预览保留。  
4. 卡片内容不含患者字段。  
5. 缩略图主/备数据集路径可在 UI 配置，默认 `/HD` + `/OCT`。  
6. 卡片打开后使用 `octplotter/octploter` 显示，并通过 `qfluentwidgets SpinBox` 调页。  

## 9. 可选后续增强（不影响本次交付）

1. 卡片列表排序（名称/时间/大小）。
2. 搜索过滤（按文件名）。
3. 批量预加载缩略图缓存（提升滚动性能）。
4. 多数据集显示切换（如 `OCT/HD/CAM` 选择）。
5. 最近路径历史与一键重扫。

---

如果你确认这版计划，我下一步可以直接按 M1-M3 开始落地代码。
