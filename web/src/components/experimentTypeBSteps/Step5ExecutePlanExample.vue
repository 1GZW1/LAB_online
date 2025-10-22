<template>
  <div class="step5-example">
    <h2>Step5ExecutePlan 使用示例</h2>

    <!-- 示例：如何傳入場景圖數據 -->
    <Step5ExecutePlan
      :planList="examplePlanList"
      :isLoading="false"
      :detailedInfo="null"
      :imageDescription="exampleImageDescription"
      :generatedSceneGraph="exampleGeneratedSceneGraph"
      :standardSceneGraph="exampleStandardSceneGraph"
      :sceneGraphData="exampleSceneGraphData"
      :generationResults="exampleGenerationResults"
      @next="handleNext"
      @update:isLoading="handleLoadingUpdate"
      @update:detailedInfo="handleDetailedInfoUpdate"
    />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import Step5ExecutePlan from './Step5ExecutePlan.vue'

// 示例數據
const examplePlanList = ref([
  '分析圖像中的主要對象',
  '識別對象間的關係',
  '構建場景圖結構',
  '驗證場景圖的準確性'
])

const exampleImageDescription = ref(
  '一個室內場景，包含一張桌子、一把椅子、一個人正在閱讀書本，桌上有一盞檯燈。'
)

const exampleGeneratedSceneGraph = ref({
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

const exampleStandardSceneGraph = ref({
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

// 模擬從上一步獲取的場景圖數據
const exampleSceneGraphData = ref({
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

// 模擬從上一步獲取的生成結果
const exampleGenerationResults = ref([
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

// 事件處理函數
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
.step5-example {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

h2 {
  color: #262626;
  margin-bottom: 20px;
}
</style>
