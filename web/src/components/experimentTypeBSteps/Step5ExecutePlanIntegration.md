# Step5ExecutePlan 組件集成指南

## 概述

`Step5ExecutePlan.vue` 組件已經更新，現在可以自動從上一步（Step4PlanInput）獲取生成的場景圖數據，並與標準答案進行對比評估。

## 主要功能

### 1. 自動場景圖獲取
- 從 `props.sceneGraphData` 獲取直接傳入的場景圖數據
- 從 `props.generationResults` 獲取生成結果並構建場景圖
- 從 `props.generatedSceneGraph` 獲取預構建的場景圖

### 2. 場景圖對比展示
- 並排顯示生成的場景圖和標準場景圖
- 使用 ThreeDPyramidGraph 組件進行 3D 可視化
- 支持層級結構和關係展示

### 3. 智能評估系統
- 基於大模型的場景圖評估
- 多維度評分（節點準確性、關係準確性、層級結構、完整性、一致性）
- 詳細的對比分析和改進建議

## 使用方法

### 在父組件中傳遞數據

```vue
<template>
  <Step5ExecutePlan
    :planList="planList"
    :isLoading="isLoading"
    :detailedInfo="detailedInfo"
    :imageDescription="imageDescription"
    :sceneGraphData="sceneGraphData"
    :generationResults="generationResults"
    :generatedSceneGraph="generatedSceneGraph"
    :standardSceneGraph="standardSceneGraph"
    @next="handleNext"
    @update:isLoading="handleLoadingUpdate"
    @update:detailedInfo="handleDetailedInfoUpdate"
  />
</template>

<script setup>
import { ref } from 'vue'
import Step5ExecutePlan from './Step5ExecutePlan.vue'

// 從 Step4PlanInput 獲取的數據
const sceneGraphData = ref(null) // 3D 場景圖數據
const generationResults = ref([]) // 生成結果數組

// 其他數據
const planList = ref(['步驟1', '步驟2', '步驟3'])
const imageDescription = ref('圖像描述')
const generatedSceneGraph = ref(null) // 可選：預構建的場景圖
const standardSceneGraph = ref(null) // 可選：標準場景圖

// 事件處理
const handleNext = () => {
  // 處理下一步邏輯
}

const handleLoadingUpdate = (loading) => {
  // 處理加載狀態更新
}

const handleDetailedInfoUpdate = (info) => {
  // 處理詳細信息更新
}
</script>
```

### 數據結構

#### generationResults 數組結構
```javascript
const generationResults = [
  {
    stage: 0,
    status: 'success',
    accumulatedText: '累積描述文本',
    triples: [
      { subject: '主語', predicate: '謂語', object: '賓語' }
    ],
    triplesCount: 7,
    htmlUrl: '/kg/example.html',
    jsonUrl: '/kg/example.json',
    sceneGraphData: { // 可選：預構建的場景圖數據
      nodes: [...],
      edges: [...]
    }
  }
]
```

#### sceneGraphData 結構
```javascript
const sceneGraphData = {
  nodes: [
    { id: 'room', name: '房間', type: 'Scene', level: 1 },
    { id: 'table', name: '桌子', type: 'Object', level: 2 },
    // ... 更多節點
  ],
  edges: [
    { source: 'room', target: 'table', relationship: 'contains', relationshipText: '包含' },
    // ... 更多邊
  ]
}
```

## 自動場景圖構建

組件會自動從生成結果中構建場景圖：

1. **優先級順序**：
   - `props.generatedSceneGraph`（最高優先級）
   - `props.sceneGraphData`
   - 從 `props.generationResults` 構建

2. **構建邏輯**：
   - 如果生成結果中有 `sceneGraphData`，直接使用
   - 否則從 `triples` 數組構建場景圖
   - 自動映射關係詞彙到標準關係

3. **關係映射**：
   - 支持多種關係類型（包含、支撐、坐在、穿著等）
   - 自動將中文關係詞映射到英文關係標識
   - 提供中文關係文本用於顯示

## 評估功能

### 評估維度
- **節點準確性**：生成的節點是否準確識別了圖像中的對象
- **關係準確性**：節點間的關係是否正確
- **層級結構**：場景圖的層級組織是否合理
- **完整性**：是否遺漏了重要的對象或關係
- **一致性**：場景圖內部是否邏輯一致

### 評估結果
- 總體評分（0-100分）
- 詳細評分（各維度分數）
- 對比分析文本
- 優點和缺點列表
- 具體改進建議

## 樣式自定義

組件提供了豐富的 CSS 類名，可以自定義樣式：

```css
/* 場景圖對比區域 */
.scene-graph-comparison { }

/* 評估結果區域 */
.evaluation-result { }

/* 評分顯示 */
.score-display { }

/* 詳細評分 */
.detailed-scores { }

/* 優缺點分析 */
.strengths-weaknesses { }
```

## 注意事項

1. **數據傳遞**：確保從 Step4PlanInput 正確傳遞 `sceneGraphData` 或 `generationResults`
2. **圖像描述**：提供準確的圖像描述以生成合適的標準場景圖
3. **錯誤處理**：組件會自動處理缺少數據的情況並顯示相應提示
4. **響應式設計**：組件支持移動端適配

## 示例

查看 `Step5ExecutePlanExample.vue` 文件獲取完整的使用示例。
