<template>
  <div>
    <div class="step-header">
      <experiment-outlined class="step-icon" />
      <a-typography-title :level="3" class="step-title"> 步骤 1: 图像表达 </a-typography-title>
    </div>

    <a-alert
      type="info"
      show-icon
      class="step-info"
      message="实验指引"
      description="提示: 请点击数据集选择某张图片，或点击“上传图像”上传一张本地图片进行实验。 根据图像类别特征，对图像进行结构化表达，为后续实验做准备！"
    />

    <div class="step3-image-select-row">
      <!-- 類別導航欄 -->
      <div class="category-nav-scroll">
        <div
          v-for="cat in categories"
          :key="cat.key"
          class="category-nav-item"
          :class="{ active: activeCategory === cat.key }"
          @click="openImageSelector(cat.key)"
        >
          <img :src="cat.icon" :alt="cat.label" class="cat-icon" />
          <span class="cat-label">{{ cat.label }}</span>
        </div>
        <!-- 上傳圖片按鈕 -->
        <div class="upload-nav-item">
          <a-upload
            :show-upload-list="false"
            :before-upload="handleUpload"
            accept="image/*"
            :custom-request="() => {}"
          >
            <a-button type="primary" class="upload-nav-btn">
              <upload-outlined />
              上传图像
            </a-button>
          </a-upload>
        </div>
      </div>
      <div class="main-content-row">
        <!-- 左側：圖片選擇與預覽 -->
        <div class="image-select-col">
          <!-- <div class="image-selector-area">
            <div class="selector-placeholder">
              <a-button
                type="dashed"
                size="large"
                class="select-image-btn"
                @click="openImageSelector(activeCategory)"
              >
                <picture-outlined />
                点击选择实验图片
              </a-button>
              <div class="selected-category-info">
                <span class="category-label">当前类别：{{ getCategoryLabel(activeCategory) }}</span>
              </div>
            </div>
          </div> -->
          <div class="preview-area">
            <a-card :bordered="false" class="preview-card">
              <template #title>
                <div class="preview-card-title">
                  <experiment-outlined />
                  <span>实验图片</span>
                </div>
              </template>
              <div class="preview-content">
                <div v-if="selectedImage" class="image-container">
                  <div class="image-frame">
                    <div class="frame-corner frame-corner-tl"></div>
                    <div class="frame-corner frame-corner-tr"></div>
                    <div class="frame-corner frame-corner-bl"></div>
                    <div class="frame-corner frame-corner-br"></div>
                    <a-image
                      :src="selectedImage.path"
                      :alt="selectedImage.description"
                      class="preview-img"
                    />
                  </div>
                  <div class="image-info">
                    <div class="image-name">{{ selectedImage.description }}</div>
                    <div class="image-category">
                      <tag-outlined />
                      <span>{{ getCategoryLabel(activeCategory) }}</span>
                    </div>
                    <!-- 标准答案指示器 -->
                    <div class="standard-indicator" v-if="selectedImage">
                      <check-circle-outlined
                        v-if="hasStandardSceneGraph(selectedImage.path)"
                        class="has-standard"
                      />
                      <exclamation-circle-outlined v-else class="no-standard" />
                      <span class="indicator-text">
                        {{
                          hasStandardSceneGraph(selectedImage.path) ? '有标准答案' : '无标准答案'
                        }}
                      </span>
                    </div>
                  </div>
                </div>
                <a-empty v-else description="请先选择实验图片" class="empty-placeholder">
                  <template #image>
                    <picture-outlined class="empty-icon" />
                  </template>
                </a-empty>
              </div>
            </a-card>
          </div>
        </div>
        <!-- 右側：輸入提示詞與操作 -->
        <div class="prompt-col">
          <a-form layout="vertical" class="prompt-form">
            <a-form-item class="form-label">
              <template #label>
                <div class="multi-prompt-header">
                  <span>输入多阶段描述：</span>
                  <!-- <a-button
                    type="dashed"
                    size="small"
                    @click="addPromptInput"
                    class="add-input-btn"
                  >
                    <plus-outlined />
                    添加输入框
                  </a-button> -->
                </div>
              </template>

              <!-- 多个输入框 -->
              <div class="multi-prompt-container">
                <div v-for="input in promptInputs" :key="input.id" class="prompt-input-item">
                  <div class="input-header">
                    <span class="input-label">{{ input.description }}</span>
                    <!-- <a-button
                      v-if="promptInputs.length > 1"
                      type="text"
                      size="small"
                      danger
                      @click="removePromptInput(input.id)"
                      class="remove-input-btn"
                    >
                      <delete-outlined />
                    </a-button> -->
                  </div>

                  <a-input-search
                    :value="input.value"
                    @change="(e) => (input.value = e.target.value)"
                    @input="(e) => (input.value = e.target.value)"
                    :placeholder="`请输入${input.title}的描述`"
                    :enter-button="input.title"
                    size="large"
                    class="prompt-input-search"
                    @search="() => {}"
                  >
                    <template #enterButton>
                      <a-button type="primary" class="generate-btn">
                        <robot-outlined />
                        {{ input.title }}
                      </a-button>
                    </template>
                  </a-input-search>
                </div>
              </div>

              <!-- 示例提示詞選項 - 暫時註釋掉 -->
              <!-- <div class="example-prompts">
                <div class="example-title">
                  <file-text-outlined />
                  <span>典型示例</span>
                </div>
                <div class="example-list">
                  <div class="example-item" @click.stop="testClick">
                    <bulb-outlined />
                    <span>測試按鈕</span>
                  </div>
                  <div class="example-item" @click.stop="showExampleLayout">
                    <bulb-outlined />
                    <span>示例一：室内场景</span>
                  </div>
                  <div class="example-item" @click.stop="showSceneGraph">
                    <bulb-outlined />
                    <span>案例一：场景图</span>
                  </div>
                </div>
              </div> -->
            </a-form-item>
            <a-space class="mt-6 action-buttons" size="large">
              <!-- <a-button
                v-if="localImageDescription && !internalIsLoading"
                type="primary"
                size="large"
                @click="renderSceneGraph"
                class="render-btn"
              >
                <experiment-outlined />
                场景图可视化
              </a-button> -->
              <a-button
                type="primary"
                size="large"
                @click="goToNextStep"
                :disabled="!selectedImage"
                class="next-btn"
              >
                <arrow-right-outlined />
                进入步骤 2：场景图生成
              </a-button>
            </a-space>
          </a-form>
          <!-- <a-collapse
            v-if="localImageDescription || internalIsLoading || apiError"
            class="mt-6 result-collapse"
            :bordered="false"
            expand-icon-position="start"
            :default-active-key="['1']"
          >
            <a-collapse-panel key="1" header="视觉表达结果">
              <template #header>
                <div class="collapse-header">
                  <file-text-outlined />
                  视觉表达结果
                </div>
              </template>
              <a-spin
                :spinning="internalIsLoading"
                :delay="100"
                tip="AI正在将图像转为结构化知识，这可能需要几秒钟..."
              >
                <div
                  v-if="!internalIsLoading"
                  class="description-result markdown-content scrollable-result"
                  v-html="renderedMarkdown"
                ></div>
              </a-spin>
            </a-collapse-panel>
          </a-collapse>
          <div class="guidance-actions" v-if="localImageDescription && !internalIsLoading">
            <a-button type="primary" @click="handleGetSuggestion"> 下一步骤 </a-button>
          </div> -->
        </div>
      </div>
    </div>

    <!-- 圖片選擇彈出框 -->
    <a-modal
      :open="imageSelectorVisible"
      @update:open="(val) => (imageSelectorVisible = val)"
      :title="`选择${getCategoryLabel(selectedCategory)}图片`"
      width="800px"
      :footer="null"
      class="image-selector-modal"
      :mask-closable="true"
    >
      <div class="image-selector-content">
        <div class="category-info">
          <div class="category-icon">
            <img
              :src="getCategoryIcon(selectedCategory)"
              :alt="getCategoryLabel(selectedCategory)"
            />
          </div>
          <div class="category-description">
            <h3>{{ getCategoryLabel(selectedCategory) }}</h3>
            <p>请从下方选择一张实验图片，或使用顶部导航栏切换其他类别</p>
          </div>
        </div>

        <a-carousel arrows :dots="true" class="image-carousel" autoplay>
          <template #prevArrow>
            <div class="carousel-arrow carousel-arrow-prev">
              <left-outlined />
            </div>
          </template>
          <template #nextArrow>
            <div class="carousel-arrow carousel-arrow-next">
              <right-outlined />
            </div>
          </template>

          <div class="carousel-slide">
            <div class="carousel-grid">
              <div
                v-for="img in categoryImages[selectedCategory]"
                :key="img.path"
                class="carousel-img-wrapper"
                :class="{
                  selected: selectedImage?.path === img.path,
                  hovering: hoveringImage === img.path
                }"
                @click="selectImageFromModal(img)"
                @mouseenter="startImageHover(img.path)"
                @mouseleave="endImageHover()"
              >
                <div class="img-card">
                  <div class="img-preview">
                    <img :src="img.path" :alt="img.description" />
                    <div class="select-overlay">
                      <check-circle-outlined />
                    </div>
                    <div class="hover-overlay">
                      <zoom-in-outlined />
                    </div>
                  </div>
                  <div class="img-desc">{{ img.description }}</div>
                </div>
              </div>
            </div>
          </div>
        </a-carousel>
      </div>
    </a-modal>

    <!-- 示例布局弹窗 - 暫時註釋掉 -->
    <!-- <a-modal
      :open="exampleLayoutVisible"
      @update:open="(val) => (exampleLayoutVisible = val)"
      title="多阶段图像描述示例"
      width="1600px"
      :footer="null"
      class="example-layout-modal"
      :bodyStyle="{ height: '500px', overflow: 'auto' }"
    >
      <div class="example-layout-content">
        <div class="example-case-selector">
          <div class="selector-label">选择案例：</div>
          <a-radio-group v-model="selectedCase" button-style="solid">
            <a-radio-button value="case1">案例一: 室内场景</a-radio-button>
          </a-radio-group>
        </div>

        <div style="background-color: #f5f5f5; padding: 20px; border-radius: 8px; margin: 20px 0">
          <a-row :gutter="24">
            <a-col :span="6">
              <a-card
                title="源图片"
                :bordered="false"
                class="example-card source-image-card"
                :bodyStyle="{ padding: '16px', textAlign: 'center' }"
              >
                <img
                  :src="currentCaseData.imageSrc"
                  alt="示例图片"
                  class="example-card-image-small"
                />
                <div class="card-description">原始输入图像，用于多阶段描述生成</div>
              </a-card>
            </a-col>

            <a-col :span="18">
              <a-card
                title="多阶段描述与场景图结果"
                :bordered="false"
                class="example-card merged-content-card"
                :bodyStyle="{ padding: '16px' }"
              >
                <div class="mini-cards-container">
                  <div class="mini-cards-row">
                    <div class="mini-card-wrapper">
                      <div class="mini-card enhanced">
                        <div class="mini-card-header">
                          <span class="mini-card-title">场景概述</span>
                          <a-button
                            type="link"
                            size="small"
                            @click="copyPromptTemplate"
                            class="mini-action-btn"
                          >
                            <copy-outlined />
                          </a-button>
                        </div>
                        <div class="mini-card-content">
                          <div class="mini-text">
                            {{
                              currentCaseData.stages.stage1.description ||
                              currentCaseData.promptTemplate
                            }}
                          </div>
                        </div>
                        <div class="mini-card-footer">
                          <a-button
                            type="primary"
                            size="small"
                            @click="renderMiniCard('stage1')"
                            class="render-btn"
                          >
                            <robot-outlined />
                            一键渲染
                          </a-button>
                        </div>
                      </div>
                    </div>

                    <div class="flow-arrow">
                      <arrow-right-outlined />
                    </div>

                    <div class="mini-card-wrapper">
                      <div class="mini-card enhanced">
                        <div class="mini-card-header">
                          <span class="mini-card-title">主要主体</span>
                          <a-button
                            type="link"
                            size="small"
                            @click="copyJsonResult"
                            class="mini-action-btn"
                          >
                            <copy-outlined />
                          </a-button>
                        </div>
                        <div class="mini-card-content">
                          <div class="mini-text">
                            {{ currentCaseData.stages.stage2.description }}
                          </div>
                        </div>
                        <div class="mini-card-footer">
                          <a-button
                            type="primary"
                            size="small"
                            @click="renderMiniCard('stage2')"
                            class="render-btn"
                          >
                            <robot-outlined />
                            一键渲染
                          </a-button>
                        </div>
                      </div>
                    </div>
                  </div>

                  <div class="flow-arrow-down-container">
                    <div class="flow-arrow-down">
                      <arrow-right-outlined style="transform: rotate(90deg)" />
                    </div>
                  </div>

                  <div class="mini-cards-row">
                    <div class="mini-card-wrapper">
                      <div class="mini-card enhanced">
                        <div class="mini-card-header">
                          <span class="mini-card-title">关键细节</span>
                          <a-button
                            type="link"
                            size="small"
                            @click="copyStructuredOutput"
                            class="mini-action-btn"
                          >
                            <copy-outlined />
                          </a-button>
                        </div>
                        <div class="mini-card-content">
                          <div class="mini-text">
                            {{ currentCaseData.stages.stage4.description }}
                          </div>
                        </div>
                        <div class="mini-card-footer">
                          <a-button
                            type="primary"
                            size="small"
                            @click="renderMiniCard('stage4')"
                            class="render-btn"
                          >
                            <robot-outlined />
                            一键渲染
                          </a-button>
                        </div>
                      </div>
                    </div>

                    <div class="flow-arrow">
                      <arrow-right-outlined style="transform: rotate(180deg)" />
                    </div>

                    <div class="mini-card-wrapper">
                      <div class="mini-card enhanced">
                        <div class="mini-card-header">
                          <span class="mini-card-title">背景环境</span>
                          <a-button
                            type="link"
                            size="small"
                            @click="copyCustomContent"
                            class="mini-action-btn"
                          >
                            <copy-outlined />
                          </a-button>
                        </div>
                        <div class="mini-card-content">
                          <div class="mini-text">
                            {{ currentCaseData.stages.stage3.description }}
                          </div>
                        </div>
                        <div class="mini-card-footer">
                          <a-button
                            type="primary"
                            size="small"
                            @click="renderMiniCard('stage3')"
                            class="render-btn"
                          >
                            <robot-outlined />
                            一键渲染
                          </a-button>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </a-card>
            </a-col>
          </a-row>
        </div>

        <div class="example-actions">
          <a-button size="large" @click="exampleLayoutVisible = false"> 关闭 </a-button>
        </div>
      </div>
    </a-modal> -->

    <!-- 自定义组件弹窗 -->
    <a-modal
      :open="customComponentVisible"
      @update:open="(val) => (customComponentVisible = val)"
      title="自定义组件示例"
      width="900px"
      :footer="null"
      class="custom-component-modal"
    >
      <div class="custom-component-content">
        <!-- 这里可以放置自定义组件 -->
        <div class="placeholder-component">
          <div class="placeholder-header">
            <experiment-outlined />
            <span>自定义组件 (待实现)</span>
          </div>
          <div class="placeholder-body">
            <p>这里将渲染您的自定义组件，目前组件待定。</p>
            <p>您可以在这里实现任何需要的功能，例如：</p>
            <ul>
              <li>图像处理工具</li>
              <li>交互式表单</li>
              <li>数据可视化</li>
              <li>其他自定义功能</li>
            </ul>
          </div>
        </div>

        <div class="custom-actions">
          <a-button type="primary" @click="applyCustomTemplate"> 应用此模板 </a-button>
          <a-button @click="customComponentVisible = false"> 关闭 </a-button>
        </div>
      </div>
    </a-modal>

    <!-- 場景圖可視化彈出框 - 暫時註釋掉 -->
    <!-- <a-modal
      :open="showGraphVisualization"
      @update:open="handleSceneGraphClose"
      title="场景图可视化"
      width="1200px"
      :footer="null"
      class="scene-graph-modal"
      :destroyOnClose="true"
    >
      <div class="scene-graph-content">
        <ThreeDPyramidGraph :graph-data="sceneGraphData" />
      </div>
    </a-modal> -->

    <!-- 实验指引弹窗 -->
    <a-modal
      :open="guidanceModalVisible"
      @update:open="(val) => (guidanceModalVisible = val)"
      title="实验指引"
      width="700px"
      class="guidance-modal"
    >
      <div v-if="guidanceLoading" style="text-align: center; padding: 40px">
        <a-spin tip="正在获取指引..." />
      </div>
      <div v-else class="guidance-modal-content markdown-content" v-html="renderedGuidance"></div>
      <template #footer>
        <a-button key="back" type="primary" @click="guidanceModalVisible = false"
          >层次场景图分析</a-button
        >
        <a-button key="next" type="primary" @click="goToNextStep">下一步</a-button>
      </template>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick, onMounted, onBeforeUnmount, reactive } from 'vue'
