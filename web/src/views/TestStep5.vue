<template>
  <div class="test-step5">
    <h1>Step5ExecutePlan 測試頁面</h1>

    <!-- 測試數據控制 -->
    <div class="test-controls">
      <h3>測試數據控制</h3>
      <a-space direction="vertical" style="width: 100%">
        <a-input
          v-model="testImageDescription"
          placeholder="輸入圖像描述"
          @change="updateTestData"
        />
        <a-button @click="loadTestData" type="primary">載入測試數據</a-button>
        <a-button @click="clearData" type="default">清除數據</a-button>
      </a-space>
    </div>

    <!-- Step5ExecutePlan 組件 -->
    <div class="step5-container">
      <Step5ExecutePlan
        :planList="testPlanList"
        :isLoading="false"
        :detailedInfo="null"
        :imageDescription="testImageDescription"
        :generatedSceneGraph="testGeneratedSceneGraph"
        :standardSceneGraph="testStandardSceneGraph"
        :sceneGraphData="testSceneGraphData"
        :generationResults="testGenerationResults"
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

// 測試數據
const testImageDescription = ref(
  '一個室內場景，包含一張桌子、一把椅子、一個人正在閱讀書本，桌上有一盞檯燈。'
)

const testPlanList = ref([
  '分析圖像中的主要對象',
  '識別對象間的關係',
  '構建場景圖結構',
  '驗證場景圖的準確性'
])

const testGeneratedSceneGraph = ref(null)
const testStandardSceneGraph = ref(null)
const testSceneGraphData = ref(null)
const testGenerationResults = ref([])

// 載入測試數據
const loadTestData = () => {
  // 生成的場景圖數據
  testGeneratedSceneGraph.value = {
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
  }

  // 標準場景圖數據
  testStandardSceneGraph.value = {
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
  }

  // 場景圖數據（模擬從上一步獲取）
  testSceneGraphData.value = {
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
  }

  // 生成結果數據
  testGenerationResults.value = [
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
  ]

  console.log('測試數據已載入')
}

// 清除數據
const clearData = () => {
  testGeneratedSceneGraph.value = null
  testStandardSceneGraph.value = null
  testSceneGraphData.value = null
  testGenerationResults.value = []
  console.log('測試數據已清除')
}

// 更新測試數據
const updateTestData = () => {
  console.log('圖像描述已更新:', testImageDescription.value)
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

// 初始化時載入測試數據
loadTestData()
</script>

<style scoped>
.test-step5 {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

.test-controls {
  background: #f8f9fa;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 20px;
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

h3 {
  color: #262626;
  margin-bottom: 16px;
}
</style>
