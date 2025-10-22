<template>
  <div class="step-container">
    <div class="step-header">
      <experiment-outlined class="step-icon" />
      <a-typography-title :level="3" class="step-title"> 步骤 3: 场景图评估 </a-typography-title>
    </div>

    <a-alert
      type="info"
      show-icon
      class="step-info"
      message="实验指引"
      description="基于多项指标，这一步我们将对生成的场景图进行评估，并与参考场景图进行对比。"
    />

    <div v-if="!planList || planList.length === 0" class="mb-4">
      <a-alert message="请先在步骤 2 生成场景图后再执行。" type="warning" show-icon />
    </div>

    <!-- 场景图对比区域 -->
    <div v-if="generatedSceneGraph && standardSceneGraph" class="scene-graph-comparison mt-6">
      <div class="section-title">
        <bar-chart-outlined />
        场景图对比分析
      </div>

      <!-- 标签切换模式 -->
      <div class="tabs-mode">
        <a-tabs v-model="activeTab" type="card" size="large">
          <a-tab-pane key="generated" tab="生成的场景图">
            <div class="tab-preview">
              <ThreeDPyramidGraph
                :graphData="generatedSceneGraph"
                :layoutConfig="{ layerHeight: -100, horizontalSpacing: 80 }"
                :nodeRadius="12"
              />
            </div>
          </a-tab-pane>
          <a-tab-pane key="standard" tab="参考场景图">
            <div class="tab-preview">
              <ThreeDPyramidGraph
                :graphData="standardSceneGraph"
                :layoutConfig="{ layerHeight: -100, horizontalSpacing: 80 }"
                :nodeRadius="12"
              />
            </div>
          </a-tab-pane>
        </a-tabs>

        <!-- 评估按钮 - 放在场景图对比区域左下角 -->
        <div class="evaluation-actions">
          <a-button
            type="primary"
            @click="handleEvaluateSceneGraph"
            :disabled="!generatedSceneGraph || !standardSceneGraph || evaluationLoading"
            :loading="evaluationLoading"
            class="evaluate-btn"
            size="large"
          >
            <template #icon><bar-chart-outlined /></template>
            {{ evaluationLoading ? '评估中...' : '开始评估' }}
          </a-button>
        </div>
      </div>
    </div>

    <!-- 如果只有标准场景图，显示单个场景图 -->
    <div v-else-if="standardSceneGraph && !generatedSceneGraph" class="single-scene-graph mt-6">
      <div class="section-title">
        <bar-chart-outlined />
        标准场景图参考
      </div>

      <a-row :gutter="16" class="comparison-row">
        <a-col :span="12">
          <a-card title="标准场景图" class="scene-graph-card">
            <div class="scene-graph-preview">
              <ThreeDPyramidGraph
                :graphData="standardSceneGraph"
                :layoutConfig="{ layerHeight: -60, horizontalSpacing: 50 }"
                :nodeRadius="8"
              />
            </div>
          </a-card>
        </a-col>

        <a-col :span="12">
          <a-card title="等待生成场景图" class="scene-graph-card">
            <div class="waiting-placeholder">
              <a-empty description="请先在步骤 2 生成场景图" />
            </div>
          </a-card>
        </a-col>
      </a-row>
    </div>

    <!-- 如果没有任何场景图数据，显示提示 -->
    <div v-else class="no-scene-graph mt-6">
      <a-alert
        type="warning"
        message="缺少场景图数据"
        description="请先在步骤 2 生成场景图后再进行评估。"
        show-icon
      />
    </div>

    <!-- 评估结果 -->
    <div v-if="evaluationResult" class="evaluation-result mt-6">
      <div class="section-title">
        <trophy-outlined />
        评估结果
      </div>

      <a-card class="evaluation-card">
        <!-- 总体评分 -->
        <div class="overall-score-section">
          <div class="score-display">
            <a-progress
              type="circle"
              :percent="evaluationResult.overall_score"
              :width="120"
              :stroke-color="getScoreColor(evaluationResult.overall_score)"
            />
            <div class="score-text">
              <div class="score-number">{{ evaluationResult.overall_score.toFixed(1) }}</div>
              <div class="score-label">总体评分</div>
              <!-- 评估模式指示器 -->
              <div class="evaluation-mode-indicator">
                <a-tag
                  :color="
                    evaluationResult.evaluation_mode === 'image'
                      ? 'green'
                      : evaluationResult.evaluation_mode === 'text_fallback'
                      ? 'orange'
                      : 'blue'
                  "
                  size="small"
                >
                  {{ getEvaluationModeText(evaluationResult.evaluation_mode) }}
                </a-tag>
              </div>
            </div>
          </div>
        </div>

        <!-- 详细评分 -->
        <div class="detailed-scores mt-4">
          <h4>详细评分</h4>
          <a-row :gutter="16">
            <a-col :span="8" v-for="(score, key) in evaluationResult.detailed_scores" :key="key">
              <div class="score-item">
                <div class="score-label">{{ getScoreLabel(key) }}</div>
                <a-progress
                  :percent="score"
                  :stroke-color="getScoreColor(score)"
                  :show-info="false"
                />
                <div class="score-value">{{ score.toFixed(1) }}分</div>
              </div>
            </a-col>
          </a-row>
        </div>

        <!-- 对比分析 -->
        <div class="comparison-analysis mt-4">
          <h4>对比分析</h4>
          <div class="analysis-content">{{ evaluationResult.comparison_analysis }}</div>
        </div>

        <!-- 优点和缺点 -->
        <a-row :gutter="16" class="strengths-weaknesses mt-4">
          <a-col :span="12">
            <div class="strengths">
              <h4><check-circle-outlined class="strength-icon" /> 优点</h4>
              <ul>
                <li v-for="strength in evaluationResult.strengths" :key="strength">
                  {{ strength }}
                </li>
              </ul>
            </div>
          </a-col>
          <a-col :span="12">
            <div class="weaknesses">
              <h4><exclamation-circle-outlined class="weakness-icon" /> 缺点</h4>
              <ul>
                <li v-for="weakness in evaluationResult.weaknesses" :key="weakness">
                  {{ weakness }}
                </li>
              </ul>
            </div>
          </a-col>
        </a-row>

        <!-- 改进建议 -->
        <div class="suggestions mt-4">
          <h4><bulb-outlined class="suggestion-icon" /> 改进建议</h4>
          <ul>
            <li v-for="suggestion in evaluationResult.suggestions" :key="suggestion">
              {{ suggestion }}
            </li>
          </ul>
        </div>
      </a-card>
    </div>

    <!-- 执行计划结果 -->
    <div v-if="executionSteps.length > 0 || internalIsLoading" class="step-output mt-6">
      <div class="section-title"><file-text-outlined /> 计划执行结果</div>

      <a-spin
        :spinning="internalIsLoading && executionSteps.length === 0"
        tip="正在初始化计划执行，请稍候..."
      >
        <VaCard
          v-for="(stepItem, index) in executionSteps"
          :key="index"
          stripe
          stripe-color="info"
          class="mb-4 result-card"
        >
          <VaCardTitle>
            <h3 class="step-result-title">{{ stepItem.title }}</h3>
          </VaCardTitle>
          <VaCardContent>
            <div v-html="stepItem.htmlContent"></div>
          </VaCardContent>
        </VaCard>
      </a-spin>
    </div>

    <div v-else-if="hasAttemptedExecution && !internalIsLoading" class="step-output mt-6">
      <a-empty description="未能获取计划执行结果或结果为空" />
    </div>

    <div v-if="apiError" class="error-message mt-4">
      <a-alert type="error" :message="apiError" show-icon />
    </div>

    <div class="next-step-action mt-6">
      <a-button
        type="primary"
        @click="$emit('next')"
        :disabled="!evaluationResult || internalIsLoading || !isExecutionComplete"
        class="next-btn"
        aria-label="开始下一组实验"
      >
        <template #icon><arrow-right-outlined /></template>
        开始下一组实验
      </a-button>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, computed, nextTick, onMounted, onBeforeUnmount } from 'vue'