import {
  UploadOutlined,
  LeftOutlined,
  RightOutlined,
  RobotOutlined,
  ArrowRightOutlined,
  FileTextOutlined,
  PictureOutlined,
  ExperimentOutlined,
  TagOutlined,
  CheckCircleOutlined,
  ZoomInOutlined,
  BulbOutlined,
  CopyOutlined,
  CloseOutlined,
  PlusOutlined,
  DeleteOutlined,
  DatabaseOutlined,
  ExclamationCircleOutlined
} from '@ant-design/icons-vue'
import MarkdownIt from 'markdown-it'
import ThreeDPyramidGraph from '@/components/Three/ThreeDPyramidGraph.vue'
import { analyzeShortcomingsStream } from '@/apis/visual_api'
import userExperimentStateManager from '@/utils/userExperimentStateManager'
import {
  getStandardSceneGraphByImageInfo,
  hasStandardSceneGraph
} from '@/data/imageSceneGraphMapping.js'
import { debugImageMapping } from '@/utils/debugImageMapping.js'
import { standardSceneGraphs } from '@/data/standardSceneGraphs.js'
import { ElMessage } from 'element-plus'

// 導入圖標圖片
import educationIcon from '@/assets/icons/教育.png'
import dailyIcon from '@/assets/icons/日常.png'
import biologyIcon from '@/assets/icons/生物.png'
import geographyIcon from '@/assets/icons/地理.png'

// 類別定義（使用圖片路徑替代圖標組件）
const categories = [
  { key: '日常', label: '数据集', icon: dailyIcon }
  // { key: '教育', label: '数据集2', icon: educationIcon },

  // { key: '生物', label: '数据集3', icon: biologyIcon },
  // { key: '地理', label: '数据集4', icon: geographyIcon }
]
const activeCategory = ref(categories[0].key)

// 圖片選擇器相關狀態
const imageSelectorVisible = ref(false)
const selectedCategory = ref('')

// 自動獲取所有圖片並分類
const imageModules = import.meta.glob('@/assets/experiment_pics/*/*.{jpg,png,jpeg,gif,webp}', {
  eager: true,
  import: 'default'
})
const categoryImages = {}
for (const path in imageModules) {
  const match = path.match(/experiment_pics\/([^/]+)\/([^/]+)$/)
  if (match) {
    const cat = match[1]
    if (!categoryImages[cat]) categoryImages[cat] = []
    categoryImages[cat].push({
      path: imageModules[path],
      description: match[2]
    })
  }
}
const selectedImage = ref(categoryImages[activeCategory.value]?.[0] || null)

// 圖片預覽狀態
const previewImage = ref(null)

// 懸停圖片路徑
const hoveringImage = ref(null)

// 狀態恢復標記
const isStateRestored = ref(false)

// 開始懸停
function startImageHover(imagePath) {
  hoveringImage.value = imagePath
}

// 結束懸停
function endImageHover() {
  hoveringImage.value = null
}

// 打開圖片選擇器
function openImageSelector(category) {
  selectedCategory.value = category
  activeCategory.value = category
  imageSelectorVisible.value = true
}

// 從彈出框中選擇圖片
function selectImageFromModal(img) {
  selectedImage.value = img
  imageSelectorVisible.value = false

  // 立即检查并保存对应的标准场景图
  checkAndSaveStandardSceneGraph(img)
}

