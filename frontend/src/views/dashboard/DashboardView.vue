<template>
  <section class="page">
    <div class="hero-panel">
      <div>
        <p class="eyebrow">Student Intelligence Console</p>
        <h1>面向教学场景的成绩分析中台</h1>
        <p class="hero-copy">
          统一承接成绩分析、趋势洞察、风险预警、AI 问答和异步报告生成，前端基于 Vue3，
          后端基于 FastAPI + PostgreSQL + Redis + Celery。
        </p>
      </div>
      <div class="hero-badge">v6.1</div>
    </div>

    <div class="stats-grid">
      <StatCard label="后端服务" value="FastAPI" hint="同步接口 + Celery 异步任务" />
      <StatCard label="缓存层" value="Redis" hint="分析结果缓存与消息中间件" />
      <StatCard label="图表层" value="ECharts" hint="班级和学科趋势可视化" />
      <StatCard label="AI 层" value="RAG / LLM" hint="支持 Kimi / OpenAI / 本地模型扩展" />
    </div>

    <div class="panel-grid">
      <div class="info-panel">
        <h2>当前已打通</h2>
        <ul class="plain-list">
          <li>成绩分析 API 与前端页面联调结构</li>
          <li>AI 问答接口与 RAG 路由入口</li>
          <li>Docker Compose 中的 API / Worker / PostgreSQL / Redis / Nginx</li>
        </ul>
      </div>
      <div class="info-panel accent-panel">
        <h2>下一步建议</h2>
        <ul class="plain-list">
          <li>补 ORM 模型和 Alembic 迁移</li>
          <li>把 Excel / PPT / Word 生成迁移到 Celery</li>
          <li>增加登录、任务中心、文件上传工作流</li>
        </ul>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import StatCard from '../../components/StatCard.vue'
</script>