import userExperimentStateManager from '@/utils/userExperimentStateManager'
import {
  Button as AButton,
  Spin as ASpin,
  Alert as AAlert,
  Empty as AEmpty,
  message,
  Typography,
  Card as ACard,
  Row as ARow,
  Col as ACol,
  Progress as AProgress
} from 'ant-design-vue'
import {
  ExperimentOutlined,
  PlayCircleOutlined,
  ArrowRightOutlined,
  FileTextOutlined,
  BarChartOutlined,
  TrophyOutlined,
  CheckCircleOutlined,
  ExclamationCircleOutlined,
  BulbOutlined
} from '@ant-design/icons-vue'
import { marked } from 'marked'
import ThreeDPyramidGraph from '@/components/Three/ThreeDPyramidGraph.vue'
import {
  getStandardSceneGraph,
  getStandardSceneGraphByImageId,
  generateImageIdFromPath
} from '@/data/standardSceneGraphs.js'

// 假设 Vuestic UI 组件已正确导入
// import { VaCard, VaCardTitle, VaCardContent } from 'vuestic-ui';

const props = defineProps({
  planList: {
    type: Array,
    default: () => []
  },
  isLoading: {
    type: Boolean,
    default: false
  },
  detailedInfo: {
    type: [Object, String, null],
    default: null
  },
  imageDescription: {
    type: String,
    default: ''
  },
  generatedSceneGraph: {
    type: Object,
    default: null
  },
  standardSceneGraph: {
    type: Object,
    default: null
  },
  // 從上一步獲取的場景圖數據
  sceneGraphData: {
    type: Object,
    default: null
  },
  // 從上一步獲取的生成結果
  generationResults: {
    type: Array,
    default: () => []
  }
})

const emits = defineEmits(['update:detailedInfo', 'next', 'update:isLoading'])

const internalIsLoading = ref(props.isLoading)
const apiError = ref(null)
const hasAttemptedExecution = ref(false)
const executionSteps = ref([]) // 存储流式步骤
const totalSteps = ref(0) // 总步骤数
const isExecutionComplete = ref(false) // 执行完成标记

// 场景图评估相关
const evaluationLoading = ref(false)
const evaluationResult = ref(null)

// 标签切换控制
const activeTab = ref('generated')

// 状态恢复标记
const isStateRestored = ref(false)

