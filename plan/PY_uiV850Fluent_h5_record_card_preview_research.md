# PY_uiV850Fluent: 患者检查 H5 读取与卡片预览模块调研

## 1. 调研范围与结论

本次调研的目标模块是 `PY_uiV850Fluent/app` 中“按患者展示检查记录，并以卡片形式预览 H5 内容”的实现。

结论先行：

- 记录卡片主入口是 `app/pmgt/ui_Records_listview.py`，并非 `analysis` 页面。
- 记录卡片展示依赖两类 H5 读取：
  - 图像缩略图读取：`app/common/fcn_thumbnail_generator.py`。
  - 检查元信息读取（模式、眼别）：`app/prev/rec/fcn_select_file_save_h5.py` 的 `read_rec_info()`。
- 点击卡片 `View` 后，通过全局信号 `appState.sig_result_show(path)` 进入结果页，再由 `analysis` 子模块按需读取 `OCT/HD/CAM/Parameters/analysis`。

## 2. 核心文件定位

- 记录卡片列表页：`PY_uiV850Fluent/app/pmgt/ui_Records_listview.py:37`
- 缩略图读取器：`PY_uiV850Fluent/app/common/fcn_thumbnail_generator.py:14`
- 参数读取器（Mode/Scan）：`PY_uiV850Fluent/app/prev/rec/fcn_select_file_save_h5.py:155`
- 患者管理容器页（切换到记录列表）：`PY_uiV850Fluent/app/pmgt/ui_patient_super_page.py:11`
- 主窗口信号总线连接：`PY_uiV850Fluent/app/view/main_window.py:73`
- 结果页刷新入口：`PY_uiV850Fluent/app/analysis/ui_analysis_result_page.py:56`
- 全局状态与信号定义：`PY_uiV850Fluent/app/svc/app_sysstate.py:7`

## 3. 运行时链路（从患者到卡片）

### 3.1 患者选择后进入记录页

- 患者列表卡片的“View Exam”动作会发信号：
  - `appState.sig_current_pid_set.emit(patient_id)`
  - `appState.sig_record_show.emit()`
  - 代码位置：`PY_uiV850Fluent/app/pmgt/ui_list_patients_flpage.py:304`
- `sig_current_pid_set` 被 `SqlBaseCls.set_current_pid()` 监听，更新 `appState.current_patient`：
  - 代码位置：`PY_uiV850Fluent/app/svc/fcn_sql_base.py:59`
- `PatientSuperPage` 监听 `sig_record_show`，切到记录页并刷新：
  - `self.records_list_view.on_refresh()`
  - 代码位置：`PY_uiV850Fluent/app/pmgt/ui_patient_super_page.py:51`

### 3.2 记录卡片生成

`RecordsListView.create_record_cards()` 的关键逻辑：

- 读取当前患者记录 ID 列表：`json_get_records(patient_info)`
- 按 `data_path/patient_id/{record}.h5` 拼路径
- 文件存在才创建 `RecordCard(file_path, file_name)`
- 代码位置：`PY_uiV850Fluent/app/pmgt/ui_Records_listview.py:94`

数据来源说明：

- 记录列表不扫描磁盘目录，而是来自 DB 字段 `user_records`（字符串化列表）。
- 解析逻辑在 `json_get_records()` 中，使用 `ast.literal_eval`。
- 代码位置：`PY_uiV850Fluent/app/pmgt/fcn_file_manage.py:38`

## 4. RecordCard 如何读取 H5 并预览

`RecordCard.setupUI()` 会同步读取 H5，用于构建卡片 UI（缩略图 + 模式 + 眼别 + 时间）：

- 代码位置：`PY_uiV850Fluent/app/pmgt/ui_Records_listview.py:161`

### 4.1 缩略图策略

调用链：

- `RecordCard.create_thumbnail()`
- `create_thumbnail_from_h5(self.file_path, size=(80, 80))`

代码位置：

- `PY_uiV850Fluent/app/pmgt/ui_Records_listview.py:211`
- `PY_uiV850Fluent/app/common/fcn_thumbnail_generator.py:14`

实现细节：

