<template>
  <div class="test-step4-to-step5">
    <h1>Step4 到 Step5 數據傳遞測試</h1>

    <div class="test-info">
      <p>這個頁面模擬從 Step4PlanInput 到 Step5ExecutePlan 的完整數據流。</p>
      <p>測試重點：確保 Step5 能正確顯示 Step4 生成的最後一步 3D 場景圖。</p>
    </div>

    <!-- 模擬 Step4 的數據生成 -->
    <div class="step4-simulation">
      <h2>Step4 模擬數據</h2>
      <a-button @click="simulateStep4Generation" type="primary" :loading="simulating">
        {{ simulating ? '模擬生成中...' : '模擬 Step4 生成場景圖' }}
      </a-button>

      <div v-if="step4Data" class="step4-results">
        <h3>Step4 生成結果：</h3>
        <ul>
          <li>生成階段數：{{ step4Data.generationResults.length }}</li>
          <li>
            最後階段狀態：{{
              step4Data.generationResults[step4Data.generationResults.length - 1]?.status
            }}
          </li>
          <li>3D場景圖節點數：{{ step4Data.final3DSceneGraph?.nodes?.length || 0 }}</li>
          <li>3D場景圖邊數：{{ step4Data.final3DSceneGraph?.edges?.length || 0 }}</li>
        </ul>
      </div>
    </div>

    <!-- Step5ExecutePlan 組件 -->
    <div class="step5-container" v-if="step4Data">
      <h2>Step5 場景圖評估</h2>
      <Step5ExecutePlan
        :planList="['步驟1', '步驟2', '步驟3']"
        :isLoading="false"
        :detailedInfo="null"
        :imageDescription="step4Data.imageDescription"
        :generatedSceneGraph="step4Data.final3DSceneGraph"
        :sceneGraphData="step4Data.sceneGraphData"
        :generationResults="step4Data.generationResults"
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

const simulating = ref(false)
const step4Data = ref(null)