// 状态恢复函数
const restoreState = () => {
  try {
    console.log('[Step5] 开始恢复状态...')

    // 恢复Step5的执行结果
    const step5Data = userExperimentStateManager.getStep5Data()
    if (step5Data.executionSteps.length > 0) {
      executionSteps.value = step5Data.executionSteps
      console.log('[Step5] 恢复执行步骤:', executionSteps.value.length, '个步骤')
    }

    if (step5Data.evaluationResult) {
      evaluationResult.value = step5Data.evaluationResult
      console.log('[Step5] 恢复评估结果')
    }

    if (step5Data.planList.length > 0) {
      // 如果props中没有planList，使用恢复的数据
      if (!props.planList || props.planList.length === 0) {
        // 这里需要通知父组件更新planList，或者直接使用恢复的数据
        console.log('[Step5] 恢复计划列表:', step5Data.planList.length, '个计划')
      }
    }

    isStateRestored.value = true
    console.log('[Step5] 状态恢复完成')
  } catch (error) {
    console.error('[Step5] 状态恢复失败:', error)
    isStateRestored.value = true
  }
}

// 保存状态函数
const saveState = () => {
  try {
    // 保存当前步骤
    userExperimentStateManager.saveCurrentStep(5)

    // 保存Step5的执行结果
    userExperimentStateManager.saveStep5Data(
      props.planList || [],
      executionSteps.value,
      evaluationResult.value,
      generatedSceneGraph.value,
      standardSceneGraph.value
    )

    console.log('[Step5] 状态已保存')
  } catch (error) {
    console.error('[Step5] 保存状态失败:', error)
  }
}

// 计算生成的场景图（从上一步获取）
const generatedSceneGraph = computed(() => {
  console.log('[Step5] 开始计算生成的场景图...')
  console.log('[Step5] props.generatedSceneGraph:', props.generatedSceneGraph)
  console.log('[Step5] props.sceneGraphData:', props.sceneGraphData)
  console.log('[Step5] props.generationResults:', props.generationResults)

  // 优先使用直接传入的3D场景图数据（来自Step4的最后一步3D场景图）
  if (props.generatedSceneGraph) {
    console.log('[Step5] 使用Step4传递的3D场景图数据:', props.generatedSceneGraph)
    return props.generatedSceneGraph
  }

  // 使用从上一步传入的场景图数据
  if (props.sceneGraphData) {
    console.log('[Step5] 使用sceneGraphData:', props.sceneGraphData)
    return props.sceneGraphData
  }

  // 从生成结果中构建场景图（保底方案）
  if (props.generationResults && props.generationResults.length > 0) {
    console.log('[Step5] 从生成结果构建场景图')
    const builtGraph = buildSceneGraphFromResults(props.generationResults)
    if (builtGraph) {
      console.log('[Step5] 成功从生成结果构建场景图:', builtGraph)
      return builtGraph
    }
  }

  console.log('[Step5] 没有找到场景图数据')
  return null
})

// 从生成结果中构建场景图数据
const buildSceneGraphFromResults = (results) => {
  if (!results || results.length === 0) return null

  console.log('[Step5] 分析生成结果以构建场景图:', results.length, '个阶段')

  // 从后往前查找有有效场景图数据的阶段
  for (let i = results.length - 1; i >= 0; i--) {
    const result = results[i]
    if (result && result.status === 'success') {
      console.log(`[Step5] 检查阶段 ${i + 1} 的结果:`, result)

      // 优先使用已缓存的场景图数据
      if (result.sceneGraphData) {
        console.log(`[Step5] 使用阶段 ${i + 1} 的缓存场景图数据`)
        return result.sceneGraphData
      }

      // 如果没有缓存但有三元组，从三元组构建
      if (result.triples && result.triples.length > 0) {
        console.log(`[Step5] 从阶段 ${i + 1} 的三元组构建场景图`)
        return buildSceneGraphFromTriples(result.triples, `阶段${i + 1}场景`)
      }
    }
  }

  console.log('[Step5] 未找到有效的场景图数据')
  return null
}

// 从三元组构建场景图的辅助函数
const buildSceneGraphFromTriples = (triples, sceneTitle) => {
  const sceneId = sceneTitle || '场景'
  const nodes = [{ id: sceneId, name: sceneId, type: 'Scene', level: 1 }]
  const nodeSet = new Set([sceneId])
  const edges = []

  const relMap = [
    { k: 'wear', rel: 'wears', text: '穿着' },
    { k: 'hold', rel: 'holds', text: '拿着' },
    { k: 'hug', rel: 'hugs', text: '抱着' },
    { k: 'sits_on', rel: 'sits_on', text: '坐在' },
    { k: 'stand', rel: 'stands_on', text: '站在' },
    { k: 'in_front_of', rel: 'in_front_of', text: '前面有' },
    { k: 'behind', rel: 'behind', text: '后面有' },
    { k: 'next_to', rel: 'next_to', text: '旁边' },
    { k: 'above', rel: 'above', text: '上方' },
    { k: 'below', rel: 'below', text: '下方' },
    { k: 'near', rel: 'near', text: '附近' },
    { k: 'far_from', rel: 'far_from', text: '远离' },
    { k: 'connect', rel: 'connects_to', text: '连接' },
    { k: 'support', rel: 'supports', text: '支撑' },
    { k: 'cover', rel: 'covers', text: '覆盖' },
    { k: 'inside', rel: 'inside', text: '内部' },
    { k: 'contains', rel: 'contains', text: '包含' }
  ]

  const mapRel = (p) => {
    const key = String(p || '').toLowerCase()
    const found = relMap.find((r) => key.includes(r.k))
    return found
      ? { relationship: found.rel, relationshipText: found.text }
      : { relationship: 'connects_to', relationshipText: '连接' }
  }

  // 从三元组收集实体
  for (const t of triples) {
    if (!t || typeof t !== 'object') continue

    const s = String(t.subject || '').trim()
    const o = String(t.object || '').trim()
    const p = String(t.predicate || '').trim()

    if (s && !nodeSet.has(s)) {
      nodes.push({ id: s, name: s, type: 'Object', level: 3 })
      nodeSet.add(s)
      edges.push({ source: sceneId, target: s, relationship: 'contains', relationshipText: '包含' })
    }

    if (o && !nodeSet.has(o)) {
      nodes.push({ id: o, name: o, type: 'Object', level: 3 })
      nodeSet.add(o)
      edges.push({ source: sceneId, target: o, relationship: 'contains', relationshipText: '包含' })
    }

    if (s && o) {
      const { relationship, relationshipText } = mapRel(p)
      edges.push({ source: s, target: o, relationship, relationshipText })
    }
  }

  return { nodes, edges }
}

