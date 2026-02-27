# 界面骨架规范（目标 1）

> 状态：已完成并进入维护阶段。当前功能迭代请同时参考 `spec/step1-migration-status.md` 与 `spec/implementation-checklist.md`。

## 1. 目标

基于以下技术栈，建立一个可运行的桌面应用界面骨架：

1. `PySide6`
2. `PySide6-Fluent-Widgets`
3. `MSFluentWindow`（主窗口基类）

本阶段目标结果：

1. 应用可正常启动；
2. 导航可正常切换；
3. 三个占位页面打通：
   - `Home`
   - `Viewer`
   - `Config`

## 2. 范围（In Scope）

1. Fluent 依赖声明与环境可运行性；
2. 应用入口、窗口初始化与事件循环；
3. 主窗口模块与页面模块拆分；
4. 导航项注册与默认页面设置；
5. 页面占位内容（不包含业务逻辑）。

## 3. 非范围（Out of Scope）

1. 数据源接入与数据读取流程；
2. 数据库/网络请求逻辑；
3. 实际表格与图表业务渲染；
4. 完整国际化流程；
5. 打包与发布流程。

## 4. 约束条件

1. 使用 `src` 包结构组织代码；
2. 不混装不同 Qt 绑定版本的 Fluent 包；
3. 第一版优先稳定和清晰，不追求复杂特性；
4. 以官方示例为“参考来源”，不作为项目源码依赖。

## 5. 规划目录结构

```text
.
├─ main.py
├─ pyproject.toml
├─ README.md
├─ spec/
│  ├─ README.md
│  ├─ ui-skeleton-spec.md
│  ├─ implementation-checklist.md
│  └─ reference-map.md
└─ src/
   └─ py_h5_data_ui/
      ├─ __init__.py
      ├─ app.py
      ├─ main_window.py
      └─ pages/
         ├─ __init__.py
         ├─ base_page.py
         ├─ home_page.py
         ├─ viewer_page.py
         └─ config_page.py
```

## 6. 功能性要求

1. 启动流程：
   - 创建唯一 `QApplication`
   - 创建并显示 `MainWindow`
   - 进入 Qt 事件循环
2. 主窗口行为：
   - 继承 `MSFluentWindow`
   - 注册 3 个子页面
   - 默认选中 `Home`
3. 页面约定：
   - 每个页面必须有唯一 `objectName`
   - 每个页面必须有标题与内容占位区域

## 7. 非功能性要求

1. 模块边界清晰（入口 / 窗口 / 页面）；
2. 模块导入无隐藏副作用；
3. 启动阶段异常可快速暴露（缺依赖、路由冲突等）。

## 8. 验收标准

1. 执行 `uv run python main.py` 能打开主窗口；
2. 点击导航项可切换页面内容；
3. 默认激活页面为 `Home`；
4. 关闭窗口后进程正常退出，无 traceback。

## 9. 风险与应对

1. `qfluentwidgets` 命名空间冲突风险：
   - 应对：仅保留 `PySide6-Fluent-Widgets`；
2. 上游示例变化导致参考偏移：
   - 应对：只抽取最小必需模式，降低耦合；
3. 首版过度设计：
   - 应对：严格限制在“占位骨架”层面。
