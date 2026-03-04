# 第一步代码迁移计划：从 `PY_uiV850Fluent/app` 提取可复用能力到 `PY_h5-data-ui`

## 1. 计划目的

本文件是“完整实现前”的迁移准备计划，目标是先把 `PY_uiV850Fluent\app` 里可复用、低耦合的代码迁移到 `py_modules\PY_h5-data-ui`，形成可迭代的基础层，再进入完整功能开发。

对应关系：

1. 本计划是 `plan/folder-scan-card-preview-octplotter-plan.md` 的前置实施步骤。
2. 本计划只做“代码迁移与解耦”，不追求一次性把全部需求做完。

## 2. 第一步范围（严格控制）

本步只迁移“读取+预览”相关基础能力，不迁移患者与采集流程。

纳入范围：

1. H5 缩略图读取与主备回退策略。
2. H5 元信息读取（最小子集，仅保留预览需要的数据）。
3. 卡片 UI 的结构样式（去患者字段版本）。
4. Viewer 页面与上述能力的最小集成（可看到卡片、可点击打开事件回调）。

不纳入范围：

1. `appState` 全局信号系统。
2. 患者数据库与 `user_records` 逻辑。
3. 保存/删除检查记录流程。
4. 采集线程、硬件控制、HD 注册后处理。
5. `octplotter` 翻页完整链路（放到下一阶段功能实现）。

## 3. 源码迁移映射（Source -> Target）

## 3.1 直接可迁移（需轻度改造）

1. `PY_uiV850Fluent/app/common/fcn_thumbnail_generator.py`  
   -> `py_modules/PY_h5-data-ui/src/py_h5_data_ui/services/h5_thumbnail_service.py`

迁移内容：

1. `create_thumbnail_from_h5()` 主逻辑。
2. 默认缩略图生成逻辑。
3. 数据集优先/回退读取机制（改为可传入路径，不写死 `HD/OCT`）。

改造要求：

1. 去掉对 `app.svc.fcn_sys_logger` 的依赖，改为标准 `logging`。
2. 数据集路径支持 `"/HD"`、`"/OCT"` 这种绝对式路径。
3. 保持失败兜底（灰底图）行为一致。

2. `PY_uiV850Fluent/app/prev/rec/fcn_select_file_save_h5.py`（只取读取部分）  
   -> `py_modules/PY_h5-data-ui/src/py_h5_data_ui/services/h5_meta_service.py`

迁移内容：

1. `ParaType`（可重命名为更中性的枚举）。
2. `read_rec_info()` 的读取逻辑核心（仅 Parameters 读取）。

改造要求：

1. 只保留读取函数，剔除 `saveh5_target/move_h5_files/save_rec_info` 等写入相关代码。
2. 读取失败返回 `None` 或空字典，避免异常直接抛到 UI。
3. 增加“组不存在时”统一返回格式，避免 UI 判断分叉。

## 3.2 结构借鉴迁移（重写优先，不做原样复制）

1. `PY_uiV850Fluent/app/pmgt/ui_Records_listview.py`  
   -> `py_modules/PY_h5-data-ui/src/py_h5_data_ui/widgets/h5_file_card.py`  
   -> `py_modules/PY_h5-data-ui/src/py_h5_data_ui/pages/viewer_page.py`

借鉴内容：

1. 卡片布局骨架（缩略图 + 信息 + 操作按钮）。
2. 滚动容器和卡片列表刷新方式。

必须删除：

1. 患者标题、患者字段、`appState` 事件。
2. `json_get_records()`、患者目录拼装逻辑。

改造目标：

1. 卡片信息只保留：文件名、绝对路径、修改时间。
2. 打开事件改为本地信号：`sig_open_h5(path: str)`。

## 3.3 暂不迁移（后续阶段处理）

1. `PY_uiV850Fluent/app/analysis/ui_seq_image_display.py`（先不迁，后续为翻页读取服务做精简版）。
2. `PY_uiV850Fluent/app/analysis/ui_analysis_result_page.py`（依赖大且耦合高）。
3. `PY_uiV850Fluent/app/svc/*`（全局状态、数据库、系统配置）。