// 计算标准场景图
const standardSceneGraph = computed(() => {
  // 触发响应式更新（通过访问forceStandardSceneGraphUpdate）
  forceStandardSceneGraphUpdate.value

  console.log('[Step5] 重新计算标准场景图...')
  console.log('[Step5] forceStandardSceneGraphUpdate:', forceStandardSceneGraphUpdate.value)

  // 优先级1: 从props传入
  if (props.standardSceneGraph) {
    console.log('[Step5] 使用props传入的标准场景图')
    return props.standardSceneGraph
  }

  // 优先级2: 从userExperimentStateManager获取保存的标准场景图
  try {
    const savedStandardSceneGraph = userExperimentStateManager.getStandardSceneGraph()
    console.log(
      '[Step5] userExperimentStateManager.getStandardSceneGraph() 返回:',
      savedStandardSceneGraph
    )

    if (savedStandardSceneGraph) {
      console.log('[Step5] ✅ 使用保存的标准场景图')
      console.log('[Step5] 场景图数据预览:', {
        nodeCount: savedStandardSceneGraph.nodes?.length || 0,
        edgeCount: savedStandardSceneGraph.edges?.length || 0,
        firstNode: savedStandardSceneGraph.nodes?.[0]?.name || 'Unknown',
        sceneTitle: savedStandardSceneGraph.nodes?.[0]?.id || 'Unknown'
      })
      return savedStandardSceneGraph
    }
  } catch (error) {
    console.error('[Step5] 获取保存的标准场景图失败:', error)
  }

  // 优先级3: 尝试根据图片ID获取对应的标准场景图
  try {
    const imageId = localStorage.getItem('lab_selected_image_id') || ''
    console.log('[Step5] 尝试使用图片ID:', imageId)
    if (imageId) {
      const mappedSceneGraph = getStandardSceneGraphByImageId(imageId)
      if (mappedSceneGraph) {
        console.log('[Step5] 使用图片ID映射的标准场景图')
        return mappedSceneGraph
      }
    }
  } catch (e) {
    console.warn('获取图片ID对应的标准场景图失败:', e)
  }

  // 优先级4: 如果没有找到对应的场景图，根据图像描述自动生成（保底方案）
  console.log('[Step5] ⚠️ 使用图像描述生成的保底标准场景图')
  const fallbackGraph = getStandardSceneGraph(props.imageDescription || '')
  console.log('[Step5] 保底场景图:', fallbackGraph)
  return fallbackGraph
})

// 同步 props.isLoading
watch(
  () => props.isLoading,
  (newVal) => {
    internalIsLoading.value = newVal
  }
)

// 监听实验状态变化，确保标准场景图能够响应式更新
const forceStandardSceneGraphUpdate = ref(0)
watch(forceStandardSceneGraphUpdate, () => {
  // 这个watcher用于强制触发standardSceneGraph的重新计算
  console.log('[Step5] 强制更新标准场景图')
})

// 监听图片选择变化事件
let handleImageUpdated = null

// 监听生成结果变化，自动更新场景图
watch(
  () => props.generationResults,
  (newResults) => {
    if (newResults && newResults.length > 0) {
      console.log('[Step5] 检测到生成结果变化，更新场景图数据', newResults)
      // 触发重新计算
      nextTick(() => {
        const currentGraph = generatedSceneGraph.value
        console.log('[Step5] 重新计算后的场景图:', currentGraph)
      })
    }
  },
  { deep: true }
)

// 监听props变化
watch(
  () => props.generatedSceneGraph,
  (newGraph) => {
    if (newGraph) {
      console.log('[Step5] 接收到新的generatedSceneGraph:', newGraph)
    }
  },
  { immediate: true }
)

watch(
  () => props.sceneGraphData,
  (newData) => {
    if (newData) {
      console.log('[Step5] 接收到新的sceneGraphData:', newData)
    }
  },
  { immediate: true }
)

// 兼容非流式结果
watch(
  () => props.detailedInfo,
  (newVal) => {
    if (newVal && typeof newVal === 'string') {
      parseExecutionResult(newVal)
    }
  },
  { immediate: true }
)

// 添加 watch 逻辑
watch(
  executionSteps,
  (newSteps) => {
    if (isStateRestored.value && newSteps && newSteps.length > 0) {
      console.log('[Step5] 执行步骤变化，自动保存状态')
      saveState()
    }
  },
  { deep: true }
)

watch(
  evaluationResult,
  (newResult) => {
    if (isStateRestored.value && newResult) {
      console.log('[Step5] 评估结果变化，自动保存状态')
      saveState()
    }
  },
  { deep: true }
)

// 定義事件處理函數，以便在卸載時正確移除
let handleStateRestore = null
let handleStateClear = null

