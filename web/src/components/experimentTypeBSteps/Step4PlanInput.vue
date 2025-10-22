<template>
  <div class="staged-kg-view">
    <div class="step-header">
      <experiment-outlined class="step-icon" />
      <a-typography-title :level="3" class="step-title"> 步骤 2: 场景图生成 </a-typography-title>
    </div>

    <a-alert
      type="info"
      show-icon
      class="step-info"
      message="实验指引"
      description="基于上一步选择的实验图片，按照给出的四个阶段的逐步描述来生成场景图。"
    />

    <!-- 分阶段知识图谱生成器 -->
    <div class="staged-kg-container">
      <!-- 选中图片显示区域 -->
      <div v-if="selectedImagePath" class="external-image-section">
        <div class="image-preview">
          <img :src="selectedImagePath" class="external-image" alt="Selected Image" />
          <div class="image-info">使用上一步选择的图片</div>
        </div>
      </div>

      <!-- 图片上传区域 - 当没有外部传入图片时显示 -->
      <div v-else class="upload-section">
        <el-upload
          class="image-uploader"
          :show-file-list="false"
          :before-upload="handleImageUpload"
          accept="image/*"
          drag
        >
          <div v-if="!uploadedImage" class="upload-placeholder">
            <el-icon class="upload-icon"><Upload /></el-icon>
            <div class="upload-text">点击或拖拽上传图片</div>
          </div>
          <img v-else :src="uploadedImage" class="uploaded-image" alt="Uploaded" />
        </el-upload>
      </div>

      <!-- 主要内容区域 -->
      <div v-if="currentImage" class="main-content">
        <!-- 左侧：阶段输入和结果显示 -->
        <div class="left-panel">
          <div class="stage-inputs">
            <h3>分阶段描述输入:</h3>

            <!-- 阶段的输入框 -->
            <div v-for="(stage, index) in stages" :key="index" class="stage-input-group">
              <div class="stage-header">
                <h4 v-if="!stage.isCustom" class="stage-title">{{ stage.title }}</h4>
                <el-input
                  v-else
                  v-model="stage.title"
                  size="small"
                  class="stage-title-input"
                  placeholder="可自定义标题"
                />
                <span class="stage-hint">{{ stage.hint }}</span>
              </div>
              <el-input
                v-model="stage.text"
                type="textarea"
                :placeholder="stage.placeholder"
                :rows="3"
                class="stage-textarea"
              />
              <div
                class="stage-actions"
                v-if="(stage.isCustom && index >= 4) || index === stages.length - 1"
              >
                <el-button
                  size="small"
                  type="danger"
                  @click="removeStage(index)"
                  v-if="stage.isCustom && index >= 4"
                >
                  删除自定义阶段
                </el-button>
                <!-- <el-button
                  size="small"
                  type="primary"
                  plain
                  @click="addStage"
                  v-if="index === stages.length - 1"
                >
                  添加阶段
                </el-button> -->
              </div>
            </div>

            <!-- 开始生成按钮 -->
            <div class="generate-btn-container">
              <el-button
                type="primary"
                @click="startGeneration"
                :loading="isGenerating"
                :disabled="!canStartGeneration"
                class="generate-btn"
              >
                {{ isGenerating ? '生成中...' : '开始生成场景图' }}
              </el-button>
            </div>
          </div>

          <!-- 生成结果显示 -->
          <div v-if="generationResults.length > 0" class="results-section">
            <h3>生成结果</h3>

            <div v-for="(result, index) in generationResults" :key="index" class="stage-result">
              <div class="result-header">
                <h4>阶段 {{ index + 1 }}: {{ stages[index].title }}</h4>
                <el-tag :type="result.status === 'success' ? 'success' : 'danger'">
                  {{ result.status === 'success' ? '完成' : '失败' }}
                </el-tag>
              </div>

              <div class="result-content">
                <!-- 累积文本显示 -->
                <div class="accumulated-text">
                  <strong>累积描述：</strong>
                  <p>{{ result.accumulatedText }}</p>
                </div>

                <!-- 三元组显示 -->
                <div class="triples-section">
                  <strong>优化后的三元组 ({{ result.triplesCount }}个)：</strong>
                  <div
                    v-if="
                      result.originalTriples &&
                      result.originalTriples.length !== result.triplesCount
                    "
                    class="optimization-info"
                  >
                    <el-tag type="success" size="small">
                      已优化：{{ result.originalTriples.length }} → {{ result.triplesCount }}
                    </el-tag>
                  </div>
                  <div v-if="result.loading" class="loading-triples">
                    <el-icon class="is-loading"><Loading /></el-icon>
                    <span>正在加载三元组数据...</span>
                  </div>
                  <div v-else-if="result.triples && result.triples.length > 0" class="triples-list">
                    <div
                      v-for="(triple, tIndex) in result.triples"
                      :key="tIndex"
                      class="triple-item"
                      :class="{
                        'optimized-triple':
                          result.originalTriples &&
                          !result.originalTriples.some(
                            (orig) =>
                              orig.subject === triple.subject &&
                              orig.predicate === triple.predicate &&
                              orig.object === triple.object
                          )
                      }"
                    >
                      <span class="subject">{{ triple.subject }}</span>
                      <span class="predicate">{{ triple.predicate }}</span>
                      <span class="object">{{ triple.object }}</span>
                      <el-tag
                        v-if="
                          result.originalTriples &&
                          !result.originalTriples.some(
                            (orig) =>
                              orig.subject === triple.subject &&
                              orig.predicate === triple.predicate &&
                              orig.object === triple.object
                          )
                        "
                        type="info"
                        size="small"
                        class="new-tag"
                        >新增</el-tag
                      >
                    </div>
                  </div>
                  <p v-else class="no-triples">未提取到有效三元组</p>

                  <!-- 原始三元组对比按钮 -->
                  <div
                    v-if="result.originalTriples && result.originalTriples.length > 0"
                    class="compare-section"
                  >
                    <el-button size="small" type="text" @click="toggleTripleComparison(index)">
                      {{ showOriginalTriples[index] ? '隐藏原始三元组' : '查看原始三元组对比' }}
                    </el-button>
                  </div>

                  <!-- 原始三元组显示 -->
                  <div
                    v-if="showOriginalTriples[index] && result.originalTriples"
                    class="original-triples"
                  >
                    <h5>原始三元组 ({{ result.originalTriples.length }}个)：</h5>
                    <div class="triples-list original">
                      <div
                        v-for="(triple, tIndex) in result.originalTriples"
                        :key="`orig-${tIndex}`"
                        class="triple-item original-triple"
                      >
                        <span class="subject">{{ triple.subject }}</span>
                        <span class="predicate">{{ triple.predicate }}</span>
                        <span class="object">{{ triple.object }}</span>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- 错误信息显示 -->
                <div v-if="result.status === 'error'" class="error-section">
                  <el-alert
                    :title="`阶段 ${index + 1} 生成失败`"
                    :description="result.error"
                    type="error"
                    show-icon
                    :closable="false"
                  />
                </div>

                <!-- 可视化按钮 -->
                <div v-else class="visualization-section">
                  <!-- <el-button
                    type="success"
                    @click="show2D(index)"
                    :disabled="!result.htmlUrl"
                    class="viz-btn"
                  >
                    查看 2D
                  </el-button> -->

                  <div class="viz-buttons-container">
                    <el-button
                      type="primary"
                      @click="show3D(index)"
                      :disabled="!(result.jsonUrl || (result.triples && result.triples.length))"
                      class="viz-btn-3d"
                    >
                      查看 3D 场景图
                    </el-button>

                    <el-button
                      type="info"
                      @click="downloadData(index)"
                      :disabled="!result.jsonUrl"
                      size="small"
                      class="viz-btn-download"
                    >
                      <el-icon><Download /></el-icon>
                      下载数据
                    </el-button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 右侧：可视化展示 -->
        <div class="right-panel">
          <div v-if="viewMode === '2d' && currentVisualization" class="visualization-container">
            <div class="viz-header">
              <h3>2D 可视化 - 阶段 {{ currentVisualization.stage + 1 }}</h3>
              <el-button @click="closeVisualization" size="small">
                <el-icon><Close /></el-icon>
              </el-button>
            </div>
            <iframe
              :src="currentVisualization.url"
              class="visualization-iframe"
              frameborder="0"
            ></iframe>
          </div>

          <div v-else-if="viewMode === '3d' && sceneGraphData" class="visualization-container">
            <div class="viz-header">
              <h3>3D 场景图</h3>
              <div>
                <el-button
                  v-if="sceneJsonUrl"
                  @click="downloadSceneJson"
                  size="small"
                  type="info"
                  plain
                >
                  下载3D数据
                </el-button>
                <el-button @click="closeVisualization" size="small">
                  <el-icon><Close /></el-icon>
                </el-button>
              </div>
            </div>
            <ThreeDPyramidGraph :graphData="sceneGraphData" />
          </div>

          <div v-else class="visualization-placeholder">
            <el-icon class="placeholder-icon"><PieChart /></el-icon>
            <p>点击"查看可视化"按钮显示场景图</p>
          </div>
        </div>
      </div>

      <!-- 进度指示器 -->
      <div v-if="isGenerating" class="progress-section">
        <el-progress :percentage="generationProgress" :show-text="true" :format="formatProgress" />
        <p class="progress-text">{{ currentProcessingStage }}</p>
      </div>
    </div>

    <div class="next-step-action" v-if="selectedImagePath || uploadedImage">
      <a-button type="primary" size="large" @click="goToNextStep" class="next-btn"
        >前往下一步实验流程</a-button
      >
    </div>
  </div>