// 處理上傳圖片
function handleUpload(file) {
  const reader = new FileReader()
  reader.onload = (e) => {
    const imgObj = {
      path: e.target.result,
      description: file.name || '自定义上传图片'
    }
    selectedImage.value = imgObj

    // 上传的图片通常没有对应的标准场景图，但仍然检查一下
    checkAndSaveStandardSceneGraph(imgObj)
  }
  reader.readAsDataURL(file)
  return false // 阻止默認上傳行為
}

// 獲取類別標籤
function getCategoryLabel(categoryKey) {
  const category = categories.find((cat) => cat.key === categoryKey)
  return category ? category.label : categoryKey
}

// 獲取類別圖標
function getCategoryIcon(categoryKey) {
  const category = categories.find((cat) => cat.key === categoryKey)
  return category ? category.icon : ''
}

// 测试所有映射数据的完整性
function testAllMappings() {
  console.group('[Step3] 测试所有映射数据')

  // 测试standardSceneGraphs数据
  console.log('📊 standardSceneGraphs 数据:')
  console.log('  - indoor_scene:', !!standardSceneGraphs.indoor_scene)
  console.log('  - 2:', !!standardSceneGraphs[2])
  console.log('  - 3:', !!standardSceneGraphs[3])
  console.log('  - 4:', !!standardSceneGraphs[4])
  console.log('  - 5:', !!standardSceneGraphs[5])
  console.log('  - 6:', !!standardSceneGraphs[6])

  // 测试具体映射
  const testFiles = ['1.jpg', '2.png', '3.jpg', '4.jpg', '5.jpg', '6.jpg']
  testFiles.forEach((fileName) => {
    const testPath = `/assets/experiment_pics/日常/${fileName}`
    console.log(`\n🔍 测试 ${fileName}:`)
    const result = debugImageMapping(testPath)
    console.log(`  结果: ${result.success ? '✅' : '❌'}`)
    if (result.success && result.sceneGraph) {
      console.log(`  场景: ${result.sceneGraph.nodes?.[0]?.name || 'Unknown'}`)
    }
  })

  console.groupEnd()
}

// 检查并保存对应的标准场景图
function checkAndSaveStandardSceneGraph(imageInfo) {
  try {
    if (!imageInfo || !imageInfo.path) {
      console.warn('[Step3] 图片信息为空，无法获取标准场景图')
      return
    }

    console.log('[Step3] 开始检查标准场景图:', imageInfo)

    // 运行完整测试（仅第一次）
    if (!window.debugMappingTested) {
      testAllMappings()
      window.debugMappingTested = true
    }

    // 调试图片映射
    const debugResult = debugImageMapping(imageInfo.path)
    console.log('[Step3] 调试结果:', debugResult)

    // 检查是否有对应的标准场景图
    const hasStandard = hasStandardSceneGraph(imageInfo.path)
    const standardSceneGraph = getStandardSceneGraphByImageInfo(imageInfo)

    console.log('[Step3] 映射检查结果:', {
      hasStandard,
      standardSceneGraph: !!standardSceneGraph,
      standardSceneGraphData: standardSceneGraph,
      imageInfo
    })

    if (standardSceneGraph) {
      console.log('[Step3] ✅ 找到对应的标准场景图:', imageInfo.description || imageInfo.path)
      console.log('[Step3] 标准场景图数据预览:', {
        nodeCount: standardSceneGraph.nodes?.length || 0,
        edgeCount: standardSceneGraph.edges?.length || 0,
        firstNode: standardSceneGraph.nodes?.[0]?.name || 'Unknown'
      })

      // 保存到实验状态管理器
      userExperimentStateManager.saveStandardSceneGraph(standardSceneGraph)

      // 显示提示信息
      ElMessage.success({
        message: `已加载图片对应的标准答案：${imageInfo.description || '选中图片'} (${
          standardSceneGraph.nodes?.[0]?.name || 'Unknown'
        })`,
        duration: 3000
      })
    } else {
      console.log('[Step3] ❌ 未找到对应的标准场景图:', imageInfo.description || imageInfo.path)

      // 清除之前的标准场景图
      userExperimentStateManager.saveStandardSceneGraph(null)

      // 如果是日常类别的图片但没有映射，给出提示
      if (imageInfo.path.includes('日常')) {
        ElMessage.warning({
          message: '该图片暂无标准答案，可继续实验但无法进行对比评估',
          duration: 3000
        })
      }
    }
  } catch (error) {
    console.error('[Step3] 检查标准场景图失败:', error)
    ElMessage.error('加载标准答案失败')
  }
}

// 其餘表單與描述生成
const props = defineProps({
  initialPrompt: { type: String, default: '' },
  isLoading: { type: Boolean, default: false },
  imageDescription: { type: String, default: null }
})
const emits = defineEmits([
  'update:initialPrompt',
  'update:imageDescription',
  'update:isLoading',
  'saveState',
  'next'
])

const apiError = ref(null)
const localInitialPrompt = ref(props.initialPrompt)
const localImageDescription = ref(props.imageDescription)
const internalIsLoading = ref(props.isLoading)

// 多个输入框管理 - 支持自定义标题和描述
const promptInputs = ref([
  {
    id: 1,
    value: props.initialPrompt || '',
    loading: false,
    result: null,
    title: '场景概述',
    description: '描述整体场景或事件'
  },
  {
    id: 2,
    value: '',
    loading: false,
    result: null,
    title: '主要主体',
    description: '描述主要人物、物体及其动作'
  },
  {
    id: 3,
    value: '',
    loading: false,
    result: null,
    title: '背景环境',
    description: '描述背景、环境信息'
  },
  {
    id: 4,
    value: '',
    loading: false,
    result: null,
    title: '关键细节',
    description: '补充重要细节'
  }
])
const nextInputId = ref(5)

const md = new MarkdownIt({ html: true, breaks: true, linkify: true })
const renderedMarkdown = computed(() => {
  if (!localImageDescription.value) return ''
  try {
    return md.render(localImageDescription.value || '')
  } catch {
    return localImageDescription.value
  }
})

watch(
  () => props.initialPrompt,
  (v) => {
    localInitialPrompt.value = v
  }
)
watch(
  () => props.imageDescription,
  (v) => {
    localImageDescription.value = v
  }
)
watch(
  () => props.isLoading,
  (v) => {
    internalIsLoading.value = v
  }
)
watch(localInitialPrompt, (v) => {
  emits('update:initialPrompt', v)
  // 同步到第一个输入框
  if (promptInputs.value.length > 0) {
    promptInputs.value[0].value = v
  }
})
watch(localImageDescription, (v) => emits('update:imageDescription', v))

// 监听第一个输入框的变化，同步回 localInitialPrompt
watch(
  () => promptInputs.value[0]?.value,
  (v) => {
    if (v !== localInitialPrompt.value) {
      localInitialPrompt.value = v
    }
  }
)

// 状态恢复函数
const restoreState = () => {
  try {
    console.log('[Step3] 开始恢复状态...')

    // 恢复选中的图片
    const imageData = userExperimentStateManager.getSelectedImage()
    if (imageData.path) {
      // 检查图片是否在当前类别中
      const foundImage = Object.values(categoryImages)
        .flat()
        .find((img) => img.path === imageData.path)
      if (foundImage) {
        selectedImage.value = foundImage
        console.log('[Step3] 恢复选中图片:', imageData.path)
        // 恢复时也检查标准场景图
        checkAndSaveStandardSceneGraph(foundImage)
      } else {
        // 如果是外部图片，创建图片对象
        selectedImage.value = {
          path: imageData.path,
          description: imageData.description || '已选择的图片'
        }
        console.log('[Step3] 恢复外部图片:', imageData.path)
        // 恢复时也检查标准场景图
        checkAndSaveStandardSceneGraph(selectedImage.value)
      }
    }

    // 恢复阶段数据
    const step3Data = userExperimentStateManager.getStep3Data()
    if (step3Data.promptInputs.length > 0) {
      promptInputs.value = step3Data.promptInputs.map((input) => ({
        ...input,
        loading: false // 重置loading状态
      }))
      console.log('[Step3] 恢复阶段数据:', promptInputs.value.length, '个阶段')
    }

    // 恢复图片描述
    if (step3Data.imageDescription) {
      localImageDescription.value = step3Data.imageDescription
      console.log('[Step3] 恢复图片描述')
    }

    isStateRestored.value = true
    console.log('[Step3] 状态恢复完成')
  } catch (error) {
    console.error('[Step3] 状态恢复失败:', error)
    isStateRestored.value = true
  }
}

// 保存状态函数
const saveState = () => {
  try {
    // 保存选中的图片
    if (selectedImage.value?.path) {
      userExperimentStateManager.saveSelectedImage(
        selectedImage.value.path,
        null, // imageId 暂时为空
        selectedImage.value.description
      )
    }

    // 保存阶段数据
    userExperimentStateManager.saveStep3Data(promptInputs.value, localImageDescription.value)

    // 保存当前步骤
    userExperimentStateManager.saveCurrentStep(3)

    console.log('[Step3] 状态已保存')
  } catch (error) {
    console.error('[Step3] 保存状态失败:', error)
  }
}

// 多个输入框管理函数
function addPromptInput() {
  const defaultTitles = ['场景概述', '主要主体', '背景环境', '关键细节']
  const newIndex = promptInputs.value.length
  promptInputs.value.push({
    id: nextInputId.value++,
    value: '',
    loading: false,
    result: null,
    title: defaultTitles[newIndex] || `阶段 ${newIndex + 1}`,
    description: `请输入${defaultTitles[newIndex] || `阶段 ${newIndex + 1}`}的描述...`
  })
}

function removePromptInput(id) {
  if (promptInputs.value.length > 1) {
    const index = promptInputs.value.findIndex((input) => input.id === id)
    if (index !== -1) {
      promptInputs.value.splice(index, 1)
    }
  }
}

