# 参考资料映射

## 1. 参考源优先级

1. 官方 PySide6 分支示例（最高优先级）  
   `https://github.com/zhiyiYo/PyQt-Fluent-Widgets/tree/PySide6`
2. ReadTheDocs API 文档  
   `https://pyqt-fluent-widgets.readthedocs.io/zh-cn/latest/`
3. 官方站组件文档  
   `https://qfluentwidgets.com/zh/pages/about/`

## 2. 关键页面与用途

1. `MSFluentWindow` API  
   `https://pyqt-fluent-widgets.readthedocs.io/zh-cn/latest/autoapi/qfluentwidgets/window/fluent_window/index.html`
2. 窗口骨架示例  
   `https://github.com/zhiyiYo/PyQt-Fluent-Widgets/tree/PySide6/examples/window/ms_fluent_window`
3. FluentWindow 多层导航示例  
   `https://github.com/zhiyiYo/PyQt-Fluent-Widgets/tree/PySide6/examples/window/fluent_window`
4. 导航行为示例  
   `https://github.com/zhiyiYo/PyQt-Fluent-Widgets/tree/PySide6/examples/navigation`

## 3. 本地模块映射规则

1. 窗口基类相关能力 -> `src/py_h5_data_ui/main_window.py`
2. 应用启动流程 -> `src/py_h5_data_ui/app.py`
3. 页面模板与占位 -> `src/py_h5_data_ui/pages/*.py`

## 4. 资料使用约束

1. 只“参考模式”，不直接复制上游复杂目录结构。
2. 首版仅抽取骨架最小必要代码路径。
3. 引入新组件前，优先在官方示例中定位对应最小 demo。