</template>

<script setup>
import { defineProps, defineEmits, ref, watch, computed, onMounted, onBeforeUnmount } from 'vue'
import { ExperimentOutlined } from '@ant-design/icons-vue'
import { Upload, Download, Close, PieChart, Loading } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import ThreeDPyramidGraph from '@/components/Three/ThreeDPyramidGraph.vue'
import MarkdownIt from 'markdown-it'
import userExperimentStateManager from '@/utils/userExperimentStateManager'

// 创建markdown-it实例
const md = new MarkdownIt({
  html: true, // 启用HTML标签
  breaks: true, // 将\n转换为<br>
  linkify: true // 自动将URL转换为链接
})

// 添加计算属性用于渲染Markdown
const renderedDescription = computed(() => {
  if (!props.imageDescription) return ''
  return md.render(props.imageDescription)
})

const props = defineProps({
  planPrompt: { type: String, default: '' },
  imageDescription: { type: String, default: null },
  experimentData: { type: Object, default: () => null },
  isLoading: { type: Boolean, default: false },
  planList: { type: Array, default: () => [] }
})

const emits = defineEmits([
  'update:planPrompt',
  'update:planList',
  'update:isLoading',
  'next',
  'update:sceneGraphData',
  'update:generationResults',
  'update:generatedSceneGraph'
])

