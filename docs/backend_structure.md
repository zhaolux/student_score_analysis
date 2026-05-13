## Backend Structure

当前后端以 `backend/app` 作为唯一标准入口，旧 `api/` 兼容层已移除。

```text
backend/
  app/
    main.py              # 标准 FastAPI 应用入口
    api/v1/              # 标准版本化接口入口
      router.py          # API v1 聚合入口
      analysis.py        # 单次分析 / 趋势分析 / 上传
      batches.py         # 单次批次 / 趋势批次
      tasks.py           # 任务查询 / 重试
      scores.py          # `/scores` 聚合入口
      reports.py         # 报告导出
      audit.py           # 审计查询
      auth_sessions.py   # 登录 / 刷新 / 退出 / 当前会话
      auth_users.py      # 用户管理 / 密码 / 会话踢出
      auth.py            # `/auth` 聚合入口
      ai.py              # AI 对话
      common.py          # 请求上下文、审计视图、报告下载、CSV 输出
    core/                # 配置、数据库、缓存、安全、JSON 工具、类型定义、中间件
    models/              # ORM 模型标准出口
    schemas/             # Pydantic 模型标准出口
      analysis.py       # 单次分析 / 趋势分析请求与响应
      audit.py          # 审计日志 DTO
      auth.py           # 登录 / 用户 / 会话 DTO
      batch.py          # 批次 / 趋势批次 DTO
      common.py         # 通用消息 / 简单操作响应
      score.py          # 原始成绩输入模型
      task.py           # 任务提交 / 状态 / 列表 DTO
      trend.py          # 趋势分析 DTO
    repositories/        # student / multi_exam / task 等数据访问层
    services/            # 分析、导出、审计、认证、任务、RAG 服务层
    tasks/               # Celery 标准入口
```

### 分层约束

- `backend/app/api/v1/` 是对外标准入口；后续新增接口优先落这里。
- `backend/app/services/`、`backend/app/tasks/`、`backend/app/core/`、`backend/app/models/`、`backend/app/schemas/` 已经是标准实现层。
- `api/v1/` 只负责 HTTP 参数解析、权限依赖、响应拼装，不直接承载复杂业务计算。
- `repositories/` 负责数据读写和查询拼装，服务层尽量只编排业务流程。
- `services/` 负责分析、导出、审计、认证、任务和 RAG 等核心逻辑，供路由和任务复用。
- `tasks/` 只负责任务调度入口，不在任务文件里复制业务规则。
- `core/` 统一处理配置、安全、数据库、Redis、JSON 工具和请求级基础设施。
- 新增接口时优先按领域拆文件，不再向单个大路由堆叠。

### 后续扩展建议

- `auth_sessions.py` 和 `auth_users.py` 已经把认证域拆开；后续可继续按会话与用户独立扩展。
- 如果分析链路继续扩展，可把 `analysis.py` 再拆成 `single_exam.py` 和 `multi_exam.py`。
- 审计与导出已经有独立入口，新增运营类接口时优先挂到对应模块，避免重新混入批次或任务路由。
- `schemas/` 已经按分析、批次、任务、趋势和通用响应拆分，后续新增接口优先复用现有 DTO 基类。