function goToNextStep() {
  try {
    // 使用新的狀態管理器保存所有數據
    saveState()

    // 保持向後兼容性
    if (selectedImage.value?.path) {
      localStorage.setItem('lab_selected_image_path', selectedImage.value.path)
    }

    const stages = Array.isArray(promptInputs.value)
      ? promptInputs.value.map((p) => (p?.value ?? '').toString())
      : []
    localStorage.setItem('lab_stage_descriptions', JSON.stringify(stages))

    // 同步完整的階段對象（支持動態長度與標題）
    const stageObjects = Array.isArray(promptInputs.value)
      ? promptInputs.value.map((p, idx) => {
          return {
            title: p.title || `阶段 ${idx + 1}`,
            text: (p?.value ?? '').toString(),
            placeholder: p.description || `请输入${p.title || `阶段 ${idx + 1}`}的描述...`,
            hint: p.description || '自定义描述',
            isCustom: idx >= 4 // 标记超过4个的为自定义阶段
          }
        })
      : []
    localStorage.setItem('lab_stage_objects', JSON.stringify(stageObjects))

    // 發送跨組件事件，讓步驟2在已掛載情況下也能刷新數據
    try {
      window.dispatchEvent(new CustomEvent('lab_stage_descriptions_updated'))
      window.dispatchEvent(new CustomEvent('lab_selected_image_updated'))
    } catch {}

    console.log('[Step3] 進入下一步，狀態已保存')
  } catch (error) {
    console.error('[Step3] 進入下一步時保存狀態失敗:', error)
  }
  emits('next')
}

// —— 持久化：即時保存使用者輸入到 localStorage（避免只靠按鈕寫入）——
watch(
  promptInputs,
  (newInputs) => {
    if (isStateRestored.value) {
      try {
        // 使用新的狀態管理器保存
        userExperimentStateManager.saveStep3Data(newInputs, localImageDescription.value)

        // 保持向後兼容性
        const vals = newInputs.map((p) => p?.value ?? '')
        const stageObjects = newInputs.map((p, idx) => ({
          title: p.title || `阶段 ${idx + 1}`,
          text: (p?.value ?? '').toString(),
          placeholder: p.description || `请输入${p.title || `阶段 ${idx + 1}`}的描述...`,
          hint: p.description || '自定义描述',
          isCustom: idx >= 4
        }))
        localStorage.setItem('lab_stage_objects', JSON.stringify(stageObjects))
        localStorage.setItem('lab_stage_descriptions', JSON.stringify(vals))
        window.dispatchEvent(new CustomEvent('lab_stage_descriptions_updated'))
      } catch (e) {
        console.error('[Step3] watch监听器错误:', e)
      }
    }
  },
  { deep: true }
)

watch(
  () => selectedImage.value && selectedImage.value.path,
  (p) => {
    if (isStateRestored.value) {
      try {
        if (p) {
          // 使用新的狀態管理器保存
          userExperimentStateManager.saveSelectedImage(p, null, selectedImage.value.description)

          // 保持向後兼容性
          localStorage.setItem('lab_selected_image_path', p)
          window.dispatchEvent(new CustomEvent('lab_selected_image_updated'))
          console.log('[Step3] watcher 寫入 selected image path:', p)
        }
      } catch (error) {
        console.error('[Step3] 保存圖片路徑失敗:', error)
      }
    }
  }
)

// 渲染場景圖
function renderSceneGraph() {
  try {
    // 從 markdown 格式的結果中提取 JSON
    let jsonData = localImageDescription.value

    // 如果是 markdown 格式，提取 JSON 部分
    if (jsonData.includes('```json')) {
      const jsonMatch = jsonData.match(/```json\n([\s\S]*?)\n```/)
      if (jsonMatch) {
        jsonData = jsonMatch[1]
      }
    }

    // 解析 JSON
    const parsedData = JSON.parse(jsonData)

    // 轉換數據格式以適配 ThreeDPyramidGraph 組件
    const nodes = parsedData.nodes
      ? parsedData.nodes.map((node, index) => ({
          id: node.id,
          name: node.id,
          level: node.level || 1,
          color: getColorByLevel(node.level || 1),
          type: node.type || 'Object'
        }))
      : []

    const edges = parsedData.edges
      ? parsedData.edges.map((edge) => ({
          source: edge.source,
          target: edge.target,
          relationship: edge.relationship || 'related'
        }))
      : []

    // 設置場景圖數據
    sceneGraphData.value = { nodes, edges }

    // 顯示可視化模態框
    showGraphVisualization.value = true
  } catch (error) {
    console.error('解析場景圖數據失敗:', error)
    // 可以添加錯誤提示
    apiError.value = `解析場景圖數據失敗: ${error.message}`
  }
}

// 示例布局相關狀態
const exampleLayoutVisible = ref(false)
const selectedCase = ref('case1')

// 导入示例数据
import { exampleCases } from '@/data/examples/sceneGraphExamples.js'

// 案例數據 - 现在从外部文件导入
const caseData = exampleCases

// 當前選中的案例數據
const currentCaseData = computed(() => {
  return caseData[selectedCase.value]
})

// 測試函數 - 暫時註釋掉
// function testClick() {
//   console.log('[Step3] 測試按鈕被點擊')
//   alert('測試按鈕被點擊')
// }

// 顯示示例布局 - 暫時註釋掉
// function showExampleLayout() {
//   console.log('[Step3] showExampleLayout 被調用')
//   exampleLayoutVisible.value = true
//   console.log('[Step3] exampleLayoutVisible 設置為:', exampleLayoutVisible.value)
// }

// 應用當前模板
function applyCurrentTemplate() {
  localInitialPrompt.value = currentCaseData.value.promptTemplate
  exampleLayoutVisible.value = false
}

// 複製提示詞模板
function copyPromptTemplate() {
  navigator.clipboard
    .writeText(
      currentCaseData.value.stages.stage1.description || currentCaseData.value.promptTemplate
    )
    .then(() => {
      // 可以添加提示复制成功的逻辑
      console.log('阶段1描述复制成功')
    })
    .catch((err) => {
      console.error('复制失败:', err)
    })
}

// 小卡片功能函数
function copyJsonResult() {
  navigator.clipboard
    .writeText(currentCaseData.value.stages.stage2.description)
    .then(() => {
      console.log('阶段2描述复制成功')
    })
    .catch((err) => {
      console.error('复制失败:', err)
    })
}

function copyCustomContent() {
  navigator.clipboard
    .writeText(currentCaseData.value.stages.stage3.description)
    .then(() => {
      console.log('自定义内容复制成功')
    })
    .catch((err) => {
      console.error('复制失败:', err)
    })
}

function copyStructuredOutput() {
  navigator.clipboard
    .writeText(currentCaseData.value.stages.stage4.description)
    .then(() => {
      console.log('结构化输出复制成功')
    })
    .catch((err) => {
      console.error('复制失败:', err)
    })
}

// 记录是否从示例弹窗打开的场景图
const isFromExampleModal = ref(false)

// 小卡片一键渲染功能 - 根据不同阶段渲染不同的场景图
function renderMiniCard(cardType) {
  console.log('渲染小卡片:', cardType)

  // 标记是从示例弹窗打开的
  isFromExampleModal.value = true

  // 应用对应的提示词模板（如果需要的话）
  localInitialPrompt.value = currentCaseData.value.promptTemplate

  // 根据阶段渲染对应的场景图
  showSceneGraphFromExample(cardType)

  console.log(`阶段${cardType}渲染场景图`)
}

// 从示例弹窗打开场景图的函数
function showSceneGraphFromExample(stage = 'stage4') {
  try {
    // 根据阶段获取对应的数据
    const resultData = caseData.case1.stageGraphData[stage]

    // 將數據轉換為 ThreeDPyramidGraph 需要的格式
    const nodes = resultData.nodes.map((node) => ({
      id: node.id,
      name: node.id, // 使用 id 作為名稱
      level: node.level,
      // 根據 level 設置不同顏色
      color: getColorByLevel(node.level),
      type: node.type
    }))

    const edges = resultData.edges.map((edge) => ({
      source: edge.source,
      target: edge.target,
      relationship: edge.relationship
    }))

    sceneGraphData.value = { nodes, edges }
    showGraphVisualization.value = true
  } catch (error) {
    console.error('解析場景圖數據失敗:', error)
  }
}

// 处理场景图关闭事件
function handleSceneGraphClose(val) {
  showGraphVisualization.value = val

  // 如果是从示例弹窗打开的，关闭后重新打开示例弹窗
  if (!val && isFromExampleModal.value) {
    isFromExampleModal.value = false
    exampleLayoutVisible.value = true
  }
}

// 為案例數據渲染 Markdown (新函數，避免與已有計算屬性衝突)
function renderMarkdownText(text) {
  try {
    return md.render(text || '')
  } catch {
    return text
  }
}

// 應用示例提示詞
function applyExample(exampleText) {
  localInitialPrompt.value = exampleText
  exampleLayoutVisible.value = false
}

// 自定義組件相關狀態
const customComponentVisible = ref(false)

// 顯示自定義組件
function showCustomComponent() {
  localInitialPrompt.value = caseData.case1.promptTemplate
  // 不顯示彈窗，直接應用模板
  // customComponentVisible.value = true;
}

// 應用自定義模板
function applyCustomTemplate() {
  localInitialPrompt.value =
    '请描述图中人物的特征，包括服装、姿势、表情和可能的情绪状态，以详细的文本形式返回。需要包含年龄估计和主要视觉特征。'
  customComponentVisible.value = false
}

// 場景圖可視化相關狀態
const showGraphVisualization = ref(false)
const sceneGraphData = ref({
  nodes: [],
  edges: []
})

// 顯示場景圖可視化 - 暫時註釋掉
// function showSceneGraph() {
//   console.log('[Step3] showSceneGraph 被調用')
//   // 應用提示詞模板
//   localInitialPrompt.value = caseData.case1.promptTemplate

//   // 默认显示完整的阶段4数据
//   try {
//     const resultData = caseData.case1.stageGraphData.stage4

//     // 將數據轉換為 ThreeDPyramidGraph 需要的格式
//     const nodes = resultData.nodes.map((node) => ({
//       id: node.id,
//       name: node.id, // 使用 id 作為名稱
//       level: node.level,
//       // 根據 level 設置不同顏色
//       color: getColorByLevel(node.level),
//       type: node.type
//     }))

//     const edges = resultData.edges.map((edge) => ({
//       source: edge.source,
//       target: edge.target,
//       relationship: edge.relationship
//     }))

//     sceneGraphData.value = { nodes, edges }
//     showGraphVisualization.value = true
//     console.log('[Step3] showGraphVisualization 設置為:', showGraphVisualization.value)
//   } catch (error) {
//     console.error('解析場景圖數據失敗:', error)
//   }
// }