const goToNextStep = () => {
  // 傳遞場景圖數據到下一步
  if (sceneGraphData.value) {
    emits('update:sceneGraphData', sceneGraphData.value)
  }
  if (generationResults.value && generationResults.value.length > 0) {
    emits('update:generationResults', generationResults.value)
  }

  // 找到阶段4（最后一个阶段）的场景图数据
  let stage4SceneGraph = null

  // 优先从生成结果中获取阶段4的场景图
  if (generationResults.value && generationResults.value.length > 0) {
    const lastStageIndex = generationResults.value.length - 1
    const lastStageResult = generationResults.value[lastStageIndex]

    if (lastStageResult && lastStageResult.status === 'success' && lastStageResult.sceneGraphData) {
      stage4SceneGraph = lastStageResult.sceneGraphData
      console.log('[Step4] 找到阶段4的缓存场景图数据:', stage4SceneGraph)
    }
  }

  // 如果没有找到阶段4的缓存数据，使用当前显示的场景图或final3DSceneGraph
  if (!stage4SceneGraph) {
    if (final3DSceneGraph.value) {
      stage4SceneGraph = final3DSceneGraph.value
      console.log('[Step4] 使用final3DSceneGraph作为阶段4数据:', stage4SceneGraph)
    } else if (sceneGraphData.value) {
      stage4SceneGraph = sceneGraphData.value
      console.log('[Step4] 使用当前sceneGraphData作为阶段4数据:', stage4SceneGraph)
    }
  }

  // 傳遞阶段4的場景圖數據
  if (stage4SceneGraph) {
    console.log('[Step4] 傳遞阶段4的場景圖數據到Step5:', stage4SceneGraph)
    emits('update:generatedSceneGraph', stage4SceneGraph)
  } else {
    console.warn('[Step4] 未找到有效的阶段4场景图数据')
  }

  emits('next')
}

// ================= 分階段知識圖譜邏輯 =================

// 获取用户ID的辅助函数
const getCurrentUserId = () => {
  try {
    const userInfo = localStorage.getItem('user_info') || sessionStorage.getItem('user_info')
    if (userInfo) {
      const user = JSON.parse(userInfo)
      return user.user_id || user.id || null
    }
  } catch (error) {
    console.error('[Step4] 获取用户ID失败:', error)
  }
  return null
}

// 從上一步獲取選中的圖片路徑
const selectedImagePath = ref('')
const uploadedImage = ref('')
const isGenerating = ref(false)
const generationProgress = ref(0)
const currentProcessingStage = ref('')
const generationResults = ref([])
const currentVisualization = ref(null)
const viewMode = ref(null) // '2d' | '3d' | null
const sceneGraphData = ref(null)
const sceneJsonUrl = ref('')
const cachedSessionId = ref('')
const final3DSceneGraph = ref(null) // 保存最後一步的3D場景圖數據
const showOriginalTriples = ref({}) // 控制原始三元组显示状态
let syncTimerId = null

// 状态恢复标记
const isStateRestored = ref(false)

// 默认阶段配置
const DEFAULT_STAGES = [
  {
    title: '场景概述',
    hint: '描述整体场景或事件',
    placeholder: '请描述图片的整体场景，例如：这是一个室内办公场景...',
    text: '',
    isCustom: false
  },
  {
    title: '主要主体',
    hint: '描述主要人物、物体及其动作',
    placeholder: '请描述图片中的主要主体和它们的动作，例如：一位程序员正在电脑前工作...',
    text: '',
    isCustom: false
  },
  {
    title: '背景环境',
    hint: '描述背景、环境信息',
    placeholder: '请描述图片的背景和环境信息，例如：办公室内有书架、窗户...',
    text: '',
    isCustom: false
  },
  {
    title: '关键细节',
    hint: '补充重要的细节信息',
    placeholder: '请补充图片中的关键细节，例如：桌子上有咖啡杯、键盘...',
    text: '',
    isCustom: false
  }
]

// 阶段配置
const stages = ref([])

// 计算属性
const currentImage = computed(() => {
  return selectedImagePath.value || uploadedImage.value
})

const canStartGeneration = computed(() => {
  return currentImage.value && stages.value.every((stage) => stage.text.trim())
})

// 状态恢复函数
const restoreStep4State = () => {
  try {
    console.log('[Step4] 开始恢复状态...')

    // 恢复选中的图片
    const imageData = userExperimentStateManager.getSelectedImage()
    if (imageData.path) {
      selectedImagePath.value = imageData.path
      console.log('[Step4] 恢复选中图片:', imageData.path)
    }

    // 恢复阶段数据
    const step3Data = userExperimentStateManager.getStep3Data()
    if (step3Data.promptInputs.length > 0) {
      const newStages = step3Data.promptInputs.map((input, index) => ({
        title: input.title || `阶段 ${index + 1}`,
        hint: input.description || '描述细节',
        placeholder: `请输入${input.title || `阶段 ${index + 1}`}的描述...`,
        text: input.value || '',
        isCustom: input.isCustom || index >= 4
      }))
      stages.value = newStages
      console.log('[Step4] 恢复阶段数据:', stages.value.length, '个阶段')
    } else {
      // 使用默认阶段配置
      stages.value = [...DEFAULT_STAGES]
    }

    // 恢复Step4的生成结果
    const step4Data = userExperimentStateManager.getStep4Data()
    if (step4Data.generationResults.length > 0) {
      generationResults.value = step4Data.generationResults
      console.log('[Step4] 恢复生成结果:', generationResults.value.length, '个结果')
    }

    if (step4Data.sceneGraphData) {
      sceneGraphData.value = step4Data.sceneGraphData
      console.log('[Step4] 恢复场景图数据')
    }

    if (step4Data.sceneJsonUrl) {
      sceneJsonUrl.value = step4Data.sceneJsonUrl
      console.log('[Step4] 恢复场景图JSON URL')
    }

    if (step4Data.viewMode) {
      viewMode.value = step4Data.viewMode
      console.log('[Step4] 恢复视图模式:', viewMode.value)
    }

    if (step4Data.final3DSceneGraph) {
      final3DSceneGraph.value = step4Data.final3DSceneGraph
      console.log('[Step4] 恢复最终3D场景图')
    }

    if (step4Data.cachedSessionId) {
      cachedSessionId.value = step4Data.cachedSessionId
      console.log('[Step4] 恢复会话ID')
    }

    isStateRestored.value = true
    console.log('[Step4] 状态恢复完成')
  } catch (error) {
    console.error('[Step4] 状态恢复失败:', error)
    isStateRestored.value = true
  }
}