// 組件掛載時恢復狀態
onMounted(() => {
  console.log('[Step5] 組件已掛載，等待狀態恢復事件...')
  console.log('[Step5] 初始props状态:')
  console.log('  - generatedSceneGraph:', props.generatedSceneGraph)
  console.log('  - sceneGraphData:', props.sceneGraphData)
  console.log('  - generationResults:', props.generationResults)

  // 監聽狀態恢復事件
  handleStateRestore = () => {
    console.log('[Step5] 收到狀態恢復事件，開始恢復狀態...')
    restoreState()
  }

  // 監聽狀態清除事件
  handleStateClear = () => {
    console.log('[Step5] 收到狀態清除事件，重置狀態...')
    // 重置狀態
    executionSteps.value = []
    evaluationResult.value = null
    isStateRestored.value = true
  }

  // 监听图片选择更新事件
  handleImageUpdated = () => {
    console.log('[Step5] 收到图片更新事件，强制更新标准场景图...')
    forceStandardSceneGraphUpdate.value++
  }

  // 添加事件監聽器
  window.addEventListener('experiment_state_restore', handleStateRestore)
  window.addEventListener('experiment_state_clear', handleStateClear)
  window.addEventListener('lab_selected_image_updated', handleImageUpdated)

  // 直接恢復狀態
  setTimeout(() => {
    console.log('[Step5] 開始恢復狀態...')
    restoreState()
    isStateRestored.value = true

    // 检查当前场景图状态
    const currentGraph = generatedSceneGraph.value
    console.log('[Step5] 恢复后的场景图:', currentGraph)
  }, 100)
})

// 組件卸載時清理事件監聽器
onBeforeUnmount(() => {
  try {
    if (handleStateRestore) {
      window.removeEventListener('experiment_state_restore', handleStateRestore)
    }
    if (handleStateClear) {
      window.removeEventListener('experiment_state_clear', handleStateClear)
    }
    if (handleImageUpdated) {
      window.removeEventListener('lab_selected_image_updated', handleImageUpdated)
    }
    console.log('[Step5] 事件監聽器已清理')
  } catch (error) {
    console.error('[Step5] 清理事件監聽器失敗:', error)
  }
})

// 渲染 Markdown
function getMarkdownHtml(content) {
  try {
    return marked(content)
  } catch (e) {
    console.error('Markdown 解析错误:', e)
    return `<pre>${content}</pre>`
  }
}

// 处理流式 chunk
function processStreamChunk(stepIndex, content) {
  if (!executionSteps.value[stepIndex]) {
    executionSteps.value[stepIndex] = {
      title: `步骤 ${stepIndex + 1}: ${props.planList[stepIndex] || ''}`,
      content: content,
      htmlContent: getMarkdownHtml(content)
    }
  } else {
    executionSteps.value[stepIndex].content += content
    executionSteps.value[stepIndex].htmlContent = getMarkdownHtml(
      executionSteps.value[stepIndex].content
    )
  }
  executionSteps.value = [...executionSteps.value] // 触发响应式更新
  nextTick()
}

const handleExecutePlan = async () => {
  if (!props.planList || props.planList.length === 0) {
    message.warn('计划列表为空，无法执行。')
    return
  }

  emits('update:isLoading', true)
  internalIsLoading.value = true
  apiError.value = null
  hasAttemptedExecution.value = true
  executionSteps.value = [] // 清空步骤
  totalSteps.value = 0
  isExecutionComplete.value = false

  // 预先创建第一个步骤卡片，避免显示"未能获取计划执行结果或结果为空"
  if (props.planList && props.planList.length > 0) {
    executionSteps.value = [
      {
        title: `步骤 1: ${props.planList[0] || ''}`,
        content: '正在执行...',
        htmlContent: '<p>正在执行...</p>'
      }
    ]
  }

  try {
    const response = await fetch('/api/execute-plan-stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Accept: 'text/event-stream'
      },
      body: JSON.stringify({
        plan_list: props.planList,
        image_caption: props.imageDescription
      })
    })

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({
        detail: '执行计划流失败'
      }))
      throw new Error(errorData.detail || `HTTP error! status: ${response.status}`)
    }

    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })

      let eolIndex
      while ((eolIndex = buffer.indexOf('\n\n')) >= 0) {
        const line = buffer.substring(0, eolIndex).trim()
        buffer = buffer.substring(eolIndex + 2)

        if (line.startsWith('data:')) {
          const jsonData = line.substring('data:'.length).trim()
          try {
            const event = JSON.parse(jsonData)
            console.log('收到 SSE 事件:', event)

            switch (event.event) {
              case 'init':
                totalSteps.value = event.data.total_steps || 0
                // 不再预先创建所有步骤卡片
                internalIsLoading.value = false // 初始化后停止加载
                break

              case 'step_start':
                const { step_index, step } = event.data
                // 创建新步骤，使用编号格式
                executionSteps.value[step_index] = {
                  title: `步骤 ${step_index + 1}: ${step}`,
                  content: '',
                  htmlContent: ''
                }
                executionSteps.value = [...executionSteps.value]
                break

              case 'chunk':
                const { step_index: chunkStepIndex, content } = event.data
                processStreamChunk(chunkStepIndex, content)
                break

              case 'step_complete':
                const { step_index: completeStepIndex, final_output } = event.data
                if (executionSteps.value[completeStepIndex]) {
                  executionSteps.value[completeStepIndex].content = final_output
                  executionSteps.value[completeStepIndex].htmlContent =
                    getMarkdownHtml(final_output)
                  executionSteps.value = [...executionSteps.value]
                }
                break

              case 'error':
                throw new Error(event.data)

              case 'complete':
                isExecutionComplete.value = true
                internalIsLoading.value = false
                emits('update:isLoading', false)
                // 保存最终结果，使用编号格式
                const finalResult = executionSteps.value
                  .map(
                    (step, idx) => `步骤 ${idx + 1}: ${props.planList[idx]}\n输出: ${step.content}`
                  )
                  .join('\n\n')
                emits('update:detailedInfo', finalResult)
                message.success('计划执行完成！')
                return

              default:
                console.warn('未知事件类型:', event.event)
            }
          } catch (e) {
            console.error('解析 SSE 数据错误:', e, jsonData)
            apiError.value = `解析流数据失败: ${e.message}`
          }
        }
      }
    }
  } catch (error) {
    console.error('执行计划流错误:', error)
    apiError.value = error.message || '执行计划时发生未知错误。'
    message.error(apiError.value)
    executionSteps.value = []
  } finally {
    if (internalIsLoading.value) {
      internalIsLoading.value = false
      emits('update:isLoading', false)
    }
  }
}

