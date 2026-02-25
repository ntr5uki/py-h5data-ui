## PY h5-data UI

当前仓库处于第一阶段：界面骨架搭建。

### 先阅读

1. `spec/README.md`
2. `spec/ui-skeleton-spec.md`
3. `spec/implementation-checklist.md`
4. `spec/reference-map.md`

### 当前目标

基于 `PySide6 + QFluentWidgets (MSFluentWindow)` 完成可运行的三页面骨架：

1. Home
2. Viewer
3. Config

### 当前迁移进度（Step-1）

已开始从 `PY_uiV850Fluent/app` 迁移基础能力到本项目：

1. `services/file_scan_service.py`：文件夹 h5 扫描
2. `services/h5_thumbnail_service.py`：主/备 dataset 缩略图回退策略
3. `services/h5_meta_service.py`：`Parameters/ModeParameters` 读取
4. `widgets/h5_file_card.py`：去患者字段的文件卡片
5. `Viewer`/`Config` 页面已接入上述能力的最小流程

### 本地运行

```bash
uv sync
uv run python main.py
```