// 保存状态函数
const saveState = () => {
  try {
    // 保存当前步骤
    userExperimentStateManager.saveCurrentStep(4)

    // 保存Step4的生成结果
    userExperimentStateManager.saveStep4Data(
      generationResults.value,
      sceneGraphData.value,
      sceneJsonUrl.value,
      viewMode.value,
      final3DSceneGraph.value,
      cachedSessionId.value
    )

    console.log('[Step4] 状态已保存')
  } catch (error) {
    console.error('[Step4] 保存状态失败:', error)
  }
}

// 初始化阶段数据
const initializeStages = () => {
  // 从 localStorage 读取前一步的数据
  try {
    const savedStageObjects = localStorage.getItem('lab_stage_objects')
    const savedSimple = localStorage.getItem('lab_stage_descriptions')

    let newStages = []

    if (savedStageObjects) {
      const stageObjects = JSON.parse(savedStageObjects)
      newStages = stageObjects.map((stage) => ({
        title: stage.title || '自定义阶段',
        hint: stage.hint || '描述细节',
        placeholder: stage.placeholder || '请输入描述...',
        text: stage.text || '',
        isCustom: stage.isCustom || false
      }))
    } else if (savedSimple) {
      const simpleArray = JSON.parse(savedSimple)
      const defaultTitles = ['场景概述', '主要主体', '背景环境', '关键细节']
      newStages = simpleArray.map((text, index) => ({
        title: defaultTitles[index] || `阶段 ${index + 1}`,
        hint: '描述细节',
        placeholder: '请输入描述...',
        text: text || '',
        isCustom: index >= 4
      }))
    } else {
      newStages = [...DEFAULT_STAGES]
    }

    // 強制更新 stages.value
    stages.value = [...newStages]
  } catch (e) {
    console.error('Failed to parse stage data:', e)
    stages.value = [...DEFAULT_STAGES]
  }
}

// 方法
const handleImageUpload = (file) => {
  const reader = new FileReader()
  reader.onload = (e) => {
    uploadedImage.value = e.target.result
  }
  reader.readAsDataURL(file)
  return false // 阻止自动上传
}