- 优先读取 `HD` 数据集，若存在则直接按灰度图生成 QImage。
- 若无 `HD`，回退到 `OCT` 数据集并取中间帧（`shape[0] // 2`）。
- `OCT` 若是高位深，按最大值归一化到 `uint8`。
- 生成后统一逆时针旋转 90 度，再缩放到卡片尺寸。
- 任何异常（文件损坏/缺数据集）返回灰色默认缩略图。

对应代码：

- `PY_uiV850Fluent/app/common/fcn_thumbnail_generator.py:27`
- `PY_uiV850Fluent/app/common/fcn_thumbnail_generator.py:53`
- `PY_uiV850Fluent/app/common/fcn_thumbnail_generator.py:87`
- `PY_uiV850Fluent/app/common/fcn_thumbnail_generator.py:104`

### 4.2 模式与眼别读取

调用：`read_rec_info(file_path, ParaType.MODE)`

- 代码位置：`PY_uiV850Fluent/app/pmgt/ui_Records_listview.py:175`

`read_rec_info()` 读取方式：

- 打开 H5，读取 `Parameters/ModeParameters` 的 attributes。
- 返回 dict，RecordCard 使用 `mode_name` 与 `Eye` 字段。
- `Eye` 映射：`0 -> OD`，`1 -> OS`，否则 Unknown。

代码位置：

- `PY_uiV850Fluent/app/prev/rec/fcn_select_file_save_h5.py:164`
- `PY_uiV850Fluent/app/prev/rec/fcn_select_file_save_h5.py:217`
- `PY_uiV850Fluent/app/pmgt/ui_Records_listview.py:179`

### 4.3 时间显示

- 卡片时间不是读取 H5 内部 timestamp，而是读取文件修改时间：
  - `os.path.getmtime(self.file_path)`
- 代码位置：`PY_uiV850Fluent/app/pmgt/ui_Records_listview.py:197`

## 5. 卡片点击后的结果页联动

### 5.1 从卡片到结果页

- `RecordCard.view_record()` 发射 `appState.sig_result_show.emit(self.file_path)`。
- 代码位置：`PY_uiV850Fluent/app/pmgt/ui_Records_listview.py:233`

`sig_result_show` 被两个模块消费：

- `MainWindow.on_result_show(path)`：显示“Reading...”并切到 Analysis 导航页。
  - 代码位置：`PY_uiV850Fluent/app/view/main_window.py:159`
- `analysis_result_class.refresh(h5filename)`：重建结果 viewer 并加载新文件。
  - 代码位置：`PY_uiV850Fluent/app/analysis/ui_analysis_result_page.py:41`

### 5.2 结果页内部的 H5 读取

`show_result_class` 初始化时会创建三类图像组件：

- `ImageDisplay` 读取 `OCT`（序列）
- `HDImageDisplay` 读取 `HD`
- `CAMImageDisplay` 读取 `CAM`

代码位置：`PY_uiV850Fluent/app/analysis/ui_analysis_result_page.py:108`

具体读取器：

- OCT: `PY_uiV850Fluent/app/analysis/ui_seq_image_display.py:46`
- HD: `PY_uiV850Fluent/app/analysis/ui_hd_image_display.py:18`
- CAM: `PY_uiV850Fluent/app/analysis/ui_cam_image_display.py:48`

信息卡片：

- `InfoCard` 再次读取 `Parameters/ModeParameters`。
  - `PY_uiV850Fluent/app/analysis/ui_info_card.py:37`
- `AnaResCard` 读取 `analysis` 组（若存在）。
  - `PY_uiV850Fluent/app/analysis/ui_ana_res_card.py:47`

## 6. H5 数据结构约定（写入端 vs 读取端）

### 6.1 写入端

- `OCT` / `RAW`：采集时由 `H5Save` 写入 `data.h5`。
  - 代码位置：`PY_uiV850Fluent/app/prev/core/fcn_saveh5.py:42`
- `Parameters/ScanParameters` 与 `Parameters/ModeParameters`：
  - 保存重建信息时写入。
  - 代码位置：`PY_uiV850Fluent/app/prev/rec/fcn_select_file_save_h5.py:99`