// 模擬 Step4 的場景圖生成過程
const simulateStep4Generation = async () => {
  simulating.value = true

  try {
    // 模擬生成過程
    await new Promise((resolve) => setTimeout(resolve, 2000))

    // 模擬生成結果
    const mockGenerationResults = [
      {
        stage: 0,
        status: 'success',
        accumulatedText: '一個室內辦公場景，包含桌子、椅子、電腦等辦公用品。',
        triples: [
          { subject: '房間', predicate: '包含', object: '桌子' },
          { subject: '房間', predicate: '包含', object: '椅子' },
          { subject: '房間', predicate: '包含', object: '電腦' }
        ],
        triplesCount: 3,
        htmlUrl: '/kg/stage1.html',
        jsonUrl: '/kg/stage1.json'
      },
      {
        stage: 1,
        status: 'success',
        accumulatedText:
          '一個室內辦公場景，包含桌子、椅子、電腦等辦公用品。一位程序員正在電腦前工作，桌上放著咖啡杯和鍵盤。',
        triples: [
          { subject: '房間', predicate: '包含', object: '桌子' },
          { subject: '房間', predicate: '包含', object: '椅子' },
          { subject: '房間', predicate: '包含', object: '電腦' },
          { subject: '房間', predicate: '包含', object: '程序員' },
          { subject: '桌子', predicate: '支撐', object: '咖啡杯' },
          { subject: '桌子', predicate: '支撐', object: '鍵盤' },
          { subject: '程序員', predicate: '坐在', object: '椅子' },
          { subject: '程序員', predicate: '使用', object: '電腦' }
        ],
        triplesCount: 8,
        htmlUrl: '/kg/stage2.html',
        jsonUrl: '/kg/stage2.json'
      },
      {
        stage: 2,
        status: 'success',
        accumulatedText:
          '一個室內辦公場景，包含桌子、椅子、電腦等辦公用品。一位程序員正在電腦前工作，桌上放著咖啡杯和鍵盤。辦公室內有書架、窗戶，牆上掛著時鐘。',
        triples: [
          { subject: '房間', predicate: '包含', object: '桌子' },
          { subject: '房間', predicate: '包含', object: '椅子' },
          { subject: '房間', predicate: '包含', object: '電腦' },
          { subject: '房間', predicate: '包含', object: '程序員' },
          { subject: '房間', predicate: '包含', object: '書架' },
          { subject: '房間', predicate: '包含', object: '窗戶' },
          { subject: '房間', predicate: '包含', object: '時鐘' },
          { subject: '桌子', predicate: '支撐', object: '咖啡杯' },
          { subject: '桌子', predicate: '支撐', object: '鍵盤' },
          { subject: '程序員', predicate: '坐在', object: '椅子' },
          { subject: '程序員', predicate: '使用', object: '電腦' },
          { subject: '牆', predicate: '懸掛', object: '時鐘' }
        ],
        triplesCount: 12,
        htmlUrl: '/kg/stage3.html',
        jsonUrl: '/kg/stage3.json'
      },
      {
        stage: 3,
        status: 'success',
        accumulatedText:
          '一個室內辦公場景，包含桌子、椅子、電腦等辦公用品。一位程序員正在電腦前工作，桌上放著咖啡杯和鍵盤。辦公室內有書架、窗戶，牆上掛著時鐘。程序員穿著藍色襯衫，桌上還有一本技術書籍和一支筆。',
        triples: [
          { subject: '房間', predicate: '包含', object: '桌子' },
          { subject: '房間', predicate: '包含', object: '椅子' },
          { subject: '房間', predicate: '包含', object: '電腦' },
          { subject: '房間', predicate: '包含', object: '程序員' },
          { subject: '房間', predicate: '包含', object: '書架' },
          { subject: '房間', predicate: '包含', object: '窗戶' },
          { subject: '房間', predicate: '包含', object: '時鐘' },
          { subject: '桌子', predicate: '支撐', object: '咖啡杯' },
          { subject: '桌子', predicate: '支撐', object: '鍵盤' },
          { subject: '桌子', predicate: '支撐', object: '書籍' },
          { subject: '桌子', predicate: '支撐', object: '筆' },
          { subject: '程序員', predicate: '坐在', object: '椅子' },
          { subject: '程序員', predicate: '使用', object: '電腦' },
          { subject: '程序員', predicate: '穿著', object: '藍色襯衫' },
          { subject: '牆', predicate: '懸掛', object: '時鐘' }
        ],
        triplesCount: 15,
        htmlUrl: '/kg/stage4.html',
        jsonUrl: '/kg/stage4.json'
      }
    ]

    // 模擬最後一步的 3D 場景圖數據（這是關鍵！）
    const final3DSceneGraph = {
      nodes: [
        { id: '房間', name: '房間', type: 'Scene', level: 1 },
        { id: '桌子', name: '桌子', type: 'Object', level: 2 },
        { id: '椅子', name: '椅子', type: 'Object', level: 2 },
        { id: '電腦', name: '電腦', type: 'Object', level: 2 },
        { id: '程序員', name: '程序員', type: 'Person', level: 2 },
        { id: '書架', name: '書架', type: 'Object', level: 2 },
        { id: '窗戶', name: '窗戶', type: 'Object', level: 2 },
        { id: '時鐘', name: '時鐘', type: 'Object', level: 2 },
        { id: '咖啡杯', name: '咖啡杯', type: 'Object', level: 3 },
        { id: '鍵盤', name: '鍵盤', type: 'Object', level: 3 },
        { id: '書籍', name: '書籍', type: 'Object', level: 3 },
        { id: '筆', name: '筆', type: 'Object', level: 3 },
        { id: '藍色襯衫', name: '藍色襯衫', type: 'Object', level: 3 }
      ],
      edges: [
        { source: '房間', target: '桌子', relationship: 'contains', relationshipText: '包含' },
        { source: '房間', target: '椅子', relationship: 'contains', relationshipText: '包含' },
        { source: '房間', target: '電腦', relationship: 'contains', relationshipText: '包含' },
        { source: '房間', target: '程序員', relationship: 'contains', relationshipText: '包含' },
        { source: '房間', target: '書架', relationship: 'contains', relationshipText: '包含' },
        { source: '房間', target: '窗戶', relationship: 'contains', relationshipText: '包含' },
        { source: '房間', target: '時鐘', relationship: 'contains', relationshipText: '包含' },
        { source: '桌子', target: '咖啡杯', relationship: 'supports', relationshipText: '支撐' },
        { source: '桌子', target: '鍵盤', relationship: 'supports', relationshipText: '支撐' },
        { source: '桌子', target: '書籍', relationship: 'supports', relationshipText: '支撐' },
        { source: '桌子', target: '筆', relationship: 'supports', relationshipText: '支撐' },
        { source: '程序員', target: '椅子', relationship: 'sits_on', relationshipText: '坐在' },
        { source: '程序員', target: '電腦', relationship: 'uses', relationshipText: '使用' },
        { source: '程序員', target: '藍色襯衫', relationship: 'wears', relationshipText: '穿著' },
        { source: '牆', target: '時鐘', relationship: 'hangs', relationshipText: '懸掛' }
      ]
    }

    // 模擬場景圖數據（用於備選）
    const sceneGraphData = { ...final3DSceneGraph }

    step4Data.value = {
      imageDescription:
        '一個室內辦公場景，包含桌子、椅子、電腦等辦公用品。一位程序員正在電腦前工作，桌上放著咖啡杯和鍵盤。辦公室內有書架、窗戶，牆上掛著時鐘。程序員穿著藍色襯衫，桌上還有一本技術書籍和一支筆。',
      generationResults: mockGenerationResults,
      sceneGraphData: sceneGraphData,
      final3DSceneGraph: final3DSceneGraph
    }

    console.log('Step4 模擬數據生成完成:', step4Data.value)
  } catch (error) {
    console.error('模擬生成失敗:', error)
  } finally {
    simulating.value = false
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
.test-step4-to-step5 {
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

.step4-simulation {
  background: #f8f9fa;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.step4-results {
  margin-top: 16px;
  padding: 16px;
  background: #fff;
  border-radius: 8px;
  border: 1px solid #d9d9d9;
}

.step4-results ul {
  margin: 8px 0 0 20px;
}

.step4-results li {
  margin-bottom: 4px;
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

h2 {
  color: #262626;
  margin-bottom: 16px;
}

h3 {
  color: #262626;
  margin-bottom: 12px;
}
</style>