// 根據層級獲取顏色
function getColorByLevel(level) {
  const colors = {
    1: '#FF5733', // 場景層 - 紅色
    2: '#33FF57', // 分區層 - 綠色
    3: '#3357FF', // 大物體層 - 藍色
    4: '#F3FF33' // 小物體/部件層 - 黃色
  }
  return colors[level] || '#FFFFFF'
}

// 不需要單獨的關閉函數，因為 a-modal 會自動處理關閉

// 实验指引
const guidanceModalVisible = ref(false)
const guidanceText = ref('')
const guidanceLoading = ref(false)

const renderedGuidance = computed(() => {
  if (guidanceLoading.value) {
    return '' // 加载时显示 spinner，不渲染内容
  }
  // 使用 md 实例渲染 guidanceText 的内容
  return md.render(guidanceText.value || '_等待模型回應中..._')
})

async function handleGetSuggestion() {
  console.log('[Step3] handleGetSuggestion 被調用')
  guidanceLoading.value = true
  guidanceModalVisible.value = true
  guidanceText.value = ''
  console.log('[Step3] guidanceModalVisible 設置為:', guidanceModalVisible.value)
  try {
    // 1. 準備圖片文件 (複用 generateDescription 中的邏輯)
    let imageFile
    if (selectedImage.value.path.startsWith('data:')) {
      const res = await fetch(selectedImage.value.path)
      const blob = await res.blob()
      imageFile = new File([blob], selectedImage.value.description || 'uploaded_image.png', {
        type: blob.type
      })
    } else {
      const res = await fetch(selectedImage.value.path)
      const blob = await res.blob()
      const fileName = selectedImage.value.path.split('/').pop()
      imageFile = new File([blob], fileName, { type: blob.type })
    }

    // 2. 提取 JSON
    let jsonData = localImageDescription.value
    if (jsonData.includes('```json')) {
      const jsonMatch = jsonData.match(/```json\n([\s\S]*?)\n```/)
      if (jsonMatch) {
        jsonData = jsonMatch[1]
      }
    }
    const parsedData = JSON.parse(jsonData)

    // 3. 調用流式API並處理數據
    const reader = await analyzeShortcomingsStream(imageFile, parsedData)
    guidanceLoading.value = false
    const decoder = new TextDecoder()

    const readStream = async () => {
      const { done, value } = await reader.read()
      if (done) {
        return
      }
      guidanceText.value += decoder.decode(value, { stream: true })
      await readStream()
    }

    await readStream()
  } catch (error) {
    console.error('获取指引失败:', error)
    guidanceText.value = `獲取指引失敗: ${error.message || '未知錯誤'}`
    guidanceLoading.value = false
  }
}

// 定義事件處理函數，以便在卸載時正確移除
let handleStateRestore = null
let handleStateClear = null

// 組件掛載時恢復狀態
onMounted(() => {
  console.log('[Step3] 組件已掛載，等待狀態恢復事件...')
  console.log('[Step3] 組件掛載完成，DOM 已準備就緒')

  // 監聽狀態恢復事件
  handleStateRestore = () => {
    console.log('[Step3] 收到狀態恢復事件，開始恢復狀態...')
    restoreState()
  }

  // 監聽狀態清除事件
  handleStateClear = () => {
    console.log('[Step3] 收到狀態清除事件，重置狀態...')
    // 重置狀態
    selectedImage.value = null
    promptInputs.value = [
      {
        id: 1,
        value: '',
        loading: false,
        result: null,
        title: '场景概述',
        description: '描述整体场景或事件'
      },
      {
        id: 2,
        value: '',
        loading: false,
        result: null,
        title: '主要主体',
        description: '描述主要人物、物体及其动作'
      },
      {
        id: 3,
        value: '',
        loading: false,
        result: null,
        title: '背景环境',
        description: '描述背景、环境信息'
      },
      {
        id: 4,
        value: '',
        loading: false,
        result: null,
        title: '关键细节',
        description: '补充重要细节'
      }
    ]
    localImageDescription.value = ''
    isStateRestored.value = true
  }

  // 添加事件監聽器
  window.addEventListener('experiment_state_restore', handleStateRestore)
  window.addEventListener('experiment_state_clear', handleStateClear)

  // 直接恢復狀態，不等待事件
  setTimeout(() => {
    console.log('[Step3] 開始恢復狀態...')
    restoreState()
    isStateRestored.value = true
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
    console.log('[Step3] 事件監聽器已清理')
  } catch (error) {
    console.error('[Step3] 清理事件監聽器失敗:', error)
  }
})
</script>

<style scoped>
/* 多个输入框容器样式 */
.multi-prompt-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.multi-prompt-header span {
  font-size: 16px;
  font-weight: 600;
  color: #262626;
}

.add-input-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  height: 28px;
  border-color: #1890ff;
  color: #1890ff;
}

.add-input-btn:hover {
  background: #f0f7ff;
  border-color: #40a9ff;
  color: #40a9ff;
}

.multi-prompt-container {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.prompt-input-item {
  padding: 16px;
  border: 1px solid #e8e8e8;
  border-radius: 8px;
  background: #fafafa;
  transition: all 0.3s ease;
}

.prompt-input-item:hover {
  border-color: #1890ff;
  box-shadow: 0 2px 8px rgba(24, 144, 255, 0.1);
}

.input-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.input-label {
  font-size: 14px;
  font-weight: 500;
  color: #595959;
}

.remove-input-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  padding: 0;
}

.remove-input-btn:hover {
  background: #fff2f0;
}

/* 添加輸入搜索框樣式 */
.prompt-input-search {
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
  background: white;
}

.prompt-input-search:hover {
  border-color: #40a9ff;
}

.prompt-input-search .generate-btn {
  height: 40px;
  font-size: 13px;
  font-weight: 500;
  border-radius: 6px;
  padding: 0 12px;
  background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
  color: #fff;
  border: none;
}

.input-result {
  margin-top: 16px;
}

.input-result .result-collapse {
  background: white;
  border-radius: 6px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
}

.input-result .description-result {
  padding: 12px;
  background-color: #f8f9fa;
  border-radius: 6px;
  font-size: 14px;
  line-height: 1.6;
  max-height: 300px;
  overflow-y: auto;
}

/* 新增的步驟標題和指引樣式 */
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

.step3-image-select-row {
  width: 100%;
  margin-bottom: 32px;
}
.category-nav-scroll {
  display: flex;
  gap: 18px;
  overflow-x: auto;
  padding: 12px 0 18px 0;
  margin-bottom: 8px;
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(24, 144, 255, 0.06);
}
.category-nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 80px;
  padding: 8px 12px;
  border-radius: 8px;
  cursor: pointer;
  color: #888;
  font-size: 15px;
  transition: all 0.2s;
  border: 2px solid transparent;
  background: #f7faff;
}
.category-nav-item .cat-icon {
  width: 28px;
  height: 28px;
  margin-bottom: 4px;
  object-fit: contain;
}
.category-nav-item.active {
  color: #1890ff;
  border: 2px solid #1890ff;
  background: #e6f7ff;
  box-shadow: 0 2px 8px rgba(24, 144, 255, 0.1);
}
.category-nav-item:hover {
  color: #40a9ff;
  background: #f0f7ff;
}
.cat-label {
  font-size: 15px;
  font-weight: 500;
  margin-top: 2px;
}
.main-content-row {
  display: flex;
  gap: 32px;
  align-items: flex-start;
}
.image-select-col {
  flex: 1.2;
  min-width: 320px;
}
.prompt-col {
  flex: 1.5;
  min-width: 340px;
}
.carousel-area {
  margin-bottom: 16px;
}
.image-carousel {
  width: 100%;
  min-height: 220px;
}
.carousel-img-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  cursor: pointer;
  padding: 8px;
  transition: box-shadow 0.2s, border 0.2s;
  border-radius: 10px;
}
.carousel-img-wrapper:hover {
  box-shadow: 0 4px 16px rgba(24, 144, 255, 0.1);
  background: #f0f7ff;
}
.carousel-img-wrapper img {
  width: 180px;
  height: 120px;
  object-fit: cover;
  border-radius: 8px;
  border: 2px solid transparent;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
  transition: border 0.2s, box-shadow 0.2s;
}
.carousel-img-wrapper img.selected {
  border: 2px solid #1890ff;
  box-shadow: 0 4px 16px rgba(24, 144, 255, 0.15);
}
.img-desc {
  margin-top: 8px;
  font-size: 14px;
  color: #555;
  text-align: center;
  word-break: break-all;
}
.upload-area {
  margin: 16px 0 0 0;
  text-align: center;
}

.upload-area :deep(.ant-upload) {
  width: 100%;
}

.upload-area :deep(.ant-upload-drag) {
  border: 2px dashed #d9d9d9;
  border-radius: 8px;
  background: #fafafa;
  transition: all 0.3s ease;
  padding: 20px;
}

.upload-area :deep(.ant-upload-drag:hover) {
  border-color: #1890ff;
  background: #f0f7ff;
}

.upload-area :deep(.ant-upload-drag.ant-upload-drag-hover) {
  border-color: #1890ff;
  background: #e6f7ff;
}

.upload-area :deep(.ant-upload-drag .ant-upload-drag-container) {
  padding: 0;
}

.upload-area :deep(.ant-upload-drag .ant-upload-text) {
  font-size: 14px;
  color: #666;
  margin: 8px 0 0 0;
}

.upload-area :deep(.ant-upload-drag .ant-upload-hint) {
  font-size: 12px;
  color: #999;
  margin: 4px 0 0 0;
}

