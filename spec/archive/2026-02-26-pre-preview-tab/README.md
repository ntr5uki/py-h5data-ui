# Spec 文档目录

本目录用于存放项目规范、实施清单、参考映射和阶段进度。

## 文档清单

1. `spec/ui-skeleton-spec.md`  
   目标 1（界面骨架）产品与工程规范。
2. `spec/implementation-checklist.md`  
   目标 1 与目标 2 的执行清单和验收记录。
3. `spec/reference-map.md`  
   官方资料与本地模块映射关系。
4. `spec/step1-migration-status.md`  
   目标 2 的阶段进度状态（Step-1 完成 + Step-2 实施记录）。

## 当前阶段状态

1. 目标 1（UI 骨架）已完成。
2. 目标 2（文件夹扫描 + 卡片预览 + plotter）正在进行。
3. 目标 2 的 Step-1（代码迁移与解耦）已完成。
4. 当前处于目标 2 的 Step-2：Viewer 打开与交互联动阶段。

## 当前阶段范围（目标 2 / Step-2）

1. 在 Viewer 页接入 `octploter` 打开选中 H5 数据。
2. 使用 `SpinBox` 控制页号并联动 plotter 刷新。
3. 将扫描流程放入后台线程，减少目录扫描卡顿。
4. 保持不引入患者数据库、采集线程和全局 `appState` 耦合。

## 更新规则

当出现关键设计或阶段进展变更时，至少同步更新以下文件：

1. `spec/implementation-checklist.md`
2. `spec/step1-migration-status.md`
3. 根目录 `README.md`（若运行方式、依赖或目录结构变更）