// 解析非流式结果
function parseExecutionResult(resultText) {
  if (!resultText || typeof resultText !== 'string') {
    executionSteps.value = []
    return
  }
  const stepRegex = /步骤 (\d+): (.*?)\n输出: (.*?)(?=\n\n步骤|$)/gs
  const steps = []
  let match
  while ((match = stepRegex.exec(resultText))) {
    const stepNum = match[1]?.trim()
    const step = match[2]?.trim()
    const output = match[3]?.trim()
    if (step && output) {
      steps.push({
        title: `步骤 ${stepNum}: ${step}`,
        content: output,
        htmlContent: getMarkdownHtml(output)
      })
    }
  }
  executionSteps.value = steps
  isExecutionComplete.value = true
}

// 场景图评估功能
const handleEvaluateSceneGraph = async () => {
  if (!generatedSceneGraph.value || !standardSceneGraph.value) {
    message.warn('缺少场景图数据，无法进行评估。')
    return
  }

  // 验证数据格式
  console.log('[Step5] 生成的场景图数据:', generatedSceneGraph.value)
  console.log('[Step5] 标准场景图数据:', standardSceneGraph.value)

  if (!generatedSceneGraph.value.nodes || !generatedSceneGraph.value.edges) {
    message.error('生成的场景图数据格式不正确，缺少 nodes 或 edges')
    return
  }

  if (!standardSceneGraph.value.nodes || !standardSceneGraph.value.edges) {
    message.error('标准场景图数据格式不正确，缺少 nodes 或 edges')
    return
  }

  evaluationLoading.value = true
  apiError.value = null

  try {
    // 获取当前实验的图像URL
    const currentImageUrl = localStorage.getItem('lab_selected_image_path') || ''
    console.log('[Step5] 当前图像URL:', currentImageUrl)

    // 验证图像URL格式
    let validImageUrl = ''
    if (currentImageUrl) {
      if (currentImageUrl.startsWith('http://') || currentImageUrl.startsWith('https://')) {
        validImageUrl = currentImageUrl
      } else if (currentImageUrl.startsWith('/')) {
        // 如果是相对路径，转换为完整URL
        validImageUrl = `${window.location.origin}${currentImageUrl}`
      } else if (currentImageUrl.startsWith('src/')) {
        // 如果是src/开头的路径，转换为完整URL
        validImageUrl = `${window.location.origin}/${currentImageUrl}`
      } else {
        console.warn('[Step5] 图像URL格式不正确:', currentImageUrl)
      }
    }

    // 检查图像URL是否可访问
    if (validImageUrl) {
      try {
        // 检查是否是本地开发服务器的URL
        if (
          validImageUrl.includes('localhost') ||
          validImageUrl.includes('127.0.0.1') ||
          validImageUrl.includes('10.104.96.139')
        ) {
          console.warn('[Step5] 检测到本地URL，后端将尝试使用图像进行评估:', validImageUrl)
          // 保留本地URL，让后端尝试使用图像评估
        } else {
          console.log('[Step5] 使用外部图像URL进行评估:', validImageUrl)
        }
      } catch (e) {
        console.warn('[Step5] URL验证失败:', e)
        validImageUrl = ''
      }
    }

    // 如果没有有效的图像URL，显示提示信息
    if (!validImageUrl) {
      console.log('[Step5] 将进行纯文本场景图评估（不包含图像）')
    } else {
      console.log('[Step5] 将使用图像进行场景图评估')
    }

    console.log('[Step5] 验证后的图像URL:', validImageUrl)

    const requestData = {
      generated_scene_graph: generatedSceneGraph.value,
      standard_scene_graph: standardSceneGraph.value,
      image_description: props.imageDescription || '',
      evaluation_criteria: ['节点准确性', '关系准确性', '层级结构', '完整性', '一致性'],
      image_url: validImageUrl // 添加验证后的图像URL
    }

    console.log('[Step5] 发送评估请求数据:', requestData)

    const response = await fetch('/api/evaluate-scene-graph', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(requestData)
    })

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({
        detail: '场景图评估失败'
      }))
      console.error('API 错误响应:', errorData)
      throw new Error(
        errorData.detail || errorData.message || `HTTP error! status: ${response.status}`
      )
    }

    const result = await response.json()

    // 检查是否有错误
    if (result.error) {
      console.error('场景图评估API错误:', result.error)
      apiError.value = result.error

      // 顯示更友好的錯誤提示
      if (result.error.includes('API調用超時')) {
        message.error('評估超時，請檢查網絡連接後重試', 5)
      } else if (result.error.includes('API Key')) {
        message.error('API配置錯誤，請聯繫管理員檢查環境變量配置', 5)
      } else if (result.error.includes('連接')) {
        message.error('無法連接到評估服務，請檢查網絡連接', 5)
      } else if (result.error.includes('解析失敗')) {
        message.error('大模型返回格式錯誤，請重試', 5)
        console.log('大模型原始返回:', result.raw_response)
      } else {
        message.error(`評估失敗: ${result.error}`, 5)
      }

      // 即使出錯也顯示部分結果（如果有的話）
      if (result.overall_score > 0 || result.evaluation_mode !== 'error') {
        evaluationResult.value = result
      }
    } else {
      evaluationResult.value = result

      // 根據評估模式顯示不同的成功提示
      if (result.evaluation_mode === 'image') {
        message.success('場景圖評估完成！（基於圖像的智能評估）', 3)
      } else if (result.evaluation_mode === 'text') {
        message.success('場景圖評估完成！（基於文本的智能評估）', 3)
      } else {
        message.success('場景圖評估完成！', 3)
      }

      console.log('[Step5] 評估成功，評分:', result.overall_score)
      console.log('[Step5] 評估模式:', result.evaluation_mode)
    }
  } catch (error) {
    console.error('场景图评估错误:', error)
    apiError.value = error.message || '场景图评估时发生未知错误。'
    message.error(apiError.value)
  } finally {
    evaluationLoading.value = false
  }
}

