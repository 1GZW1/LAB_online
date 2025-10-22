<template>
  <div class="graph-component">
    <div ref="graphContainer" class="graph-container">
      <div v-if="!graphData || !graphData.nodes || graphData.nodes.length === 0" class="no-data">
        暂无3D场景图数据
      </div>
      <div v-else class="graph-preview">
        <h4>3D场景图预览</h4>
        <div class="nodes-info">
          <p>节点数量: {{ graphData.nodes.length }}</p>
          <p>边数量: {{ graphData.edges.length }}</p>
        </div>
        <div class="nodes-list">
          <div v-for="node in graphData.nodes" :key="node.id" class="node-item">
            <span class="node-id">{{ node.id }}</span>
            <span class="node-type">{{ node.type }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'

// 定义组件的 Props
const props = defineProps({
  graphData: {
    type: Object,
    required: true
  }
})

const graphContainer = ref(null)

// 监听数据变化
watch(
  () => props.graphData,
  (newData) => {
    console.log('[ThreeDPyramidGraph] 接收到新数据:', newData)
  },
  { immediate: true }
)

onMounted(() => {
  console.log('[ThreeDPyramidGraph] 组件挂载，数据:', props.graphData)
})
</script>

<style lang="scss" scoped>
.graph-component {
  width: 100%;
  height: 100%;
}

.graph-container {
  width: 100%;
  height: 400px;
  border: 1px solid var(--el-border-color);
  border-radius: 4px;
  position: relative;
  overflow: hidden;
}

.no-data {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: var(--el-text-color-secondary);
  background: var(--el-fill-color-extra-light);
}

.graph-preview {
  padding: 20px;

  h4 {
    margin: 0 0 15px 0;
    color: var(--el-text-color-primary);
  }

  .nodes-info {
    margin-bottom: 15px;

    p {
      margin: 5px 0;
      font-size: 14px;
      color: var(--el-text-color-regular);
    }
  }

  .nodes-list {
    max-height: 300px;
    overflow-y: auto;

    .node-item {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 8px 12px;
      margin-bottom: 4px;
      background: var(--el-fill-color-light);
      border-radius: 4px;

      .node-id {
        font-weight: 500;
        color: var(--el-text-color-primary);
      }

      .node-type {
        font-size: 12px;
        color: var(--el-text-color-secondary);
        background: var(--el-color-primary-light-9);
        padding: 2px 6px;
        border-radius: 2px;
      }
    }
  }
}
</style>

