<template>
  <div class="staged-kg-view">
    <div class="page-header">
      <h1>分阶段知识图谱生成器</h1>
      <p class="page-description">
        上传图片并分阶段描述，系统将逐步生成知识图谱，帮您可视化图片中的知识结构
      </p>
    </div>

    <StagedKnowledgeGraph />
  </div>
</template>

<script setup>
import StagedKnowledgeGraph from '@/components/StagedKnowledgeGraph.vue'
</script>

<style lang="scss" scoped>
.staged-kg-view {
  min-height: calc(100vh - 60px); // 减去导航栏高度
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.page-header {
  text-align: center;
  margin-bottom: 30px;
  color: white;

  h1 {
    font-size: 2.5rem;
    margin-bottom: 10px;
    text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
  }

  .page-description {
    font-size: 1.1rem;
    opacity: 0.9;
    max-width: 800px;
    margin: 0 auto;
    line-height: 1.6;
  }
}
</style>