const startGeneration = async () => {
  if (isGenerating.value) return

  isGenerating.value = true
  // 初始化每个阶段的结果占位符
  generationResults.value = stages.value.map((_, i) => ({
    stage: i,
    status: 'pending',
    accumulatedText: '',
    triples: [],
    triplesCount: 0,
    error: null,
    sceneGraphData: null // 为缓存场景图数据做准备
  }))
  generationProgress.value = 0
  currentProcessingStage.value = '准备开始生成...'

  try {
    const fixedSessionId = `session_${Date.now()}`
    cachedSessionId.value = fixedSessionId

    let completedTasks = 0

    // 预计算每个阶段的累积文本
    const accumulatedTexts = []
    for (let i = 0; i < stages.value.length; i++) {
      let accumulatedText = ''
      for (let j = 0; j <= i; j++) {
        if (stages.value[j].text.trim()) {
          accumulatedText += (accumulatedText ? '\n\n' : '') + stages.value[j].text
        }
      }
      accumulatedTexts[i] = accumulatedText
    }

    // 创建并行任务
    const tasks = stages.value.map(async (stage, i) => {
      try {
        currentProcessingStage.value = `正在处理阶段 ${i + 1}: ${stage.title}`
        generationResults.value[i].status = 'processing'

        // 使用预计算的累积文本
        const accumulatedText = accumulatedTexts[i]
        generationResults.value[i].accumulatedText = accumulatedText // 记录当前阶段使用的累积文本

        // --- 步骤 1: 生成三元组 ---
        const userId = getCurrentUserId()
        const kgResponse = await axios.post('/api/kg-generate', {
          stageIndex: i,
          accumulatedText: accumulatedText,
          sessionId: fixedSessionId,
          userId: userId,
          useTest: false
        })

        if (kgResponse.data.status !== 'success') {
          throw new Error(kgResponse.data.message || '三元组生成失败')
        }

        let triples = []
        let triplesCount = 0
        if (kgResponse.data.jsonUrl) {
          try {
            const backendBase = 'http://localhost:5050'
            const fullJsonUrl = kgResponse.data.jsonUrl.startsWith('http')
              ? kgResponse.data.jsonUrl
              : `${backendBase}${kgResponse.data.jsonUrl}`
            const jsonResponse = await axios.get(fullJsonUrl)
            triples = jsonResponse.data || []
            triplesCount = triples.length
          } catch (e) {
            console.warn(`[Step4] 阶段 ${i + 1} 加载三元组JSON失败:`, e)
          }
        }

        // 更新三元组结果
        generationResults.value[i] = {
          ...generationResults.value[i],
          status: 'success_triples_only', // 临时状态
          triples,
          triplesCount,
          htmlUrl: kgResponse.data.htmlUrl,
          jsonUrl: kgResponse.data.jsonUrl
        }

        // --- 步骤 1.5: 三元组优化（新增） ---
        let optimizedTriples = triples
        if (triples.length > 0) {
          try {
            console.log(`[Step4] 阶段 ${i + 1} 开始三元组优化...`)
            const optimizePayload = {
              triples: triples,
              imagePath: selectedImagePath.value || uploadedImage.value || '',
              sceneDescription: accumulatedText,
              sessionId: fixedSessionId,
              userId: userId,
              stageIndex: i
            }
            const optimizeResponse = await axios.post('/api/kg-optimize-triples', optimizePayload)

            if (
              optimizeResponse.data.status === 'success' &&
              optimizeResponse.data.optimizedTriples
            ) {
              optimizedTriples = optimizeResponse.data.optimizedTriples
              console.log(
                `[Step4] 阶段 ${i + 1} 三元组优化完成: ${triples.length} -> ${
                  optimizedTriples.length
                }`
              )
            } else {
              console.warn(`[Step4] 阶段 ${i + 1} 三元组优化失败，使用原始三元组`)
            }
          } catch (e) {
            console.warn(`[Step4] 阶段 ${i + 1} 三元组优化异常:`, e)
            // 优化失败时使用原始三元组
          }
        }

        // 更新优化后的三元组结果
        generationResults.value[i] = {
          ...generationResults.value[i],
          status: 'success_triples_only', // 临时状态
          triples: optimizedTriples,
          originalTriples: triples, // 保存原始三元组用于对比
          triplesCount: optimizedTriples.length,
          htmlUrl: kgResponse.data.htmlUrl,
          jsonUrl: kgResponse.data.jsonUrl
        }

        // --- 步骤 2: 立刻生成3D场景图 ---
        if (optimizedTriples.length > 0) {
          try {
            const scenePayload = {
              triples: optimizedTriples, // 使用优化后的三元组
              sceneTitle: stages.value[0].text || '场景',
              sessionId: fixedSessionId,
              userId: userId,
              stageIndex: i
            }
            const sceneResponse = await axios.post('/api/kg-scene-graph', scenePayload)
            if (sceneResponse.data && sceneResponse.data.graphData) {
              // 将场景图数据直接缓存到当前阶段的结果中
              generationResults.value[i].sceneGraphData = sceneResponse.data.graphData
              console.log(`[Step4] 阶段 ${i + 1} 的3D场景图已预先生成并缓存。`)
            }
          } catch (sceneError) {
            console.error(`[Step4] 阶段 ${i + 1} 的3D场景图预生成失败:`, sceneError)
            // 场景图生成失败不阻塞整体流程，保留后续手动生成的机会
          }
        }

        generationResults.value[i].status = 'success'
      } catch (error) {
        console.error(`Stage ${i + 1} generation failed:`, error)
        const errorMessage = error.message || '未知错误'
        generationResults.value[i].status = 'error'
        generationResults.value[i].error = errorMessage
      } finally {
        // 更新总体进度
        completedTasks++
        generationProgress.value = (completedTasks / stages.value.length) * 100
        currentProcessingStage.value = `已完成 ${completedTasks} / ${stages.value.length} 个阶段...`
      }
    })

    // 等待所有并行任务完成
    await Promise.all(tasks)

    currentProcessingStage.value = '所有阶段生成完成'
    ElMessage.success('所有阶段知识图谱及场景图预生成完成！')
  } catch (error) {
    console.error('Generation process failed:', error)
    ElMessage.error('生成过程中发生严重错误：' + error.message)
    currentProcessingStage.value = '生成失败'
  } finally {
    isGenerating.value = false
  }
}

const show2D = (stageIndex) => {
  const result = generationResults.value[stageIndex]
  if (result && result.htmlUrl) {
    // 修复：使用完整的后端URL
    const backendBase = 'http://localhost:5050'
    const fullHtmlUrl = result.htmlUrl.startsWith('http')
      ? result.htmlUrl
      : `${backendBase}${result.htmlUrl}`

    console.log(`[Step4] 显示2D场景图: ${fullHtmlUrl}`)
    currentVisualization.value = {
      stage: stageIndex,
      url: fullHtmlUrl
    }
    viewMode.value = '2d'
    sceneGraphData.value = null
  }
}

