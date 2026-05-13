# 学生成绩分析系统

一个面向教学场景的数据分析平台，当前主架构为 `Vue3 + FastAPI + PostgreSQL + Redis + Celery + Docker + Nginx`。

## 功能

- 单次考试分析
- 多次考试趋势分析
- 批次历史回看与删除
- 异步任务中心
- 报告导出与下载
- AI 工作台与 RAG 问答
- 登录、角色权限、会话管理、审计日志

## 技术栈

- 前端：Vue3 + TypeScript + Element Plus + ECharts + Vite
- 后端：FastAPI + SQLAlchemy + PostgreSQL
- 缓存：Redis
- 异步任务：Celery
- AI 能力：RAG / OpenAI / 本地模型
- 部署：Docker + Nginx

## 目录结构

```text
student_score_analysis/
├── backend/
│   └── app/
│       ├── api/v1/
│       ├── core/
│       ├── models/
│       ├── repositories/
│       ├── schemas/
│       ├── services/
│       └── tasks/
├── auth/
├── alembic/
├── frontend/
│   └── src/
├── docs/
├── docker/
├── tests/
├── rag/
└── scripts/
```

## 快速开始

### 后端

```bash
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

### Docker

```bash
docker compose up --build
```

## 配置

- 复制 `.env.example` 为 `.env`
- 按需配置 PostgreSQL、Redis、JWT、AI 服务地址

## 说明

- 标准后端入口是 `backend/app/main.py`
- 版本化 API 统一放在 `backend/app/api/v1/`
- 旧 `api/` 目录已不再作为主实现入口
- `backend/requirements.txt` 是后端唯一依赖清单
- 运行时导出文件和缓存目录属于生成物，不纳入仓库主结构说明