## 4. 目标目录规划（迁移后）

建议在 `PY_h5-data-ui` 内新增以下结构：

1. `src/py_h5_data_ui/services/`
2. `src/py_h5_data_ui/widgets/`
3. `src/py_h5_data_ui/models/`（可选，放轻量 DTO）

建议新增文件：

1. `src/py_h5_data_ui/services/h5_thumbnail_service.py`
2. `src/py_h5_data_ui/services/h5_meta_service.py`
3. `src/py_h5_data_ui/services/file_scan_service.py`（虽然不是从旧项目复制，但第一步可先建）
4. `src/py_h5_data_ui/widgets/h5_file_card.py`

建议修改文件：

1. `src/py_h5_data_ui/pages/viewer_page.py`（接入新卡片和扫描结果渲染）
2. `src/py_h5_data_ui/pages/config_page.py`（预留主备 dataset 配置项）
3. `pyproject.toml`（补齐 `h5py`、`numpy` 依赖）

## 5. 迁移执行顺序（Step-1 Task Breakdown）

### T1: 服务层迁移（先功能，后 UI）

1. 迁移并改造 `thumbnail` 逻辑到 `h5_thumbnail_service.py`。
2. 迁移并精简 `read_rec_info` 到 `h5_meta_service.py`。
3. 新建 `file_scan_service.py`，提供目录扫描（递归参数可选）。

验收点：

1. 三个服务函数可在独立脚本中调用。
2. 对损坏/缺失数据集 H5 能稳定返回兜底结果。

### T2: 卡片组件迁移

1. 新建 `h5_file_card.py`，复用旧卡片的视觉骨架。
2. 移除患者相关字段，保留文件信息。
3. 暴露 `sig_open_h5(path)`。

验收点：

1. 单卡片可独立渲染。
2. 点击打开按钮可发出路径信号。

### T3: Viewer 页面最小接入

1. 在 `viewer_page.py` 接入扫描结果列表。
2. 使用新卡片渲染扫描到的 H5。
3. 卡片点击先接“占位打开回调”（打印或弹提示），不做完整 plotter。

验收点：

1. 输入目录后能看到卡片列表。
2. 卡片缩略图遵循主备回退（配置先用默认值）。

### T4: 配置页预埋

1. 在 `config_page.py` 增加两个输入框：主 dataset、备 dataset。
2. 先做到“内存生效”或“简单 JSON 持久化”。

验收点：

1. 修改配置后，重新扫描可看到缩略图策略变化。

## 6. 迁移准则（避免把旧耦合带进新项目）

1. 不复制 `appState` 体系；新项目用页面内状态 + 轻量 signal。
2. 不复制 `svc` 目录；跨模块通信只保留最小接口。
3. 所有迁移函数先“纯函数化/服务化”，再由 UI 调用。
4. 一次只迁一个能力块，保证每步可运行可回退。
5. 保持 API 命名中性（避免 `patient/record` 语义污染）。

## 7. 依赖与版本计划（第一步）

`pyproject.toml` 建议新增：

1. `h5py`
2. `numpy`

`octploter` 本步处理策略：

1. 先不接入运行链路，只在代码结构里预留 `open_h5_with_plotter(path)` 接口。
2. 第二步再接入 git 依赖与 SpinBox 翻页联动。

## 8. 第一阶段交付物清单

完成第一步后，仓库应至少包含：

1. 新增迁移后的服务层文件（thumbnail/meta/scan）。
2. 新增无患者字段的卡片组件。
3. Viewer 页能渲染“文件夹扫描结果卡片”。
4. Config 页有主备 dataset 输入项。
5. README 补充“第一步迁移已完成范围”。

## 9. 与下一阶段的衔接点

第一步完成后，下一阶段可直接进入：

1. 接入 `octploter.ImagePlotter` 实际显示。
2. 接入 `SpinBox` 页数控制与帧切换。
3. 增加多数据集显示策略（OCT/HD/CAM）与异常提示完善。

---

备注：本计划强调“先迁移、后实现”，优先把可复用旧代码沉淀成新项目的基础服务层，避免在完整功能开发时继续依赖旧项目耦合结构。