/* 自定義上傳按鈕樣式 */
.custom-upload-btn {
  background: linear-gradient(135deg, #52c41a 0%, #389e0d 100%);
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.3s ease;
  box-shadow: 0 2px 4px rgba(82, 196, 26, 0.2);
}

.custom-upload-btn:hover {
  background: linear-gradient(135deg, #73d13d 0%, #52c41a 100%);
  box-shadow: 0 4px 8px rgba(82, 196, 26, 0.3);
  transform: translateY(-1px);
}

.custom-upload-btn:active {
  transform: translateY(0);
}

.custom-upload-btn .upload-icon {
  margin-right: 6px;
  font-size: 16px;
}
/* 優化預覽區域樣式 */
.preview-area {
  margin: 24px 0;
}

.preview-card {
  border-radius: 12px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
  overflow: hidden;
  transition: all 0.3s ease;
  background: linear-gradient(to bottom, #fafafa, #f0f7ff);
}

.preview-card:hover {
  box-shadow: 0 6px 20px rgba(24, 144, 255, 0.15);
}

.preview-card-title {
  display: flex;
  align-items: center;
  font-size: 18px;
  font-weight: 600;
  color: #262626;
}

.preview-card-title :deep(svg) {
  font-size: 20px;
  color: #1890ff;
  margin-right: 8px;
}

.preview-content {
  padding: 16px;
  min-height: 280px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.image-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 100%;
}

/* 新增美觀的圖片邊框 */
.image-frame {
  position: relative;
  padding: 12px;
  background: white;
  border-radius: 4px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  max-width: 360px;
  width: 100%;
  border: 1px solid #e8e8e8;
}

.image-frame:hover {
  box-shadow: 0 8px 24px rgba(24, 144, 255, 0.15);
  transform: translateY(-2px);
}

/* 添加裝飾性邊角 */
.frame-corner {
  position: absolute;
  width: 20px;
  height: 20px;
  border-color: #1890ff;
  border-style: solid;
  border-width: 0;
  z-index: 1;
}

.frame-corner-tl {
  top: -1px;
  left: -1px;
  border-top-width: 3px;
  border-left-width: 3px;
  border-top-left-radius: 4px;
}

.frame-corner-tr {
  top: -1px;
  right: -1px;
  border-top-width: 3px;
  border-right-width: 3px;
  border-top-right-radius: 4px;
}

.frame-corner-bl {
  bottom: -1px;
  left: -1px;
  border-bottom-width: 3px;
  border-left-width: 3px;
  border-bottom-left-radius: 4px;
}

.frame-corner-br {
  bottom: -1px;
  right: -1px;
  border-bottom-width: 3px;
  border-right-width: 3px;
  border-bottom-right-radius: 4px;
}

.preview-img {
  width: 100%;
  height: auto;
  max-height: 240px;
  object-fit: contain;
  border-radius: 2px;
  transition: all 0.3s ease;
  display: block;
}

.preview-img:hover {
  transform: scale(1.02);
}

.image-info {
  margin-top: 20px;
  text-align: center;
  width: 100%;
  max-width: 360px;
  background: white;
  padding: 12px 16px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  border-left: 4px solid #1890ff;
}

.image-name {
  font-size: 16px;
  font-weight: 500;
  color: #262626;
  margin-bottom: 8px;
  word-break: break-word;
}

.image-category {
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  color: #1890ff;
}

.image-category :deep(svg) {
  margin-right: 4px;
  font-size: 14px;
}

.standard-indicator {
  display: flex;
  align-items: center;
  margin-top: 8px;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}

.standard-indicator .has-standard {
  color: #52c41a;
  margin-right: 4px;
}

.standard-indicator .no-standard {
  color: #faad14;
  margin-right: 4px;
}

.standard-indicator .indicator-text {
  color: inherit;
}

.standard-indicator:has(.has-standard) {
  background-color: #f6ffed;
  color: #52c41a;
  border: 1px solid #b7eb8f;
}

.standard-indicator:has(.no-standard) {
  background-color: #fffbe6;
  color: #faad14;
  border: 1px solid #ffe58f;
}

.empty-placeholder {
  padding: 20px;
}

.empty-icon {
  font-size: 48px;
  color: #bfbfbf;
}
.prompt-form {
  margin-top: 0;
}
.form-label :deep(.ant-form-item-label > label) {
  font-size: 16px;
  font-weight: 600;
  color: #262626;
}
.prompt-textarea {
  border-radius: 8px;
  font-size: 16px;
  resize: none;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
}
.prompt-textarea:hover {
  border-color: #40a9ff;
}
.action-buttons {
  margin-top: 16px;
}
.generate-btn,
.next-btn,
.render-btn {
  height: 44px;
  font-size: 16px;
  font-weight: 500;
  border-radius: 8px;
  padding: 0 20px;
}
.generate-btn {
  background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
  color: #fff;
  border: none;
}
.render-btn {
  background: linear-gradient(135deg, #722ed1 0%, #096dd9 100%);
  color: #fff;
  border: none;
}
.next-btn {
  background: linear-gradient(135deg, #52c41a 0%, #389e0d 100%);
  color: #fff;
  border: none;
}
.generate-btn:disabled,
.next-btn:disabled,
.render-btn:disabled {
  background: #f5f5f5;
  color: #aaa;
  border: 1px solid #d9d9d9;
}
.result-collapse {
  margin-top: 36px;
  background-color: #fff;
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.1);
}
.collapse-header {
  display: flex;
  align-items: center;
  font-size: 18px;
  font-weight: 600;
  color: #262626;
}
.collapse-header :deep(svg) {
  margin-right: 8px;
  font-size: 20px;
  color: #1890ff;
}
.description-result {
  padding: 16px;
  background-color: #f5f7fa;
  border-radius: 8px;
  font-size: 16px;
  line-height: 1.8;
  user-select: text;
}

.scrollable-result {
  max-height: 400px;
  overflow-y: auto;
  border: 1px solid #e8e8e8;
}
.markdown-content {
  color: #262626;
}
.markdown-content :deep(h1),
.markdown-content :deep(h2),
.markdown-content :deep(h3),
.markdown-content :deep(h4),
.markdown-content :deep(h5),
.markdown-content :deep(h6) {
  margin-top: 16px;
  margin-bottom: 12px;
  font-weight: 600;
  line-height: 1.4;
  color: #262626;
}
.markdown-content :deep(h1) {
  font-size: 24px;
}
.markdown-content :deep(h2) {
  font-size: 22px;
}
.markdown-content :deep(h3) {
  font-size: 20px;
}
.markdown-content :deep(h4) {
  font-size: 18px;
}
.markdown-content :deep(p) {
  margin-bottom: 12px;
  line-height: 1.8;
}
.markdown-content :deep(ul),
.markdown-content :deep(ol) {
  padding-left: 24px;
  margin-bottom: 16px;
}
.markdown-content :deep(li) {
  margin-bottom: 6px;
}
.markdown-content :deep(a) {
  color: #1890ff;
  text-decoration: none;
}
.markdown-content :deep(a:hover) {
  text-decoration: underline;
}
.markdown-content :deep(blockquote) {
  padding: 8px 16px;
  margin: 16px 0;
  border-left: 4px solid #1890ff;
  background-color: #e6f7ff;
  color: #595959;
}
.markdown-content :deep(code) {
  background-color: #f0f2f5;
  padding: 2px 6px;
  border-radius: 4px;
  font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
  font-size: 14px;
}
.markdown-content :deep(pre) {
  background-color: #f0f2f5;
  padding: 16px;
  border-radius: 6px;
  overflow-x: auto;
  margin: 16px 0;
}
.markdown-content :deep(pre code) {
  background-color: transparent;
  padding: 0;
  border-radius: 0;
}
.markdown-content :deep(table) {
  width: 100%;
  border-collapse: collapse;
  margin: 16px 0;
}
.markdown-content :deep(th),
.markdown-content :deep(td) {
  border: 1px solid #e8e8e8;
  padding: 8px 12px;
  text-align: left;
}
.markdown-content :deep(th) {
  background-color: #fafafa;
  font-weight: 600;
}
.markdown-content :deep(tr:nth-child(even)) {
  background-color: #fafafa;
}
@media (max-width: 900px) {
  .main-content-row {
    flex-direction: column;
    gap: 16px;
  }
  .image-select-col,
  .prompt-col {
    min-width: 0;
    width: 100%;
  }
  .carousel-img-wrapper img {
    width: 120px;
    height: 80px;
  }
  .preview-img {
    max-width: 180px;
    max-height: 120px;
  }
  .step3-image-select-row {
    padding: 10px;
  }
}

.image-selector-area {
  margin-bottom: 16px;
}

.selector-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 40px 20px;
  background: #fafafa;
  border: 2px dashed #d9d9d9;
  border-radius: 8px;
  margin-bottom: 16px;
}

.select-image-btn {
  height: 60px;
  font-size: 16px;
  border-radius: 8px;
  margin-bottom: 12px;
}

.selected-category-info {
  font-size: 14px;
  color: #666;
}

.category-label {
  font-weight: 500;
  color: #1890ff;
}

.image-selector-modal {
  border-radius: 12px;
}

.image-selector-modal :deep(.ant-modal-content) {
  border-radius: 12px;
  overflow: hidden;
}

.image-selector-modal :deep(.ant-modal-header) {
  border-bottom: 1px solid #f0f0f0;
  padding: 16px 24px;
}

.image-selector-modal :deep(.ant-modal-body) {
  padding: 0;
}

.image-selector-content {
  padding: 0;
}

.image-carousel {
  width: 100%;
  min-height: 250px;
  position: relative;
}

.carousel-img-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  cursor: pointer;
  padding: 16px;
  transition: all 0.3s ease;
  border-radius: 12px;
  margin: 0 8px;
}

.carousel-img-wrapper:hover {
  box-shadow: 0 8px 24px rgba(24, 144, 255, 0.15);
  background: #f0f7ff;
  transform: translateY(-2px);
}

.carousel-img-wrapper img {
  width: 160px;
  height: 120px;
  object-fit: cover;
  border-radius: 8px;
  border: 2px solid transparent;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.carousel-img-wrapper img.selected {
  border: 2px solid #1890ff;
  box-shadow: 0 4px 16px rgba(24, 144, 255, 0.25);
  transform: scale(1.05);
}

.img-desc {
  margin-top: 12px;
  font-size: 14px;
  color: #555;
  text-align: center;
  word-break: break-all;
  font-weight: 500;
}

/* 優化箭頭樣式 */
.carousel-arrow {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  width: 40px;
  height: 40px;
  background: rgba(255, 255, 255, 0.95);
  border: 1px solid #e8e8e8;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  color: #1890ff;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  transition: all 0.3s ease;
  z-index: 10;
}

.carousel-arrow:hover {
  background: #1890ff;
  color: white;
  box-shadow: 0 6px 16px rgba(24, 144, 255, 0.3);
  transform: translateY(-50%) scale(1.1);
}

/* 調整選擇框大小 */
.selector-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 24px 16px;
  background: #fafafa;
  border: 2px dashed #d9d9d9;
  border-radius: 8px;
  margin-bottom: 16px;
  min-height: 120px;
  justify-content: center;
}

.select-image-btn {
  height: 48px;
  font-size: 14px;
  border-radius: 8px;
  margin-bottom: 8px;
  padding: 0 20px;
}

.selected-category-info {
  font-size: 13px;
  color: #666;
}

.category-label {
  font-weight: 500;
  color: #1890ff;
}

/* 上傳按鈕導航項樣式 */
.upload-nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-width: 80px;
  padding: 8px 12px;
  border-radius: 8px;
  cursor: pointer;
  color: #888;
  font-size: 15px;
  transition: all 0.2s;
  border: 2px solid transparent;
  background: transparent;
}

.upload-nav-btn {
  background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 500;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(24, 144, 255, 0.2);
  height: 36px;
  padding: 0 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 70px;
}

.upload-nav-btn:hover {
  background: linear-gradient(135deg, #40a9ff 0%, #1890ff 100%);
  box-shadow: 0 4px 12px rgba(24, 144, 255, 0.3);
  transform: translateY(-1px);
}

.upload-nav-btn:active {
  transform: translateY(0);
}

.upload-nav-btn :deep(.anticon) {
  font-size: 14px;
  margin-right: 4px;
}

/* 移除原有的上傳區域樣式 */
.upload-area {
  display: none;
}

/* 響應式調整 */
@media (max-width: 768px) {
  .image-selector-modal {
    width: 95% !important;
    margin: 0 auto;
  }

  .carousel-img-wrapper img {
    width: 120px;
    height: 90px;
  }

  .carousel-arrow {
    width: 36px;
    height: 36px;
    font-size: 14px;
  }
}

/* 優化輪播圖樣式 */
.image-selector-modal {
  border-radius: 12px;
}

.image-selector-modal :deep(.ant-modal-content) {
  border-radius: 12px;
  overflow: hidden;
}

.image-selector-modal :deep(.ant-modal-header) {
  border-bottom: 1px solid #f0f0f0;
  padding: 16px 24px;
  background: #fafafa;
}

.image-selector-modal :deep(.ant-modal-title) {
  font-size: 18px;
  font-weight: 600;
  color: #262626;
}

.image-selector-modal :deep(.ant-modal-body) {
  padding: 0;
}

.image-selector-content {
  padding: 0;
}

.category-info {
  display: flex;
  align-items: center;
  padding: 16px 24px;
  background: linear-gradient(to right, #f7faff, #e6f7ff);
  border-bottom: 1px solid #e6f7ff;
}

.category-icon {
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 16px;
  background: white;
  border-radius: 50%;
  box-shadow: 0 2px 8px rgba(24, 144, 255, 0.15);
  padding: 8px;
}

.category-icon img {
  width: 32px;
  height: 32px;
  object-fit: contain;
}

.category-description h3 {
  font-size: 16px;
  font-weight: 600;
  color: #262626;
  margin: 0 0 4px 0;
}

.category-description p {
  font-size: 14px;
  color: #666;
  margin: 0;
}

.image-carousel {
  width: 100%;
  padding: 24px;
  background: white;
}

.carousel-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 16px;
  padding: 8px 0;
}

.carousel-img-wrapper {
  cursor: pointer;
  transition: all 0.3s ease;
  border-radius: 8px;
  position: relative;
}

.img-card {
  display: flex;
  flex-direction: column;
  height: 100%;
  border-radius: 8px;
  overflow: hidden;
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
}

.carousel-img-wrapper:hover .img-card {
  box-shadow: 0 4px 12px rgba(24, 144, 255, 0.15);
  transform: translateY(-2px);
}

.img-preview {
  position: relative;
  padding-top: 75%; /* 4:3 aspect ratio */
  overflow: hidden;
}

.img-preview img {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: all 0.3s ease;
}

.carousel-img-wrapper:hover .img-preview img {
  transform: scale(1.05);
}

.select-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(24, 144, 255, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: all 0.3s ease;
}

.select-overlay :deep(svg) {
  font-size: 32px;
  color: white;
}

.carousel-img-wrapper.selected .select-overlay {
  opacity: 1;
}

.carousel-img-wrapper.selected .img-card {
  box-shadow: 0 0 0 2px #1890ff, 0 4px 12px rgba(24, 144, 255, 0.2);
}

.img-desc {
  padding: 12px;
  font-size: 14px;
  color: #262626;
  text-align: center;
  background: white;
  flex-grow: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  word-break: break-word;
  line-height: 1.4;
}

.carousel-arrow {
  width: 40px;
  height: 40px;
  background: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
  color: #1890ff;
  font-size: 16px;
  z-index: 10;
  transition: all 0.3s ease;
  cursor: pointer;
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
}

.carousel-arrow-prev {
  left: -20px;
}

.carousel-arrow-next {
  right: -20px;
}

.carousel-arrow:hover {
  background: #1890ff;
  color: white;
  box-shadow: 0 4px 12px rgba(24, 144, 255, 0.3);
}

/* 自定義輪播指示點樣式 */
.image-carousel :deep(.slick-dots) {
  bottom: -5px;
}

.image-carousel :deep(.slick-dots li button) {
  background: #d9d9d9;
  border-radius: 4px;
  width: 8px;
  height: 8px;
}

.image-carousel :deep(.slick-dots li.slick-active button) {
  background: #1890ff;
  width: 24px;
}

/* 移除原有的覆蓋層預覽樣式 */
.preview-overlay {
  display: none;
}

/* 增強輪播圖內圖片懸停效果 */
.carousel-img-wrapper {
  cursor: pointer;
  transition: all 0.3s ease;
  border-radius: 8px;
  position: relative;
}

.img-card {
  display: flex;
  flex-direction: column;
  height: 100%;
  border-radius: 8px;
  overflow: hidden;
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
}

/* 普通懸停效果 */
.carousel-img-wrapper:hover .img-card {
  box-shadow: 0 8px 20px rgba(24, 144, 255, 0.2);
  transform: translateY(-4px);
}

/* 懸停放大效果 */
.carousel-img-wrapper.hovering {
  z-index: 100;
  position: relative;
}

.carousel-img-wrapper.hovering .img-card {
  position: absolute;
  top: -20px;
  left: -20px;
  right: -20px;
  bottom: -20px;
  transform: none;
  box-shadow: 0 12px 28px rgba(0, 0, 0, 0.25);
}

.carousel-img-wrapper.hovering .img-preview {
  height: 75%;
}

.img-preview {
  position: relative;
  padding-top: 75%; /* 4:3 aspect ratio */
  overflow: hidden;
  transition: all 0.3s ease;
}

.img-preview img {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: all 0.3s ease;
}

.carousel-img-wrapper:hover .img-preview img {
  transform: scale(1.08);
}

/* 懸停覆蓋層 */
.hover-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: all 0.3s ease;
}

.hover-overlay :deep(svg) {
  font-size: 32px;
  color: white;
}

.carousel-img-wrapper:hover .hover-overlay {
  opacity: 1;
}

.carousel-img-wrapper.selected .hover-overlay {
  display: none;
}

/* 調整網格佈局，確保有足夠空間放大 */
.carousel-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 24px;
  padding: 24px 0;
  position: relative;
}