// 获取评分颜色
const getScoreColor = (score) => {
  if (score >= 90) return '#52c41a' // 绿色
  if (score >= 80) return '#1890ff' // 蓝色
  if (score >= 70) return '#faad14' // 橙色
  if (score >= 60) return '#fa8c16' // 深橙色
  return '#ff4d4f' // 红色
}

// 获取评分标签
const getScoreLabel = (key) => {
  const labels = {
    node_accuracy: '节点准确性',
    relationship_accuracy: '关系准确性',
    hierarchy_structure: '层级结构',
    completeness: '完整性',
    consistency: '一致性'
  }
  return labels[key] || key
}

// 获取评估模式文本
const getEvaluationModeText = (mode) => {
  const modeTexts = {
    image: '圖像智能評估',
    text: '文本智能評估',
    text_fallback: '文本評估（降級）',
    simple_statistical: '簡化統計評估',
    error: '評估失敗'
  }
  return modeTexts[mode] || '未知模式'
}
</script>

<style scoped>
.experiment-step {
  margin-bottom: 30px;
  background-color: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08), 0 8px 24px rgba(0, 0, 0, 0.06);
  padding: 24px;
}

.step-header {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
}

.step-icon {
  font-size: 28px;
  color: #1890ff;
  margin-right: 12px;
}

.step-title {
  margin-bottom: 0 !important;
  font-weight: 600 !important;
  color: #262626;
}

.step-info {
  margin-bottom: 24px;
  border-radius: 8px;
  font-size: 16px;
}

.section-title {
  display: flex;
  align-items: center;
  font-size: 18px;
  font-weight: 600;
  color: #262626;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #f0f0f0;
}

.section-title :deep(svg) {
  margin-right: 8px;
  font-size: 20px;
  color: #1890ff;
}

.mb-4 {
  margin-bottom: 16px !important;
}

.mt-4 {
  margin-top: 16px !important;
}

.mt-6 {
  margin-top: 24px !important;
}

.ml-4 {
  margin-left: 16px !important;
}

.error-message {
  margin-top: 16px;
}

.step-output {
  margin-top: 32px;
  background-color: #fff;
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.1);
  padding: 20px;
  user-select: text;
}