const show3D = async (stageIndex) => {
  const result = generationResults.value[stageIndex]

  // 1. 优先使用已缓存的场景图数据
  if (result && result.sceneGraphData) {
    console.log(`[Step4] 直接使用阶段 ${stageIndex + 1} 已缓存的3D场景图数据`)
    sceneGraphData.value = result.sceneGraphData
    currentVisualization.value = null
    viewMode.value = '3d'

    // 如果是最后一个阶段，更新final3DSceneGraph
    if (stageIndex === generationResults.value.length - 1) {
      final3DSceneGraph.value = result.sceneGraphData
      console.log(`[Step4] 更新final3DSceneGraph为阶段 ${stageIndex + 1} 的数据`)
    }
    return
  }

  // 2. 如果没有缓存，再发起实时请求
  console.log(`[Step4] 阶段 ${stageIndex + 1} 无缓存，开始实时生成3D场景图...`, result)

  try {
    const userId = getCurrentUserId()
    const payload =
      result.triples && result.triples.length
        ? {
            triples: result.triples,
            sceneTitle: stages.value[0].text || '场景',
            sessionId: cachedSessionId.value,
            userId: userId,
            stageIndex
          }
        : {
            jsonUrl: result.jsonUrl,
            sceneTitle: stages.value[0].text || '场景',
            sessionId: cachedSessionId.value,
            userId: userId,
            stageIndex
          }

    console.log(`[Step4] 发送场景图请求:`, payload)
    const { data } = await axios.post('/api/kg-scene-graph', payload)

    if (data && data.graphData) {
      sceneGraphData.value = data.graphData
      sceneJsonUrl.value = data.sceneJsonUrl || ''
      currentVisualization.value = null
      viewMode.value = '3d'

      // 保存為當前阶段的3D場景圖數據
      if (result) {
        result.sceneGraphData = data.graphData
      }

      // 如果是最后一个阶段，更新final3DSceneGraph
      if (stageIndex === generationResults.value.length - 1) {
        final3DSceneGraph.value = data.graphData
        console.log(`[Step4] 更新final3DSceneGraph为阶段 ${stageIndex + 1} 的数据`)
      }
      console.log(`[Step4] 阶段 ${stageIndex + 1} 3D场景图生成成功:`, data.graphData)
    } else {
      throw new Error('后端未返回有效的场景图数据')
    }
  } catch (e) {
    console.error('3D 场景图生成失败:', e)
    // 前端保底：若后端不可用，直接用简单规则从三元组构建 3D 数据
    try {
      if (result.triples && result.triples.length) {
        const sceneTitle = stages.value[0].text || '场景'
        const fallbackData = buildSceneGraphFromTriples(result.triples, sceneTitle)
        sceneGraphData.value = fallbackData
        sceneJsonUrl.value = ''
        currentVisualization.value = null
        viewMode.value = '3d'

        // 保存為當前阶段的3D場景圖數據
        if (result) {
          result.sceneGraphData = fallbackData
        }

        // 如果是最后一个阶段，更新final3DSceneGraph
        if (stageIndex === generationResults.value.length - 1) {
          final3DSceneGraph.value = fallbackData
          console.log(`[Step4] 更新final3DSceneGraph为阶段 ${stageIndex + 1} 的保底数据`)
        }
        ElMessage.warning('后端 3D 转换不可用，已使用本地保底转换')
        console.log(`[Step4] 使用本地保底转换成功:`, fallbackData)
        return
      }
    } catch (err) {
      console.error('本地保底转换失败:', err)
    }
    ElMessage.error('3D 场景图生成失败')
  }
}

const closeVisualization = () => {
  currentVisualization.value = null
  sceneGraphData.value = null
  sceneJsonUrl.value = ''
  viewMode.value = null
}

const downloadSceneJson = () => {
  if (sceneJsonUrl.value) {
    window.open(sceneJsonUrl.value, '_blank')
  }
}