/* 調整輪播容器 */
.image-carousel {
  width: 100%;
  padding: 24px;
  background: white;
  overflow: visible;
}

.image-carousel :deep(.slick-list) {
  overflow: visible;
  padding: 20px 0;
}

.image-carousel :deep(.slick-track) {
  display: flex;
  align-items: stretch;
}

/* 示例提示詞樣式 */
.example-prompts {
  margin-top: 12px;
  border-top: 1px dashed #e8e8e8;
  padding-top: 12px;
}

.example-title {
  display: flex;
  align-items: center;
  font-size: 14px;
  font-weight: 500;
  color: #262626;
  margin-bottom: 8px;
}

.example-title :deep(svg) {
  font-size: 14px;
  color: #1890ff;
  margin-right: 6px;
}

.example-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.example-item {
  display: flex;
  align-items: center;
  padding: 6px 12px;
  background: #f0f7ff;
  border: 1px solid #e6f7ff;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 13px;
  color: #1890ff;
}

.example-item:hover {
  background: #e6f7ff;
  border-color: #1890ff;
  transform: translateY(-1px);
  box-shadow: 0 2px 6px rgba(24, 144, 255, 0.15);
}

.example-item :deep(svg) {
  font-size: 14px;
  margin-right: 4px;
  color: #1890ff;
}

/* 示例布局弹窗樣式 */
.example-layout-modal {
  border-radius: 12px;
}

.example-layout-modal :deep(.ant-modal-content) {
  border-radius: 12px;
  overflow: hidden;
}

.example-layout-modal :deep(.ant-modal-header) {
  border-bottom: 1px solid #f0f0f0;
  padding: 16px 24px;
  background: #fafafa;
}

.example-layout-modal :deep(.ant-modal-title) {
  font-size: 18px;
  font-weight: 600;
  color: #262626;
}

.example-layout-content {
  padding: 16px;
}

/* 案例選擇器 */
.example-case-selector {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
}

.selector-label {
  font-weight: 500;
  margin-right: 12px;
  color: #262626;
}

/* 卡片布局样式 */
.example-card {
  height: 380px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
  border-radius: 8px;
  overflow: hidden;
}

.example-card:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
  transform: translateY(-2px);
}

.example-card :deep(.ant-card-head) {
  border-bottom: 1px solid #f0f0f0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.example-card :deep(.ant-card-head-title) {
  color: #fff;
  font-weight: 600;
  font-size: 16px;
}

.card-title-with-action {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
}

.card-title-with-action .copy-btn {
  color: #fff;
  padding: 4px 8px;
  height: auto;
  opacity: 0.9;
}

.card-title-with-action .copy-btn:hover {
  opacity: 1;
  background: rgba(255, 255, 255, 0.1);
}

.example-card-image {
  max-width: 100%;
  max-height: 180px;
  border-radius: 6px;
  object-fit: cover;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  margin-bottom: 12px;
}

.prompt-content {
  max-height: 200px;
  overflow-y: auto;
  margin-bottom: 12px;
}