- `HD`：后处理注册后写入（追加到同一 h5）。
  - 代码位置：`PY_uiV850Fluent/app/prev/rec/fcn_reg_img.py:163`
- `CAM`：相机采集缓存完成后写入。
  - 代码位置：`PY_uiV850Fluent/app/prev/ui_cam_show_window.py:543`

### 6.2 读取端

- 记录卡片缩略图：优先 `HD`，回退 `OCT` 中间帧。
  - `PY_uiV850Fluent/app/common/fcn_thumbnail_generator.py:29`
- 记录卡片元信息：`Parameters/ModeParameters.attrs`。
  - `PY_uiV850Fluent/app/pmgt/ui_Records_listview.py:175`
- 结果页：`OCT + HD + CAM + Parameters + analysis` 组合读取。
  - `PY_uiV850Fluent/app/analysis/ui_analysis_result_page.py:264`

## 7. 记录新增与列表刷新机制

从保存到卡片刷新的链路：

- 结果页点击 Save：`SaveCancelButton.on_save()`
- 生成时间戳并落盘到患者目录：`saveh5_target(appPrevState.target_directory)`
- 发信号：
  - `sig_pid_update(timestamp)` 更新当前患者 `user_records`
  - `sig_pidlist_refresh()` 刷新患者列表计数
  - `sig_record_show()` 回到记录卡片页

代码位置：

- `PY_uiV850Fluent/app/analysis/ui_save_cancel_button.py:86`
- `PY_uiV850Fluent/app/prev/rec/fcn_select_file_save_h5.py:15`
- `PY_uiV850Fluent/app/svc/fcn_sql_base.py:67`

`target_directory` 设置逻辑：

- 根据当前患者拼 `data_path/patient_id`。
- 在 `sig_new_record` 触发时更新。
- 代码位置：`PY_uiV850Fluent/app/pmgt/fcn_create_new_records.py:11`

## 8. 该模块当前实现特征与限制

### 8.1 已实现

- 患者维度记录列表（按 DB 的 `user_records`）
- 每条记录 H5 卡片预览（缩略图 + mode + eye + modified time）
- 卡片点击一键进入 analysis 结果页
- 缺失数据容错（缩略图失败回退默认图）

### 8.2 未完成或风险点

- `RecordCard.delete_record()` 还是 TODO，右键菜单删除未落地。
  - `PY_uiV850Fluent/app/pmgt/ui_Records_listview.py:236`
- 列表过滤框（All/Last Week/Last Month）仅创建 UI，未绑定任何筛选逻辑。
  - `PY_uiV850Fluent/app/pmgt/ui_Records_listview.py:60`
- 记录顺序依赖 `user_records` 列表写入顺序，未显式按时间排序。
- `json_get_records()` 假设 `current_patient` 有效，调用方需保证非空。
  - `PY_uiV850Fluent/app/pmgt/fcn_file_manage.py:43`

## 9. 对 `PY_h5-data-ui` 的可复用拆分建议

如果在 `py_modules/PY_h5-data-ui` 重建同能力，建议拆成 4 层：

- 数据访问层
  - `H5RecordReader`: 读取 `ModeParameters`, `OCT/HD/CAM` 可用性, 文件时间。
- 缩略图层
  - `ThumbnailService`: 完全复用当前 HD优先/OCT回退/默认图策略。
- 视图模型层
  - `RecordCardViewModel`: `file_path`, `mode_label`, `eye_label`, `timestamp`, `thumbnail`。
- UI 层
  - `RecordsListView` + `RecordCard`（仅渲染与交互，不直接操作 h5py）。

这样可以把 `PY_uiV850Fluent` 里当前“UI 直接读文件”的耦合降下来，后续测试也更容易写。

## 10. 一句话总览

`PY_uiV850Fluent` 的“患者检查 H5 卡片预览”是以 `ui_Records_listview.py` 为中心，借助 `read_rec_info()` + `create_thumbnail_from_h5()` 同步读取单个 H5 的元信息和图像缩略图，再通过 `sig_result_show(path)` 跳转到 `analysis` 页面做完整数据展示。
