# Development Guide

## 目标

本项目是一个 H5 数据浏览桌面应用。开发时优先保证以下原则：

1. 页面层负责 UI 组织和信号连接。
2. 业务逻辑放在 `services/` 和 `controllers/`，避免写入页面类。
3. 每次改动都可被单元测试验证，尤其是服务层和控制器层。

## 目录与职责

1. `packages/ctrlui/src/oct_h5_ctrlui/pages/`
页面组装、事件绑定、状态展示，不承担数据解析和 I/O 细节。
2. `packages/base/src/oct_h5_base/services/`
H5 读取、扫描、可选 source 组织、设置持久化等纯业务能力。
3. `packages/base/src/oct_h5_base/controllers/`
跨页面或跨组件状态流转，例如预览会话和分页状态。
4. `packages/ctrlui/src/oct_h5_ctrlui/widgets/`
可复用 UI 组件，不耦合具体页面流程。

## 本地开发流程

1. 安装依赖：

```bash
uv sync
```

2. 运行应用：

```bash
uv run python main.py
```

3. 执行测试：

```bash
QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME='' uv run python -m unittest discover -s tests -v
```

## 改动约定

1. 新增页面行为时，优先抽取纯逻辑到 `services/` 或 `controllers/` 再测。
2. 异常处理尽量显式化，优先使用 `FileNotFoundError`、`KeyError`、`OSError`、`ValueError`。
3. 对外接口补全类型注解。
4. 保持函数短小，避免单函数承担多个职责。
5. 分层约束必须成立：`base` 不可依赖 UI 包，`ctrlui` 不可依赖 `testui`。

## 配置与本地数据

1. 用户配置文件：`~/.oct_h5_ctrlui/settings.json`（兼容读取旧路径 `~/.py850_ctrlui/settings.json` 与 `~/.py_h5_data_ui/settings.json`）
2. 仓库内不存储用户本地路径、机器特定凭据或密钥。

## 相关文档

1. 规格入口：`spec/README.md`
2. 计划文档：`plan/`
3. 根说明：`README.md`