.prompt-text {
  background: #f8f9fa;
  padding: 12px;
  border-radius: 6px;
  border-left: 4px solid #1890ff;
  margin: 0 !important;
  font-size: 13px;
  line-height: 1.6;
}

.result-content {
  max-height: 200px;
  overflow-y: auto;
  margin-bottom: 12px;
}

.json-result-card {
  background: #282c34;
  color: #abb2bf;
  padding: 12px;
  border-radius: 6px;
  font-family: 'Fira Code', 'Courier New', monospace;
  font-size: 11px;
  line-height: 1.4;
  margin: 0;
  max-height: 180px;
  overflow-y: auto;
}

.markdown-result-card {
  background: #f6f8fa;
  padding: 12px;
  border-radius: 6px;
  border-left: 4px solid #52c41a;
  max-height: 180px;
  overflow-y: auto;
}

.text-result-card {
  background: #f6f8fa;
  padding: 12px;
  border-radius: 6px;
  max-height: 180px;
  overflow-y: auto;
  white-space: pre-wrap;
  font-family: monospace;
  font-size: 12px;
}

.card-description {
  color: #8c8c8c;
  font-size: 12px;
  text-align: center;
  margin-top: 8px;
  font-style: italic;
}

/* 优化的图片样式 */
.example-card-image-small {
  max-width: 100%;
  max-height: 200px;
  border-radius: 6px;
  object-fit: cover;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  margin-bottom: 12px;
}

/* 源图片卡片样式 */
.source-image-card {
  height: 580px;
}

/* 合并内容卡片样式 */
.merged-content-card {
  height: 700px;
  overflow-y: auto;
}

/* 小卡片容器样式 */
.mini-cards-container {
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 20px;
}

/* 小卡片行布局 */
.mini-cards-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 40px;
  height: 280px;
  padding: 0 30px;
}

/* 小卡片包装器 */
.mini-card-wrapper {
  flex: 1;
  height: 100%;
  max-width: 400px;
}

/* 流程箭头样式 */
.flow-arrow {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  background: linear-gradient(135deg, #1890ff 0%, #722ed1 100%);
  border-radius: 50%;
  color: #fff;
  font-size: 20px;
  box-shadow: 0 6px 16px rgba(24, 144, 255, 0.4);
  transition: all 0.3s ease;
  flex-shrink: 0;
  margin: 0 20px;
  position: relative;
}

.flow-arrow:hover {
  transform: scale(1.2);
  box-shadow: 0 8px 20px rgba(24, 144, 255, 0.6);
}

/* 向下箭头容器，放置在阶段2和阶段3之间（右侧） */
.flow-arrow-down-container {
  position: relative;
  width: 100%;
  height: 80px;
  display: flex;
  align-items: center;
  /* 向右偏移，位于阶段2和阶段3之间 */
  justify-content: flex-end;
  padding-right: 25%;
}

.flow-arrow-down {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  background: linear-gradient(135deg, #1890ff 0%, #722ed1 100%);
  border-radius: 50%;
  color: #fff;
  font-size: 20px;
  box-shadow: 0 6px 16px rgba(24, 144, 255, 0.4);
  transition: all 0.3s ease;
  flex-shrink: 0;
  position: relative;
}

.flow-arrow-down:hover {
  transform: scale(1.2);
  box-shadow: 0 8px 20px rgba(24, 144, 255, 0.6);
}

/* 增强的小卡片样式 */
.mini-card {
  background: #fff;
  border: 2px solid #d9d9d9;
  border-radius: 8px;
  height: 100%;
  display: flex;
  flex-direction: column;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.mini-card.enhanced {
  border: 2px solid #1890ff;
  box-shadow: 0 4px 12px rgba(24, 144, 255, 0.15);
}

.mini-card:hover {
  border-color: #722ed1;
  box-shadow: 0 6px 16px rgba(114, 46, 209, 0.2);
  transform: translateY(-2px);
}

.mini-card.enhanced:hover {
  border-color: #722ed1;
  box-shadow: 0 6px 20px rgba(114, 46, 209, 0.25);
}

.mini-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: linear-gradient(135deg, #f0f7ff 0%, #e6f7ff 100%);
  border-bottom: 1px solid #e8e8e8;
  min-height: 40px;
}

.mini-card-title {
  font-size: 14px;
  font-weight: 700;
  color: #262626;
  letter-spacing: 0.3px;
}

.mini-action-btn {
  padding: 2px 6px;
  height: auto;
  color: #1890ff;
  opacity: 0.8;
  border-radius: 4px;
  font-size: 12px;
}

.mini-action-btn:hover {
  opacity: 1;
  background: rgba(24, 144, 255, 0.15);
  transform: scale(1.05);
}

.mini-card-content {
  flex: 1;
  padding: 8px 12px;
  overflow: hidden;
  display: flex;
  align-items: flex-start;
}

.mini-text {
  font-size: 12px;
  color: #666;
  line-height: 1.4;
  margin: 0 !important;
  display: -webkit-box;
  -webkit-line-clamp: 4;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.mini-json-preview {
  font-size: 10px;
  background: #f6f8fa;
  padding: 6px;
  border-radius: 4px;
  color: #666;
  line-height: 1.3;
  font-family: 'Fira Code', Consolas, monospace;
  width: 100%;
  margin: 0;
  border: 1px solid #e1e4e8;
}

.mini-card-footer {
  padding: 6px 10px;
  border-top: 1px solid #f0f0f0;
  background: linear-gradient(135deg, #fafafa 0%, #f0f0f0 100%);
}

.mini-card-footer .render-btn {
  width: 100%;
  height: 28px;
  font-size: 11px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 3px;
  font-weight: 500;
  border-radius: 4px;
  background: linear-gradient(135deg, #1890ff 0%, #722ed1 100%);
  border: none;
  color: #fff;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
  box-shadow: 0 2px 4px rgba(24, 144, 255, 0.2);
}

.mini-card-footer .render-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 8px rgba(24, 144, 255, 0.3);
  background: linear-gradient(135deg, #40a9ff 0%, #9254de 100%);
}

/* 布局網格 */
.example-layout-grid {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 16px;
  margin-bottom: 20px;
  border: 1px solid #f0f0f0;
  border-radius: 8px;
  padding: 16px;
  background: #fafafa;
}

/* 每個區域的樣式 */
.layout-section {
  display: flex;
  flex-direction: column;
  border: 1px solid #e8e8e8;
  border-radius: 8px;
  overflow: hidden;
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.section-title {
  padding: 10px 16px;
  background: #f5f5f5;
  border-bottom: 1px solid #e8e8e8;
  font-weight: 500;
  color: #262626;
  display: flex;
  align-items: center;
}

.section-subtitle {
  font-size: 12px;
  color: #8c8c8c;
  font-weight: normal;
  margin-left: 8px;
}

.copy-btn {
  margin-left: auto;
  padding: 0 4px;
}

.section-content {
  padding: 16px;
  flex-grow: 1;
  min-height: 200px;
  max-height: 300px;
  overflow: auto;
}

/* 圖片區域 */
.image-section {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
}

.example-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/* 提示詞區域 */
.prompt-section {
  font-size: 14px;
  line-height: 1.6;
}

/* 結果區域 */
.result-section {
  font-family: 'Courier New', Courier, monospace;
  font-size: 13px;
}

.json-result {
  margin: 0;
  white-space: pre-wrap;
  color: #333;
}

.markdown-result {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial,
    sans-serif;
}

.markdown-result :deep(h1) {
  font-size: 20px;
  margin-top: 0;
}

.markdown-result :deep(h2) {
  font-size: 16px;
}

.markdown-result :deep(ul) {
  padding-left: 20px;
}

/* 操作按鈕 */
.example-actions {
  display: flex;
  justify-content: center;
  gap: 16px;
  padding: 20px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  margin-top: 16px;
}

.example-actions .ant-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 500;
}

/* 自定義組件樣式 */
.custom-component-modal {
  border-radius: 12px;
}

.custom-component-modal :deep(.ant-modal-content) {
  border-radius: 12px;
  overflow: hidden;
}

.custom-component-content {
  padding: 16px;
}

.placeholder-component {
  background: #f9f9f9;
  border: 1px dashed #d9d9d9;
  border-radius: 8px;
  padding: 20px;
  min-height: 300px;
}

.placeholder-header {
  display: flex;
  align-items: center;
  font-size: 18px;
  font-weight: 600;
  color: #262626;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #f0f0f0;
}

.placeholder-header :deep(svg) {
  font-size: 20px;
  color: #1890ff;
  margin-right: 8px;
}

.placeholder-body {
  font-size: 14px;
  line-height: 1.6;
  color: #595959;
}

.placeholder-body ul {
  padding-left: 20px;
  margin-top: 12px;
}

.placeholder-body li {
  margin-bottom: 8px;
}

.custom-actions {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

/* 場景圖可視化樣式 */
.scene-graph-visualization {
  margin-top: 20px;
  border: 1px solid #e8e8e8;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  background: #fff;
}

.visualization-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: #fafafa;
  border-bottom: 1px solid #f0f0f0;
}

.visualization-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #262626;
}

.visualization-content {
  height: 400px;
  width: 100%;
}

/* 場景圖模態框樣式 */
.scene-graph-modal {
  border-radius: 12px;
}

.scene-graph-modal :deep(.ant-modal-content) {
  border-radius: 12px;
  overflow: hidden;
}

.scene-graph-modal :deep(.ant-modal-header) {
  border-bottom: 1px solid #f0f0f0;
  padding: 16px 24px;
  background: #fafafa;
}

.scene-graph-modal :deep(.ant-modal-body) {
  padding: 0;
}

.scene-graph-content {
  height: 700px;
  width: 100%;
}

.guidance-actions {
  margin-top: 16px;
  display: flex;
  justify-content: flex-start;
  align-items: center;
}

.guidance-text {
  margin-left: 12px;
  font-size: 14px;
  color: #595959;
  font-weight: 500;
}

.guidance-modal-content {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB',
    'Microsoft YaHei', 'Helvetica Neue', Helvetica, Arial, sans-serif, 'Apple Color Emoji',
    'Segoe UI Emoji', 'Segoe UI Symbol';
  font-size: 15px;
  line-height: 1.8;
  color: #262626;
  min-height: 200px;
  max-height: 60vh;
  overflow-y: auto;
  padding: 8px;
}
</style>