.result-card {
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.result-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.step-result-title {
  font-size: 1.5em;
  font-weight: 600;
  color: #262626;
  margin: 0;
}

.execute-btn,
.next-btn {
  height: 48px;
  font-size: 16px;
  font-weight: 500;
  border-radius: 8px;
  padding: 0 20px;
  display: flex;
  align-items: center;
  transition: all 0.3s ease;
}

.execute-btn {
  background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
}

.next-btn {
  background: linear-gradient(135deg, #52c41a 0%, #389e0d 100%);
}

.execute-btn:hover,
.next-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.execute-btn:disabled,
.next-btn:disabled {
  background: #f5f5f5;
  color: rgba(0, 0, 0, 0.25);
  border-color: #d9d9d9;
  box-shadow: none;
  transform: none;
}

.next-step-action {
  display: flex;
  justify-content: flex-end;
  margin-top: 24px;
}

.step-output :deep(h1),
.step-output :deep(h2),
.step-output :deep(h3),
.step-output :deep(h4),
.step-output :deep(h5),
.step-output :deep(h6) {
  margin-top: 1em;
  margin-bottom: 0.5em;
  font-weight: bold;
}

.step-output :deep(p) {
  margin-bottom: 1em;
  line-height: 1.6;
}

.step-output :deep(ul),
.step-output :deep(ol) {
  margin-bottom: 1em;
  padding-left: 2em;
}

.step-output :deep(li) {
  margin-bottom: 0.5em;
}

.step-output :deep(pre) {
  background-color: #f0f8ff;
  padding: 10px;
  border-radius: 4px;
  white-space: pre-wrap;
  word-wrap: break-word;
  overflow-x: auto;
  border: 1px solid #d9eaff;
}

.step-output :deep(code) {
  font-family: monospace;
  background-color: #dcf0ff;
  padding: 0.2em 0.4em;
  border-radius: 3px;
}

.step-output :deep(pre code) {
  background-color: transparent;
  padding: 0;
}

.step-output :deep(blockquote) {
  border-left: 4px solid #add8e6;
  padding-left: 1em;
  margin-left: 0;
  color: #555;
  background-color: #f0f8ff;
}

.step-output :deep(table) {
  border-collapse: collapse;
  width: 100%;
  margin-bottom: 1em;
}

.step-output :deep(th),
.step-output :deep(td) {
  border: 1px solid #cce7ff;
  padding: 8px;
  text-align: left;
}

.step-output :deep(th) {
  background-color: #e6f7ff;
}

.ant-spin-container {
  width: 100%;
}

:deep(.ant-alert-message) {
  font-size: 16px;
  font-weight: 600;
  color: #262626;
}

:deep(.ant-spin-text) {
  font-size: 14px;
  margin-top: 8px;
}

/* 场景图对比样式 */
.scene-graph-comparison {
  background-color: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.no-scene-graph {
  background-color: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  text-align: center;
}

.single-scene-graph {
  background-color: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.waiting-placeholder {
  height: 500px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.debug-info {
  border: 1px solid #d9d9d9;
  margin-bottom: 16px;
}

.debug-info pre {
  background: #f8f8f8;
  padding: 8px;
  border-radius: 4px;
  overflow-x: auto;
  max-height: 200px;
  font-size: 10px;
}

.comparison-row {
  margin-top: 16px;
}

.scene-graph-card {
  height: 400px;
  border-radius: 8px;
  overflow: hidden;
}

.scene-graph-preview {
  height: 500px;
  width: 100%;
  border-radius: 6px;
  overflow: hidden;
}

/* 标签切换模式 */
.tabs-mode .tab-preview {
  height: 700px;
  width: 100%;
  border-radius: 8px;
  overflow: hidden;
  background: #f8f9fa;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 评估按钮样式 */
.evaluation-actions {
  text-align: left;
  padding: 16px 0 0 0;
  margin-top: 16px;
  border-top: 1px solid #f0f0f0;
}

.evaluate-btn {
  height: 56px;
  font-size: 18px;
  font-weight: 600;
  border-radius: 12px;
  padding: 0 32px;
  background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
  border: none;
  box-shadow: 0 4px 16px rgba(24, 144, 255, 0.3);
  transition: all 0.3s ease;
}

.evaluate-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(24, 144, 255, 0.4);
}

/* 评估结果样式 */
.evaluation-result {
  background-color: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.evaluation-card {
  border-radius: 12px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
}

.overall-score-section {
  text-align: center;
  padding: 20px 0;
  border-bottom: 1px solid #f0f0f0;
  margin-bottom: 20px;
}

.score-display {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 20px;
}

.score-text {
  text-align: left;
}

.score-number {
  font-size: 48px;
  font-weight: bold;
  color: #1890ff;
  line-height: 1;
}

.score-label {
  font-size: 16px;
  color: #666;
  margin-top: 8px;
}

.evaluation-mode-indicator {
  margin-top: 8px;
  text-align: center;
}

.detailed-scores h4,
.comparison-analysis h4,
.strengths h4,
.weaknesses h4,
.suggestions h4 {
  color: #262626;
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.score-item {
  margin-bottom: 16px;
  padding: 12px;
  background-color: #fafafa;
  border-radius: 8px;
}

.score-item .score-label {
  font-size: 14px;
  font-weight: 500;
  color: #262626;
  margin-bottom: 8px;
}

.score-value {
  font-size: 14px;
  font-weight: 600;
  color: #1890ff;
  text-align: right;
  margin-top: 4px;
}

.analysis-content {
  background-color: #f8f9fa;
  padding: 16px;
  border-radius: 8px;
  line-height: 1.6;
  color: #262626;
}

.strengths-weaknesses {
  margin-top: 20px;
}

.strengths,
.weaknesses {
  padding: 16px;
  border-radius: 8px;
}

.strengths {
  background-color: #f6ffed;
  border-left: 4px solid #52c41a;
}

.weaknesses {
  background-color: #fff2f0;
  border-left: 4px solid #ff4d4f;
}

.strengths h4,
.weaknesses h4 {
  margin-bottom: 12px;
}

.strengths ul,
.weaknesses ul,
.suggestions ul {
  margin: 0;
  padding-left: 20px;
}

.strengths li,
.weaknesses li,
.suggestions li {
  margin-bottom: 8px;
  line-height: 1.5;
}

.strength-icon {
  color: #52c41a;
}

.weakness-icon {
  color: #ff4d4f;
}

.suggestion-icon {
  color: #faad14;
}

.suggestions {
  background-color: #fffbe6;
  padding: 16px;
  border-radius: 8px;
  border-left: 4px solid #faad14;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .comparison-row .ant-col {
    margin-bottom: 16px;
  }

  .score-display {
    flex-direction: column;
    gap: 12px;
  }

  .score-text {
    text-align: center;
  }

  .strengths-weaknesses .ant-col {
    margin-bottom: 16px;
  }
}
</style>
