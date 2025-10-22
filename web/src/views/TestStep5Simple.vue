<template>
  <div class="test-step5-simple">
    <h1>Step5ExecutePlan 簡單測試</h1>

    <div class="test-info">
      <p>這個頁面用於測試 Step5ExecutePlan 組件是否能正確顯示場景圖。</p>
      <p>如果修復成功，您應該能看到：</p>
      <ul>
        <li>調試信息顯示數據狀態</li>
        <li>標準場景圖（基於圖像描述自動生成）</li>
        <li>生成的場景圖（從測試數據獲取）</li>
        <li>3D 可視化展示</li>
      </ul>
    </div>

    <Step5ExecutePlan
      :planList="['步驟1', '步驟2', '步驟3']"
      :isLoading="false"
      :detailedInfo="null"
      :imageDescription="'一個室內場景，包含一張桌子、一把椅子、一個人正在閱讀書本，桌上有一盞檯燈。'"
      :generatedSceneGraph="testGeneratedSceneGraph"
      :sceneGraphData="testSceneGraphData"
      :generationResults="testGenerationResults"
      @next="handleNext"
      @update:isLoading="handleLoadingUpdate"
      @update:detailedInfo="handleDetailedInfoUpdate"
    />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import Step5ExecutePlan from '@/components/experimentTypeBSteps/Step5ExecutePlan.vue'

// 測試生成的場景圖數據（模擬從Step4傳遞的最後一步3D場景圖）
const testGeneratedSceneGraph = ref({
  nodes: [
    { id: 'room', name: '房間', type: 'Scene', level: 1 },
    { id: 'table', name: '桌子', type: 'Object', level: 2 },
    { id: 'chair', name: '椅子', type: 'Object', level: 2 },
    { id: 'person', name: '人', type: 'Person', level: 2 },
    { id: 'book', name: '書本', type: 'Object', level: 3 },
    { id: 'lamp', name: '檯燈', type: 'Object', level: 3 }
  ],
  edges: [
    { source: 'room', target: 'table', relationship: 'contains', relationshipText: '包含' },
    { source: 'room', target: 'chair', relationship: 'contains', relationshipText: '包含' },
    { source: 'room', target: 'person', relationship: 'contains', relationshipText: '包含' },
    { source: 'table', target: 'book', relationship: 'supports', relationshipText: '支撐' },
    { source: 'table', target: 'lamp', relationship: 'supports', relationshipText: '支撐' },
    { source: 'person', target: 'chair', relationship: 'sits_on', relationshipText: '坐在' },
    { source: 'person', target: 'book', relationship: 'reads', relationshipText: '閱讀' }
  ]
})

// 測試場景圖數據
const testSceneGraphData = ref({
  nodes: [
    { id: 'room', name: '房間', type: 'Scene', level: 1 },
    { id: 'table', name: '桌子', type: 'Object', level: 2 },
    { id: 'chair', name: '椅子', type: 'Object', level: 2 },
    { id: 'person', name: '人', type: 'Person', level: 2 },
    { id: 'book', name: '書本', type: 'Object', level: 3 },
    { id: 'lamp', name: '檯燈', type: 'Object', level: 3 }
  ],
  edges: [
    { source: 'room', target: 'table', relationship: 'contains', relationshipText: '包含' },
    { source: 'room', target: 'chair', relationship: 'contains', relationshipText: '包含' },
    { source: 'room', target: 'person', relationship: 'contains', relationshipText: '包含' },
    { source: 'table', target: 'book', relationship: 'supports', relationshipText: '支撐' },
    { source: 'table', target: 'lamp', relationship: 'supports', relationshipText: '支撐' },
    { source: 'person', target: 'chair', relationship: 'sits_on', relationshipText: '坐在' },
    { source: 'person', target: 'book', relationship: 'reads', relationshipText: '閱讀' }
  ]
})

// 測試生成結果數據
const testGenerationResults = ref([
  {
    stage: 0,
    status: 'success',
    accumulatedText: '一個室內場景，包含一張桌子、一把椅子、一個人正在閱讀書本，桌上有一盞檯燈。',
    triples: [
      { subject: '房間', predicate: '包含', object: '桌子' },
      { subject: '房間', predicate: '包含', object: '椅子' },
      { subject: '房間', predicate: '包含', object: '人' },
      { subject: '桌子', predicate: '支撐', object: '書本' },
      { subject: '桌子', predicate: '支撐', object: '檯燈' },
      { subject: '人', predicate: '坐在', object: '椅子' },
      { subject: '人', predicate: '閱讀', object: '書本' }
    ],
    triplesCount: 7,
    htmlUrl: '/kg/example.html',
    jsonUrl: '/kg/example.json'
  }
])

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
.test-step5-simple {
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

.test-info ul {
  margin: 8px 0 0 20px;
}

.test-info li {
  margin-bottom: 4px;
}

h1 {
  color: #262626;
  margin-bottom: 20px;
}
</style>