// --- 前端本地保底转换：将三元组构建为简单的 3D 场景图 ---
function buildSceneGraphFromTriples(triples, sceneTitle) {
  const sceneId = sceneTitle || '场景'
  const nodes = [{ id: sceneId, type: 'Scene', level: 1 }]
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
    { k: 'inside', rel: 'inside', text: '内部' }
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
      nodes.push({ id: s, type: 'Object', level: 3 })
      nodeSet.add(s)
      edges.push({ source: sceneId, target: s, relationship: 'contains', relationshipText: '包含' })
    }

    if (o && !nodeSet.has(o)) {
      nodes.push({ id: o, type: 'Object', level: 3 })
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

const downloadData = (stageIndex) => {
  const result = generationResults.value[stageIndex]
  if (result && result.jsonUrl) {
    window.open(result.jsonUrl, '_blank')
  }
}

const formatProgress = (percentage) => {
  return `${Math.round(percentage)}%`
}

// 切换三元组对比显示
const toggleTripleComparison = (index) => {
  showOriginalTriples.value[index] = !showOriginalTriples.value[index]
}

// 添加和删除阶段
const addStage = () => {
  const newIndex = stages.value.length + 1
  stages.value.push({
    title: `阶段 ${newIndex}`,
    hint: '自定义描述',
    placeholder: `请输入阶段 ${newIndex} 的描述...`,
    text: '',
    isCustom: true
  })
}

const removeStage = (index) => {
  if (stages.value.length <= 1) return
  stages.value.splice(index, 1)
}

// 從上一步的本地存儲讀取選中圖片
function loadSelectedImageFromPrevStep() {
  try {
    console.log('[Step4] 开始加载选中的图片...')
    const saved = localStorage.getItem('lab_selected_image_path')
    if (saved) {
      selectedImagePath.value = saved
      console.log('[Step4] 读取图片路径:', saved)
    }
  } catch (e) {
    console.error('[Step4] 加载图片失败:', e)
  }
}

// 定義事件處理函數，以便在卸載時正確移除
let handleStateRestore = null
let handleStateClear = null

onMounted(() => {
  console.log('[Step4] 組件已掛載，等待狀態恢復事件...')

  // 監聽狀態恢復事件
  handleStateRestore = () => {
    console.log('[Step4] 收到狀態恢復事件，開始恢復狀態...')
    // 初始化数据
    loadSelectedImageFromPrevStep()
    initializeStages()
    // 恢復 Step4 的特定狀態
    restoreStep4State()
  }

  // 監聽狀態清除事件
  handleStateClear = () => {
    console.log('[Step4] 收到狀態清除事件，重置狀態...')
    // 重置狀態
    selectedImagePath.value = ''
    stages.value = []
    generationResults.value = []
    sceneGraphData.value = null
    sceneJsonUrl.value = ''
    viewMode.value = '2d'
    final3DSceneGraph.value = null
    cachedSessionId.value = null
  }

  // 添加事件監聽器
  window.addEventListener('experiment_state_restore', handleStateRestore)
  window.addEventListener('experiment_state_clear', handleStateClear)

  // 監聽圖片選擇事件
  try {
    window.addEventListener('lab_selected_image_updated', loadSelectedImageFromPrevStep)
  } catch {}

  // 監聽階段描述更新事件
  try {
    window.addEventListener('lab_stage_descriptions_updated', initializeStages)
  } catch {}

  // 定時檢查圖片更新
  try {
    if (syncTimerId) clearInterval(syncTimerId)
    syncTimerId = setInterval(() => {
      const currentSaved = localStorage.getItem('lab_selected_image_path')
      if (currentSaved && currentSaved !== selectedImagePath.value) {
        loadSelectedImageFromPrevStep()
      }
    }, 1000)
  } catch {}

  // 直接初始化並恢復狀態
  setTimeout(() => {
    console.log('[Step4] 開始初始化並恢復狀態...')
    loadSelectedImageFromPrevStep()
    initializeStages()
    restoreStep4State()
  }, 100)
})

onBeforeUnmount(() => {
  try {
    window.removeEventListener('lab_selected_image_updated', loadSelectedImageFromPrevStep)
    window.removeEventListener('lab_stage_descriptions_updated', initializeStages)
    if (handleStateRestore) {
      window.removeEventListener('experiment_state_restore', handleStateRestore)
    }
    if (handleStateClear) {
      window.removeEventListener('experiment_state_clear', handleStateClear)
    }
    console.log('[Step4] 事件監聽器已清理')
  } catch (error) {
    console.error('[Step4] 清理事件監聽器失敗:', error)
  }
  try {
    if (syncTimerId) {
      clearInterval(syncTimerId)
      syncTimerId = null
    }
  } catch {}
})

// 添加 watch 逻辑
watch(
  generationResults,
  (newResults) => {
    if (isStateRestored.value && newResults && newResults.length > 0) {
      console.log('[Step4] 生成结果变化，自动保存状态')
      saveState()
    }
  },
  { deep: true }
)

watch(
  sceneGraphData,
  (newData) => {
    if (isStateRestored.value && newData) {
      console.log('[Step4] 场景图数据变化，自动保存状态')
      saveState()
    }
  },
  { deep: true }
)

watch(
  final3DSceneGraph,
  (newData) => {
    if (isStateRestored.value && newData) {
      console.log('[Step4] 最终3D场景图变化，自动保存状态')
      saveState()
    }
  },
  { deep: true }
)

// 移除重複的 onMounted，已在上面定義
</script>

<style scoped>
.staged-kg-view {
  padding: 20px;
  background-color: var(--el-bg-color-page);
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

.staged-kg-container {
  margin-top: 20px;
}

.external-image-section {
  margin-bottom: 20px;
}

.external-image-section .image-preview {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 20px;
  border: 2px solid var(--el-color-primary);
  border-radius: 8px;
  background-color: var(--el-fill-color-light);
}

.external-image-section .external-image {
  max-width: 100%;
  max-height: 200px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  margin-bottom: 10px;
}

.external-image-section .image-info {
  color: var(--el-color-primary);
  font-size: 14px;
  font-weight: 500;
}

.upload-section {
  margin-bottom: 20px;
}

.upload-section .image-uploader .upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 200px;
  border: 2px dashed var(--el-border-color);
  border-radius: 8px;
  background-color: var(--el-fill-color-light);
}

.upload-section .upload-icon {
  font-size: 48px;
  color: var(--el-text-color-secondary);
  margin-bottom: 10px;
}

.upload-section .upload-text {
  color: var(--el-text-color-regular);
}

.upload-section .uploaded-image {
  max-width: 100%;
  max-height: 200px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.main-content {
  display: flex;
  gap: 20px;
  min-height: 600px;
}

.left-panel {
  flex: 1;
}

.stage-inputs {
  background: var(--el-bg-color);
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
}

.stage-inputs h3 {
  margin-top: 0;
  margin-bottom: 20px;
  color: var(--el-text-color-primary);
}

.stage-input-group {
  margin-bottom: 20px;
}

.stage-header {
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.stage-title {
  margin: 0;
  color: var(--el-text-color-primary);
  font-size: 16px;
  font-weight: 700;
}

.stage-title-input {
  width: 200px;
  font-weight: 500;
}

.stage-hint {
  color: var(--el-text-color-secondary);
  font-size: 12px;
}

.stage-textarea {
  width: 100%;
}

.stage-actions {
  display: flex;
  gap: 8px;
  margin-top: 12px;
  justify-content: flex-start;
  align-items: center;
}

.generate-btn-container {
  margin-top: 20px;
  margin-bottom: 10px;
  display: flex;
  justify-content: center;
}

.generate-btn {
  width: 160px;
  height: 42px;
  font-size: 18px;
  font-weight: 600;
  border-radius: 8px;
  background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
  border: none;
  box-shadow: 0 4px 12px rgba(24, 144, 255, 0.3);
  transition: all 0.3s ease;
}

.generate-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(24, 144, 255, 0.4);
}

.generate-btn:disabled {
  background: #f5f5f5;
  color: #aaa;
  border: 1px solid #d9d9d9;
  box-shadow: none;
  transform: none;
}

.results-section {
  background: var(--el-bg-color);
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.results-section h3 {
  margin-top: 0;
  margin-bottom: 20px;
  color: var(--el-text-color-primary);
}

.stage-result {
  border: 1px solid var(--el-border-color);
  border-radius: 6px;
  margin-bottom: 15px;
  overflow: hidden;
}

.result-header {
  background: var(--el-fill-color-light);
  padding: 12px 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.result-header h4 {
  margin: 0;
  font-size: 14px;
  color: var(--el-text-color-primary);
}

.result-content {
  padding: 16px;
}

.accumulated-text {
  margin-bottom: 15px;
}

.accumulated-text p {
  margin: 5px 0 0 0;
  padding: 10px;
  background: var(--el-fill-color-lighter);
  border-radius: 4px;
  font-size: 13px;
  line-height: 1.5;
}

.triples-section {
  margin-bottom: 15px;
}

.triples-list {
  margin-top: 8px;
  max-height: 200px;
  overflow-y: auto;
}

.triple-item {
  display: flex;
  align-items: center;
  padding: 6px 0;
  border-bottom: 1px solid var(--el-border-color-lighter);
  font-size: 12px;
}

.triple-item:last-child {
  border-bottom: none;
}

.triple-item .subject {
  flex: 1;
  color: var(--el-color-primary);
  font-weight: 500;
}

.triple-item .predicate {
  flex: 1;
  color: var(--el-color-success);
  text-align: center;
  margin: 0 10px;
  font-style: italic;
}

.triple-item .object {
  flex: 1;
  color: var(--el-color-warning);
  text-align: right;
}

.no-triples {
  color: var(--el-text-color-secondary);
  font-style: italic;
  margin: 8px 0 0 0;
}

.loading-triples {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--el-text-color-secondary);
  margin: 8px 0 0 0;
}

.optimization-info {
  margin: 5px 0;
}

.optimized-triple {
  background-color: #f0f9ff;
  border-left: 3px solid #1890ff;
}

.new-tag {
  margin-left: 8px;
}

.compare-section {
  margin-top: 10px;
  text-align: right;
}

.original-triples {
  margin-top: 15px;
  padding: 10px;
  background-color: #fafafa;
  border-radius: 4px;
  border: 1px dashed #d9d9d9;
}

.original-triples h5 {
  margin: 0 0 10px 0;
  color: var(--el-text-color-secondary);
  font-size: 13px;
}

.original-triple {
  opacity: 0.7;
  background-color: #f5f5f5;
}

.error-section {
  margin-bottom: 15px;
}

.visualization-section {
  display: flex;
  justify-content: flex-end;
}

.viz-buttons-container {
  display: flex;
  gap: 10px;
  align-items: center;
}

.viz-btn-3d {
  width: 140px;
  height: 36px;
  font-size: 14px;
  font-weight: 500;
  border-radius: 6px;
  background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
  border: none;
  box-shadow: 0 2px 8px rgba(24, 144, 255, 0.3);
  transition: all 0.3s ease;
}

.viz-btn-3d:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(24, 144, 255, 0.4);
}

.viz-btn-3d:disabled {
  background: #f5f5f5;
  color: #aaa;
  border: 1px solid #d9d9d9;
  box-shadow: none;
  transform: none;
}

.viz-btn-download {
  height: 36px;
  font-size: 12px;
  border-radius: 6px;
}

.right-panel {
  flex: 1;
}

.visualization-container {
  background: var(--el-bg-color);
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  height: 100%;
  display: flex;
  flex-direction: column;
}

.viz-header {
  padding: 16px 20px;
  border-bottom: 1px solid var(--el-border-color);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.viz-header h3 {
  margin: 0;
  color: var(--el-text-color-primary);
  font-size: 16px;
}

.visualization-iframe {
  flex: 1;
  width: 100%;
  border-radius: 0 0 8px 8px;
}

.visualization-placeholder {
  background: var(--el-bg-color);
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: var(--el-text-color-secondary);
}

.placeholder-icon {
  font-size: 64px;
  margin-bottom: 16px;
}

.progress-section {
  margin-top: 20px;
  padding: 20px;
  background: var(--el-bg-color);
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.progress-text {
  text-align: center;
  margin-top: 10px;
  color: var(--el-text-color-regular);
}

.next-step-action {
  display: flex;
  justify-content: flex-end;
  margin-top: 24px;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
}

.next-btn {
  height: 48px;
  font-size: 16px;
  font-weight: 500;
  border-radius: 8px;
  padding: 0 20px;
  display: flex;
  align-items: center;
  transition: all 0.3s ease;
  background: linear-gradient(135deg, #52c41a 0%, #389e0d 100%);
}

.next-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.next-btn:disabled {
  background: #f5f5f5;
  color: rgba(0, 0, 0, 0.25);
  border-color: #d9d9d9;
  box-shadow: none;
  transform: none;
}

/* Element Plus 样式覆盖 */
.staged-kg-view :deep(.el-alert) {
  border-radius: 8px;
}

.staged-kg-view :deep(.el-button) {
  border-radius: 6px;
}

/* Ant Design 样式覆盖 */
.staged-kg-view :deep(.ant-alert-message) {
  font-size: 16px;
  font-weight: 600;
  color: #262626;
}

.staged-kg-view :deep(.ant-alert-description) {
  font-size: 14px;
  color: #595959;
  margin-top: 4px;
}
</style>
