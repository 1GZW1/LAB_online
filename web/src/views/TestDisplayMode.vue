<template>
  <div class="test-display-mode">
    <h1>展示模式切換測試</h1>

    <div class="test-info">
      <p>這個頁面用於測試 Step5ExecutePlan 組件的展示模式切換功能。</p>
    </div>

    <!-- 測試數據控制 -->
    <div class="test-controls">
      <a-button @click="loadTestData" type="primary" :loading="loading">
        {{ loading ? '載入中...' : '載入測試數據' }}
      </a-button>
    </div>

    <!-- Step5ExecutePlan 組件 -->
    <div v-if="testData" class="step5-container">
      <Step5ExecutePlan
        :planList="['步驟1', '步驟2', '步驟3']"
        :isLoading="false"
        :detailedInfo="null"
        :imageDescription="testData.imageDescription"
        :generatedSceneGraph="testData.generatedSceneGraph"
        :sceneGraphData="testData.sceneGraphData"
        :generationResults="testData.generationResults"
        @next="handleNext"
        @update:isLoading="handleLoadingUpdate"
        @update:detailedInfo="handleDetailedInfoUpdate"
      />
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import Step5ExecutePlan from '@/components/experimentTypeBSteps/Step5ExecutePlan.vue'

const loading = ref(false)
const testData = ref(null)

// 載入測試數據
const loadTestData = async () => {
  loading.value = true

  try {
    // 模擬載入過程
    await new Promise((resolve) => setTimeout(resolve, 1000))

    // 創建測試數據
    const mockSceneGraph = {
      nodes: [
        { id: '房間', name: '房間', type: 'Scene', level: 1 },
        { id: '桌子', name: '桌子', type: 'Object', level: 2 },
        { id: '椅子', name: '椅子', type: 'Object', level: 2 },
        { id: '電腦', name: '電腦', type: 'Object', level: 2 },
        { id: '程序員', name: '程序員', type: 'Person', level: 2 },
        { id: '咖啡杯', name: '咖啡杯', type: 'Object', level: 3 },
        { id: '鍵盤', name: '鍵盤', type: 'Object', level: 3 }
      ],
      edges: [
        { source: '房間', target: '桌子', relationship: 'contains', relationshipText: '包含' },
        { source: '房間', target: '椅子', relationship: 'contains', relationshipText: '包含' },
        { source: '房間', target: '電腦', relationship: 'contains', relationshipText: '包含' },
        { source: '房間', target: '程序員', relationship: 'contains', relationshipText: '包含' },
        { source: '桌子', target: '咖啡杯', relationship: 'supports', relationshipText: '支撐' },
        { source: '桌子', target: '鍵盤', relationship: 'supports', relationshipText: '支撐' },
        { source: '程序員', target: '椅子', relationship: 'sits_on', relationshipText: '坐在' },
        { source: '程序員', target: '電腦', relationship: 'uses', relationshipText: '使用' }
      ]
    }

    testData.value = {
      imageDescription:
        '一個室內辦公場景，包含桌子、椅子、電腦等辦公用品。一位程序員正在電腦前工作，桌上放著咖啡杯和鍵盤。',
      generatedSceneGraph: mockSceneGraph,
      sceneGraphData: mockSceneGraph,
      generationResults: [
        {
          stage: 0,
          status: 'success',
          accumulatedText: '一個室內辦公場景，包含桌子、椅子、電腦等辦公用品。',
          triples: [
            { subject: '房間', predicate: '包含', object: '桌子' },
            { subject: '房間', predicate: '包含', object: '椅子' },
            { subject: '房間', predicate: '包含', object: '電腦' }
          ],
          triplesCount: 3
        }
      ]
    }

    console.log('測試數據載入完成:', testData.value)
  } catch (error) {
    console.error('載入測試數據失敗:', error)
  } finally {
    loading.value = false
  }
}

// 事件處理
const handleNext = () => {
  console.log('進入下一步')
}

const handleLoadingUpdate = (loading) => {
  console.log('加載狀態更新:', loading)
}

const handleDetailedInfoUpdate = (info) => {
  console.log('詳細信息更新:', info)
}
</script>

<style scoped>
.test-display-mode {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

.test-info {
  background: #e6f7ff;
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 20px;
  border-left: 4px solid #1890ff;
}

.test-controls {
  background: #f8f9fa;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 20px;
  text-align: center;
}

.step5-container {
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

h1 {
  color: #262626;
  margin-bottom: 20px;
}
</style>
