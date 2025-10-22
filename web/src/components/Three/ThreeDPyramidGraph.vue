<template>
  <div class="graph-component">
    <div ref="graphContainer" class="graph-container"></div>

    <!-- 圖例組件 -->
    <div class="legend-panel">
      <div class="legend-title">节点层级说明</div>
      <div class="legend-items">
        <div class="legend-item" v-for="item in legendItems" :key="item.level">
          <div class="legend-color" :style="{ backgroundColor: item.color }"></div>
          <span class="legend-text">{{ item.label }}</span>
        </div>
      </div>
    </div>

    <div class="controls-panel">
      <!-- <input
        type="text"
        v-model="searchText"
        class="search-input"
        placeholder="搜索节点名称或关系文字（多个用逗号分隔）"
        @keypress.enter="handleHighlight"
      /> -->
      <!-- <button @click="handleHighlight" class="highlight-button">高亮</button>
      <button @click="handleClear" class="clear-button">清除高亮</button> -->
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js'
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js'
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js'

// 1. 定义组件的 Props
const props = defineProps({
  graphData: {
    type: Object,
    required: true
  },
  layoutConfig: {
    type: Object,
    default: () => ({
      layerHeight: -70,
      horizontalSpacing: 50
    })
  },
  bloomParams: {
    type: Object,
    default: () => ({
      exposure: 1,
      bloomStrength: 1.5,
      bloomThreshold: 0,
      bloomRadius: 0
    })
  },
  nodeRadius: {
    type: Number,
    default: 8
  }
})

// 2. 定义响应式变量和 DOM 引用
const graphContainer = ref(null)
const searchText = ref('')
let sceneGraph = null // 用于存储 SceneGraph 类的实例

// 圖例數據 - 固定前兩層，動態後續層級
const legendItems = ref([
  { level: 1, color: '#e74c3c', label: '第一层 - 事件层' },
  { level: 2, color: '#3498db', label: '第二层 - 区域层（主体区/背景区）' },
  { level: 3, color: '#27ae60', label: '第三层 - 大物层' },
  { level: 4, color: '#f39c12', label: '第四层 - 小物层' },
  { level: 5, color: '#9b59b6', label: '第五层 - 小物层' }
  // { level: 6, color: '#16a085', label: '第六层 - 细节层' },
  // { level: 7, color: '#e67e22', label: '第七层 - 深层细节' },
  // { level: 8, color: '#8e44ad', label: '第八层 - 微细属性' }
])

// 3. 将核心逻辑封装在 onMounted 钩子中，添加延迟初始化
onMounted(() => {
  // 使用 nextTick 和 setTimeout 確保容器完全渲染
  nextTick(() => {
    setTimeout(() => {
      if (
        graphContainer.value &&
        graphContainer.value.clientWidth > 0 &&
        graphContainer.value.clientHeight > 0
      ) {
        initializeSceneGraph()
      } else {
        // 如果容器仍然沒有尺寸，重試
        const checkContainer = () => {
          if (
            graphContainer.value &&
            graphContainer.value.clientWidth > 0 &&
            graphContainer.value.clientHeight > 0
          ) {
            initializeSceneGraph()
          } else {
            setTimeout(checkContainer, 100)
          }
        }
        checkContainer()
      }
    }, 100)
  })
})

const initializeSceneGraph = () => {
  if (!sceneGraph && graphContainer.value) {
    sceneGraph = new SceneGraph(graphContainer.value, {
      nodeRadius: props.nodeRadius,
      bloomParams: props.bloomParams
    })

    if (props.graphData) {
      drawChart()
    }
  }
}

watch(
  () => props.graphData,
  (newData) => {
    if (newData && sceneGraph) {
      console.log('Graph data changed, redrawing chart.')
      updateLegendItems(newData)
      drawChart()
    } else if (newData && !sceneGraph) {
      // 如果有數據但場景圖還沒初始化，嘗試初始化
      updateLegendItems(newData)
      // 检查容器是否准备好
      if (
        graphContainer.value &&
        graphContainer.value.clientWidth > 0 &&
        graphContainer.value.clientHeight > 0
      ) {
        initializeSceneGraph()
      } else {
        console.warn('Container not ready for initialization, will retry')
        // 延迟重试
        setTimeout(() => {
          if (
            graphContainer.value &&
            graphContainer.value.clientWidth > 0 &&
            graphContainer.value.clientHeight > 0
          ) {
            initializeSceneGraph()
          }
        }, 500)
      }
    }
  },
  { deep: true } // 使用深度监听确保对象内部变化也能被捕获
)

// 5. 在组件卸载时清理资源
onUnmounted(() => {
  if (sceneGraph) {
    sceneGraph.destroy()
    sceneGraph = null
  }
})

// --- 辅助函数和类 ---

function drawChart() {
  const processedData = generatePyramidLayout(props.graphData, props.layoutConfig)
  sceneGraph.createChart(processedData)
}

const handleHighlight = () => {
  if (sceneGraph) {
    sceneGraph.searchAndHighlight(searchText.value)
  }
}

const handleClear = () => {
  if (sceneGraph) {
    searchText.value = ''
    sceneGraph.clearHighlights()
  }
}

// 根據實際數據更新圖例項目
const updateLegendItems = (graphData) => {
  if (!graphData || !graphData.nodes) return

  // 獲取所有存在的層級
  const existingLevels = [...new Set(graphData.nodes.map((node) => node.level || 1))].sort(
    (a, b) => a - b
  )

  // 層級標籤映射 - 固定前兩層，動態後續層級
  const levelLabels = {
    1: '第一层 - 事件层',
    2: '第二层 - 区域层（主体区/背景区）',
    3: '第三层 - 大物层',
    4: '第四层 - 小物层',
    5: '第五层 - 小物层'
    // 6: '第六层 - 子属性层',
    // 7: '第七层 - 深层细节',
    // 8: '第八层 - 微细属性',
    // 9: '第九层 - 超细属性',
    // 10: '第十层 - 终极细节'
  }

  // 只顯示存在的層級
  legendItems.value = existingLevels.map((level) => ({
    level,
    color: getNodeColorByLevel(level),
    label: levelLabels[level] || `第${level}層`
  }))
}

/**
 * 文本精靈圖生成函數，支援背景顏色
 */
function createTextSprite(text, options = {}) {
  const {
    fontsize = 48,
    fontface = 'Arial',
    textColor = { r: 255, g: 255, b: 255, a: 1.0 },
    backgroundColor = null // 可選的背景顏色
  } = options

  const canvas = document.createElement('canvas')
  const context = canvas.getContext('2d')
  context.font = `Bold ${fontsize}px ${fontface}`
  const metrics = context.measureText(text)
  const textWidth = metrics.width
  const padding = 8

  canvas.width = textWidth + padding * 2
  canvas.height = fontsize + padding * 2

  // 繪製背景（如果指定）
  if (backgroundColor) {
    context.fillStyle = `rgba(${backgroundColor.r}, ${backgroundColor.g}, ${backgroundColor.b}, ${backgroundColor.a})`
    context.fillRect(0, 0, canvas.width, canvas.height)
  }

  // 繪製文字
  context.font = `Bold ${fontsize}px ${fontface}`
  context.fillStyle = `rgba(${textColor.r}, ${textColor.g}, ${textColor.b}, ${textColor.a})`
  context.textAlign = 'center'
  context.textBaseline = 'middle'
  context.fillText(text, canvas.width / 2, canvas.height / 2)

  const texture = new THREE.Texture(canvas)
  texture.needsUpdate = true
  const spriteMaterial = new THREE.SpriteMaterial({
    map: texture,
    depthTest: false,
    transparent: true
  })
  const sprite = new THREE.Sprite(spriteMaterial)
  sprite.scale.set(canvas.width / 3, canvas.height / 3, 1.0)
  return sprite
}

/**
 * 金字塔布局生成器 - 支持動態層級的智能布局
 */
function generatePyramidLayout(graphData, config) {
  const { nodes, edges } = graphData
  const { layerHeight, horizontalSpacing } = config

  // 根据level字段对节点进行分层
  const layers = []
  const maxLevel = Math.max(...nodes.map((node) => node.level || 1))

  for (let level = 1; level <= maxLevel; level++) {
    const nodesInLevel = nodes.filter((node) => (node.level || 1) === level)
    if (nodesInLevel.length > 0) {
      layers.push(nodesInLevel.map((n) => n.id))
    }
  }

  const nodePositions = new Map()

  // 動態調整布局參數
  const dynamicLayerHeight = layerHeight * (maxLevel > 5 ? 0.8 : 1.0) // 如果層級太多，減少高度
  const dynamicHorizontalSpacing = horizontalSpacing * (maxLevel > 5 ? 0.7 : 1.0) // 如果層級太多，減少水平間距

  layers.forEach((layer, layerIndex) => {
    const numNodesInLayer = layer.length
    // 動態調整半徑，避免高層級過於分散
    const layerRadius = layerIndex > 0 ? Math.min(layerIndex * dynamicHorizontalSpacing, 200) : 0

    layer.forEach((nodeId, nodeIndex) => {
      let angle, x, y, z

      if (numNodesInLayer === 1) {
        // 單個節點居中
        x = 0
        y = layerIndex * dynamicLayerHeight
        z = 0
      } else if (numNodesInLayer === 2) {
        // 兩個節點對稱分布
        angle = nodeIndex * Math.PI
        x = layerRadius * Math.cos(angle)
        y = layerIndex * dynamicLayerHeight
        z = layerRadius * Math.sin(angle)
      } else {
        // 多個節點圓形分布
        angle = ((2 * Math.PI) / numNodesInLayer) * nodeIndex
        x = layerRadius * Math.cos(angle)
        y = layerIndex * dynamicLayerHeight
        z = layerRadius * Math.sin(angle)
      }

      nodePositions.set(nodeId, { x, y, z })
    })
  })

  const positionedNodes = nodes.map((node) => ({
    ...node,
    name: node.id, // 使用id作為顯示名稱
    position: nodePositions.get(node.id) || { x: 0, y: 0, z: 0 },
    // 根據level設置不同的顏色
    color: getNodeColorByLevel(node.level || 1)
  }))

  return { nodes: positionedNodes, edges }
}

/**
 * 根據節點層級返回顏色 - 固定前兩層，動態後續層級分色
 */
function getNodeColorByLevel(level) {
  const levelColorMap = {
    1: '#e74c3c', // 深紅色 - 第一層（事件層）
    2: '#3498db', // 深藍色 - 第二層（區域層：主體區/背景區）
    3: '#27ae60', // 深綠色 - 第三層（對象層）
    4: '#f39c12', // 深橙色 - 第四層（細節層）
    5: '#9b59b6', // 深紫色 - 第五層（屬性層）
    6: '#16a085', // 深青色 - 第六層（子屬性層）
    7: '#e67e22', // 深橙色 - 第七層（深層細節）
    8: '#8e44ad', // 深紫色 - 第八層（微細屬性）
    9: '#2ecc71', // 深綠色 - 第九層（超細屬性）
    10: '#e74c3c', // 深紅色 - 第十層（終極細節）
    default: '#34495e' // 深灰色 - 默認
  }

  // 如果層級超過10，使用循環顏色
  if (level > 10) {
    const colors = [
      '#e74c3c',
      '#3498db',
      '#27ae60',
      '#f39c12',
      '#9b59b6',
      '#16a085',
      '#e67e22',
      '#8e44ad'
    ]
    return colors[(level - 1) % colors.length]
  }

  return levelColorMap[level] || levelColorMap.default
}

/**
 * 將英文關係轉換為中文顯示文本
 */
function getRelationshipDisplayText(relationship) {
  const relationshipMap = {
    contains: '包含',
    interacts_with: '互動',
    wears: '穿著',
    holds: '拿著',
    hugs: '抱著',
    sits_on: '坐在',
    stands_on: '站在',
    in_front_of: '前面',
    behind: '後面',
    next_to: '旁邊',
    above: '上方',
    below: '下方',
    near: '附近',
    far_from: '遠離',
    connects_to: '連接',
    supports: '支撐',
    covers: '覆蓋',
    inside: '內部',
    left_of: '左側',
    right_of: '右側',
    has_part: '組成',
    part_of: '屬於',
    on_top_of: '在上方',
    under: '在下方'
  }
  return relationshipMap[relationship] || relationship
}

/**
 * 核心场景图类 (大部分逻辑保持不变, 构造函数和销毁函数有调整)
 */
class SceneGraph {
  constructor(container, options = {}) {
    this.container = container
    this.nodeRadius = options.nodeRadius || 8
    this.bloomParams = options.bloomParams || {}

    // --- State properties ---
    this.originalNodeColors = new Map()
    this.originalEdgeColors = new Map()
    this.nodeMeshes = new Map()
    this.edgeArrows = new Map()
    this.glowingObjects = new Set()
    this.nonGlowingObjects = new Set()
    this.highlightedObjects = new Set()
    this.baseHighlightColor = new THREE.Color(0x00ff00)
    this.animationFrameId = null

    // --- 悬停交互相关 ---
    this.relationshipLabels = new Map() // 存储关系标签
    this.nodeTooltips = new Map() // 存储节点提示框
    this.invisibleEdgeLines = new Map() // 存储不可见的粗线段用于检测
    this.raycaster = new THREE.Raycaster()
    this.mouse = new THREE.Vector2()
    this.hoveredObject = null
    this.currentHoveredEdgeId = null // 当前悬停的边线ID
    this.currentHoveredNodeId = null // 当前悬停的节点ID

    this.init()
  }

  init() {
    // 檢查容器尺寸，使用更保守的默认值
    const width = Math.max(this.container.clientWidth || 800, 400)
    const height = Math.max(this.container.clientHeight || 600, 300)

    if (this.container.clientWidth === 0 || this.container.clientHeight === 0) {
      console.warn('Container has zero dimensions, using fallback size:', { width, height })
    }

    // 额外检查，确保尺寸有效
    if (width <= 0 || height <= 0) {
      console.error('Invalid container dimensions, aborting WebGL initialization')
      return
    }

    this.scene = new THREE.Scene()
    // 設置白色背景
    this.scene.background = new THREE.Color(0xffffff)
    this.camera = new THREE.PerspectiveCamera(75, width / height, 0.1, 2000)
    this.camera.position.set(0, -80, 250)

    this.renderer = new THREE.WebGLRenderer({
      antialias: true,
      alpha: true,
      preserveDrawingBuffer: true
    })
    this.renderer.setSize(width, height)
    this.renderer.setPixelRatio(window.devicePixelRatio)
    this.container.appendChild(this.renderer.domElement)

    this.controls = new OrbitControls(this.camera, this.renderer.domElement)
    this.controls.enableDamping = true
    this.controls.target.set(0, -100, 0)

    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6)
    this.scene.add(ambientLight)
    const directionalLight = new THREE.DirectionalLight(0xffffff, 1)
    directionalLight.position.set(50, 50, 50)
    this.scene.add(directionalLight)

    this.composer = new EffectComposer(this.renderer)
    this.renderPass = new RenderPass(this.scene, this.camera)
    this.composer.addPass(this.renderPass)

    this.bloomPass = new UnrealBloomPass(
      new THREE.Vector2(width, height),
      this.bloomParams.bloomStrength,
      this.bloomParams.bloomRadius,
      this.bloomParams.bloomThreshold
    )
    this.composer.addPass(this.bloomPass)

    // 添加鼠标事件监听
    this.renderer.domElement.addEventListener('mousemove', this.onMouseMove)
    this.renderer.domElement.addEventListener('mouseleave', this.onMouseLeave)

    window.addEventListener('resize', this.onWindowResize)
    this.animate()
  }

  // 使用箭头函数确保 `this` 指向类实例
  onWindowResize = () => {
    if (!this.container || !this.renderer || !this.camera || !this.composer) {
      return
    }

    const width = Math.max(this.container.clientWidth || 400, 1)
    const height = Math.max(this.container.clientHeight || 300, 1)

    // 防止除零错误
    if (width <= 0 || height <= 0) {
      console.warn('Invalid resize dimensions, skipping resize')
      return
    }

    this.camera.aspect = width / height
    this.camera.updateProjectionMatrix()
    this.renderer.setSize(width, height)
    this.composer.setSize(width, height)
  }

  // 鼠标移动事件处理
  onMouseMove = (event) => {
    const rect = this.renderer.domElement.getBoundingClientRect()
    this.mouse.x = ((event.clientX - rect.left) / rect.width) * 2 - 1
    this.mouse.y = -((event.clientY - rect.top) / rect.height) * 2 + 1

    this.raycaster.setFromCamera(this.mouse, this.camera)

    // 增加射线检测的阈值，提高连线检测精度
    this.raycaster.params.Line.threshold = 5 // 增加线段检测范围
    this.raycaster.params.Points.threshold = 5 // 增加点检测范围

    const intersects = this.raycaster.intersectObjects(this.graphGroup.children, true)

    if (intersects.length > 0) {
      // 优先检测边线对象
      let targetObject = null
      let edgeObject = null

      for (let intersect of intersects) {
        const obj = intersect.object

        // 检查是否是边线相关对象
        if (this.isEdgeRelatedObject(obj)) {
          edgeObject = obj
          break
        }

        // 如果没有边线对象，记录第一个节点对象
        if (!targetObject && obj.userData && obj.userData.type === 'node') {
          targetObject = obj
        }
      }

      // 优先处理边线对象，其次处理节点对象
      this.handleObjectHover(edgeObject || targetObject || intersects[0].object)
    } else {
      this.clearHover()
    }
  }

  // 检查对象是否与边线相关
  isEdgeRelatedObject(object) {
    // 直接是ArrowHelper
    if (object.userData && object.userData.type === 'edge') {
      return true
    }

    // ArrowHelper的子组件（line或cone）
    if (object.parent && object.parent.isArrowHelper) {
      return true
    }

    // 检查对象的父级是否是边线
    if (object.parent && object.parent.userData && object.parent.userData.type === 'edge') {
      return true
    }

    // 检查是否是Line或BufferGeometry（箭头的线段部分）
    if (
      (object.isLine || object.geometry.isBufferGeometry) &&
      object.parent &&
      object.parent.isArrowHelper
    ) {
      return true
    }

    return false
  }

  // 鼠标离开事件处理
  onMouseLeave = () => {
    this.clearHover()
  }

  // 处理对象悬停
  handleObjectHover(object) {
    if (!object) {
      this.clearHover()
      return
    }

    this.hoveredObject = object

    // 首先尝试识别边线对象
    const edgeId = this.getEdgeIdFromObject(object)
    if (edgeId) {
      // 如果是同一条边线，保持显示状态
      if (this.currentHoveredEdgeId === edgeId) {
        return // 同一条边线，不需要重复处理
      }

      // 切换到新的边线
      this.clearHover()
      this.currentHoveredEdgeId = edgeId

      const label = this.relationshipLabels.get(edgeId)
      if (label) {
        label.visible = true
        console.log(`显示边线标签: ${edgeId}`)
      }
      return
    }

    // 如果不是边线对象，检查是否是节点
    const nodeId = object.userData && object.userData.type === 'node' ? object.userData.id : null
    if (nodeId) {
      // 如果是同一个节点，保持显示状态
      if (this.currentHoveredNodeId === nodeId) {
        return // 同一个节点，不需要重复处理
      }

      // 切换到新的节点
      this.clearHover()
      this.currentHoveredNodeId = nodeId

      const tooltip = this.nodeTooltips.get(nodeId)
      if (tooltip) {
        tooltip.visible = true
        console.log(`显示节点提示: ${nodeId}`)
      }
      return
    }

    // 如果既不是边线也不是节点，清除所有悬停效果
    this.clearHover()
  }

  // 从对象获取边线ID的统一方法
  getEdgeIdFromObject(object) {
    // 优先检查不可见的检测圆柱体
    if (object.userData && object.userData.type === 'invisible-edge') {
      return object.userData.edgeId
    }

    // 直接是ArrowHelper对象
    if (object.userData && object.userData.type === 'edge') {
      return object.userData.id
    }

    // ArrowHelper的子组件（line或cone）
    if (
      object.parent &&
      object.parent.isArrowHelper &&
      object.parent.userData &&
      object.parent.userData.type === 'edge'
    ) {
      return object.parent.userData.id
    }

    // 检查对象的父级是否是边线
    if (object.parent && object.parent.userData && object.parent.userData.type === 'edge') {
      return object.parent.userData.id
    }

    // 递归检查更上层的父级（处理复杂的层级结构）
    let parent = object.parent
    while (parent) {
      if (parent.userData && parent.userData.type === 'edge') {
        return parent.userData.id
      }
      if (parent.isArrowHelper && parent.userData && parent.userData.type === 'edge') {
        return parent.userData.id
      }
      parent = parent.parent
    }

    return null
  }

  // 清除悬停效果
  clearHover() {
    // 清理状态记录
    this.hoveredObject = null
    this.currentHoveredEdgeId = null
    this.currentHoveredNodeId = null

    // 隐藏所有关系标签
    this.relationshipLabels.forEach((label) => {
      label.visible = false
    })

    // 隐藏所有节点提示框
    this.nodeTooltips.forEach((tooltip) => {
      tooltip.visible = false
    })
  }

  // 创建节点提示框
  createNodeTooltip(node) {
    // 构建提示框文本
    let tooltipText = `节点: ${node.name || node.id}\n`

    if (node.type) {
      tooltipText += `类型: ${node.type}\n`
    }

    if (node.level) {
      tooltipText += `层级: 第${node.level}层\n`
    }

    if (node.color) {
      tooltipText += `颜色: ${node.color}\n`
    }

    // 添加其他属性
    const excludeKeys = ['id', 'name', 'type', 'level', 'color', 'position']
    Object.keys(node).forEach((key) => {
      if (!excludeKeys.includes(key) && node[key] !== undefined && node[key] !== null) {
        tooltipText += `${key}: ${node[key]}\n`
      }
    })

    const tooltip = createTextSprite(tooltipText.trim(), {
      fontsize: 12,
      textColor: { r: 255, g: 255, b: 255, a: 1.0 }, // 白色文字
      backgroundColor: { r: 0, g: 0, b: 0, a: 0.8 } // 半透明黑色背景
    })

    tooltip.userData = {
      type: 'node-tooltip',
      nodeId: node.id
    }

    return tooltip
  }

  createChart(graphData) {
    const { nodes, edges } = graphData

    // Clear previous graph elements
    if (this.graphGroup) {
      this.scene.remove(this.graphGroup)
      this.graphGroup.traverse((object) => {
        if (object.geometry) object.geometry.dispose()
        if (object.material) {
          if (Array.isArray(object.material)) {
            object.material.forEach((material) => material.dispose())
          } else {
            object.material.dispose()
          }
        }
        if (object.texture) object.texture.dispose()
      })
    }

    this.graphGroup = new THREE.Group()
    this.scene.add(this.graphGroup)

    this.nodeMeshes.clear()
    this.edgeArrows.clear()
    this.originalNodeColors.clear()
    this.originalEdgeColors.clear()
    this.glowingObjects.clear()
    this.nonGlowingObjects.clear()
    this.highlightedObjects.clear()
    this.relationshipLabels.clear()
    this.nodeTooltips.clear()
    this.invisibleEdgeLines.clear()

    // 清理悬停状态
    this.hoveredObject = null
    this.currentHoveredEdgeId = null
    this.currentHoveredNodeId = null

    this.graphNodes = nodes
    this.graphEdges = edges

    nodes.forEach((node) => {
      const position = new THREE.Vector3(node.position.x, node.position.y, node.position.z)
      const color = new THREE.Color(node.color || '#ffffff')
      const geometry = new THREE.SphereGeometry(this.nodeRadius, 32, 16)
      const material = new THREE.MeshBasicMaterial({
        color: color,
        wireframe: true
      })

      const nodeMesh = new THREE.Mesh(geometry, material)
      nodeMesh.position.copy(position)
      // 扩展节点用户数据，包含详细信息
      nodeMesh.userData = {
        id: node.id,
        type: 'node',
        nodeData: node // 保存完整的节点数据
      }
      this.graphGroup.add(nodeMesh)
      this.nodeMeshes.set(node.id, nodeMesh)
      this.originalNodeColors.set(node.id, color.getHex())
      this.nonGlowingObjects.add(nodeMesh)

      const text = createTextSprite(node.name, {
        fontsize: 32,
        textColor: { r: 0, g: 0, b: 0, a: 1.0 } // 黑色文字
      })
      text.position.set(position.x + this.nodeRadius, position.y + this.nodeRadius, position.z)
      this.graphGroup.add(text)
      this.nonGlowingObjects.add(text)

      // 创建节点详细信息提示框（初始隐藏）
      const nodeTooltip = this.createNodeTooltip(node)
      nodeTooltip.position.copy(position)
      nodeTooltip.position.y += this.nodeRadius + 15 // 位置在节点上方
      nodeTooltip.visible = false // 初始隐藏
      this.graphGroup.add(nodeTooltip)
      this.nodeTooltips.set(node.id, nodeTooltip)
    })

    edges.forEach((edge) => {
      const sourceNode = this.nodeMeshes.get(edge.source)
      const targetNode = this.nodeMeshes.get(edge.target)
      if (!sourceNode || !targetNode) return

      const startPoint = sourceNode.position
      const endPoint = targetNode.position
      const direction = new THREE.Vector3().subVectors(endPoint, startPoint).normalize()
      const distance = startPoint.distanceTo(endPoint)
      const arrowLength = distance - this.nodeRadius * 2
      if (arrowLength <= 0) return

      const newStartPoint = new THREE.Vector3().addVectors(
        startPoint,
        direction.clone().multiplyScalar(this.nodeRadius)
      )
      const hexColor = new THREE.Color(edge.color || '#2c3e50').getHex() // 深灰色箭頭
      const arrowHelper = new THREE.ArrowHelper(
        direction,
        newStartPoint,
        arrowLength,
        hexColor,
        8,
        4
      )
      arrowHelper.userData = {
        id: `${edge.source}-${edge.target}`,
        type: 'edge',
        source: edge.source,
        target: edge.target,
        edgeData: edge // 保存完整的边线数据
      }

      this.graphGroup.add(arrowHelper)
      this.edgeArrows.set(arrowHelper.userData.id, arrowHelper)
      this.originalEdgeColors.set(arrowHelper.userData.id, hexColor)
      this.nonGlowingObjects.add(arrowHelper.line)
      this.nonGlowingObjects.add(arrowHelper.cone)

      // 添加關係標籤到邊線中間（初始隐藏）
      if (edge.relationship || edge.relationshipText) {
        // 優先使用JSON中的relationshipText，如果沒有則使用自動轉換
        const relationshipText =
          edge.relationshipText || getRelationshipDisplayText(edge.relationship)
        const midPoint = new THREE.Vector3().addVectors(startPoint, endPoint).multiplyScalar(0.5)

        const relationshipLabel = createTextSprite(relationshipText, {
          fontsize: 14,
          textColor: { r: 255, g: 255, b: 255, a: 1.0 }, // 白色文字
          backgroundColor: { r: 255, g: 69, b: 0, a: 0.9 } // 鮮艷的橙紅色背景
        })

        relationshipLabel.position.copy(midPoint)
        // 讓標籤稍微偏移，避免與箭頭重疊
        relationshipLabel.position.y += 5
        relationshipLabel.userData = {
          id: `label-${edge.source}-${edge.target}`,
          type: 'relationship-label',
          edgeId: arrowHelper.userData.id,
          relationshipText: relationshipText // 存儲顯示的文字，用於搜索
        }
        relationshipLabel.visible = false // 初始隐藏

        this.graphGroup.add(relationshipLabel)
        this.nonGlowingObjects.add(relationshipLabel)
        // 存储关系标签以便后续控制显示/隐藏
        this.relationshipLabels.set(arrowHelper.userData.id, relationshipLabel)
      }

      // 创建不可见的粗线段用于更好的鼠标检测
      const invisibleLineGeometry = new THREE.BufferGeometry().setFromPoints([startPoint, endPoint])
      const invisibleLineMaterial = new THREE.LineBasicMaterial({
        color: 0xff0000,
        transparent: true,
        opacity: 0, // 完全透明
        linewidth: 20 // 粗线段（注意：在大多数系统上linewidth>1可能不生效，但我们用其他方法）
      })

      // 创建粗的圆柱体作为检测区域
      const cylinderDistance = startPoint.distanceTo(endPoint)
      const cylinderGeometry = new THREE.CylinderGeometry(8, 8, cylinderDistance, 8) // 半径8的圆柱体
      const cylinderMaterial = new THREE.MeshBasicMaterial({
        color: 0xff0000,
        transparent: true,
        opacity: 0, // 完全透明
        visible: false // 不可见但可以检测
      })

      const invisibleCylinder = new THREE.Mesh(cylinderGeometry, cylinderMaterial)

      // 设置圆柱体的位置和旋转
      const midPoint = new THREE.Vector3().addVectors(startPoint, endPoint).multiplyScalar(0.5)
      invisibleCylinder.position.copy(midPoint)

      // 计算旋转使圆柱体对齐到两点之间
      const cylinderDirection = new THREE.Vector3().subVectors(endPoint, startPoint).normalize()
      const axis = new THREE.Vector3(0, 1, 0) // 圆柱体默认方向
      const quaternion = new THREE.Quaternion().setFromUnitVectors(axis, cylinderDirection)
      invisibleCylinder.setRotationFromQuaternion(quaternion)

      // 设置用户数据用于识别
      invisibleCylinder.userData = {
        type: 'invisible-edge',
        edgeId: arrowHelper.userData.id,
        source: edge.source,
        target: edge.target
      }

      this.graphGroup.add(invisibleCylinder)
      this.invisibleEdgeLines.set(arrowHelper.userData.id, invisibleCylinder)
    })
  }

  // --- 高亮和辉光方法 (保持不变) ---
  darkenNonGlowingObjects() {
    this.nonGlowingObjects.forEach((obj) => {
      if (obj.material) {
        if (!obj.userData.originalMaterial) {
          obj.userData.originalMaterial = obj.material
        }
        obj.material = new THREE.MeshBasicMaterial({ color: 0x000000 })
      }
    })
  }

  restoreOriginalMaterials() {
    this.nonGlowingObjects.forEach((obj) => {
      if (obj.userData.originalMaterial) {
        obj.material = obj.userData.originalMaterial
        delete obj.userData.originalMaterial
      }
    })
  }

  highlightObject(object, highlightColor) {
    let objForGlowing = null
    if (object.isMesh && object.userData.type === 'node') {
      if (!this.originalNodeColors.has(object.userData.id)) {
        this.originalNodeColors.set(object.userData.id, object.material.color.getHex())
      }
      object.material.color.set(highlightColor)
      object.material.color.multiplyScalar(2.0)
      objForGlowing = object
    } else if (object.isArrowHelper && object.userData.type === 'edge') {
      if (!this.originalEdgeColors.has(object.userData.id)) {
        this.originalEdgeColors.set(object.userData.id, object.line.material.color.getHex())
      }
      object.line.material.color.set(highlightColor)
      object.line.material.color.multiplyScalar(2.0)
      object.cone.material.color.set(highlightColor)
      object.cone.material.color.multiplyScalar(2.0)
      objForGlowing = [object.line, object.cone]
    }

    if (objForGlowing) {
      if (Array.isArray(objForGlowing)) {
        objForGlowing.forEach((o) => {
          this.nonGlowingObjects.delete(o)
          this.glowingObjects.add(o)
        })
      } else {
        this.nonGlowingObjects.delete(objForGlowing)
        this.glowingObjects.add(objForGlowing)
      }
    }
    this.highlightedObjects.add(object)
  }

  resetObjectColor(object) {
    let objForGlowing = null
    if (object.isMesh && object.userData.type === 'node') {
      const originalColor = this.originalNodeColors.get(object.userData.id)
      if (originalColor !== undefined) {
        object.material.color.set(originalColor)
      }
      objForGlowing = object
    } else if (object.isArrowHelper && object.userData.type === 'edge') {
      const originalColor = this.originalEdgeColors.get(object.userData.id)
      if (originalColor !== undefined) {
        object.line.material.color.set(originalColor)
        object.cone.material.color.set(originalColor)
      }
      objForGlowing = [object.line, object.cone]
    }
    if (objForGlowing) {
      if (Array.isArray(objForGlowing)) {
        objForGlowing.forEach((o) => {
          this.glowingObjects.delete(o)
          this.nonGlowingObjects.add(o)
        })
      } else {
        this.glowingObjects.delete(objForGlowing)
        this.nonGlowingObjects.add(objForGlowing)
      }
    }
    this.highlightedObjects.delete(object)
  }

  clearHighlights() {
    Array.from(this.highlightedObjects).forEach((obj) => {
      this.resetObjectColor(obj)
    })
    this.highlightedObjects.clear()
  }

  searchAndHighlight(namesToSearchStr) {
    this.clearHighlights()
    const highlightColor = this.baseHighlightColor
    const searchTerms = namesToSearchStr
      .split(',')
      .map((term) => term.trim().toLowerCase())
      .filter((term) => term !== '')

    if (searchTerms.length === 0) return

    const foundNodeIds = new Set()
    const foundEdgeIds = new Set()

    // 搜索節點
    searchTerms.forEach((term) => {
      const foundNode = this.graphNodes.find(
        (node) => node.name.toLowerCase() === term || node.id.toLowerCase() === term
      )
      if (foundNode) {
        const nodeMesh = this.nodeMeshes.get(foundNode.id)
        if (nodeMesh) {
          this.highlightObject(nodeMesh, highlightColor)
          foundNodeIds.add(foundNode.id)
        }
      }
    })

    // 搜索關係文字
    searchTerms.forEach((term) => {
      this.graphEdges.forEach((edge) => {
        const relationshipText =
          edge.relationshipText || getRelationshipDisplayText(edge.relationship)
        if (relationshipText && relationshipText.toLowerCase().includes(term)) {
          const edgeId = `${edge.source}-${edge.target}`
          const edgeArrow = this.edgeArrows.get(edgeId)
          if (edgeArrow) {
            this.highlightObject(edgeArrow, highlightColor)
            foundEdgeIds.add(edgeId)
            // 同時高亮相關的節點
            foundNodeIds.add(edge.source)
            foundNodeIds.add(edge.target)
            const sourceNode = this.nodeMeshes.get(edge.source)
            const targetNode = this.nodeMeshes.get(edge.target)
            if (sourceNode) this.highlightObject(sourceNode, highlightColor)
            if (targetNode) this.highlightObject(targetNode, highlightColor)
          }
        }
      })
    })

    // 高亮相連的邊
    this.graphEdges.forEach((edge) => {
      if (
        foundNodeIds.has(edge.source) &&
        foundNodeIds.has(edge.target) &&
        !foundEdgeIds.has(`${edge.source}-${edge.target}`)
      ) {
        const edgeId = `${edge.source}-${edge.target}`
        const edgeArrow = this.edgeArrows.get(edgeId)
        if (edgeArrow) {
          this.highlightObject(edgeArrow, highlightColor)
        }
      }
    })
  }

  animate = () => {
    this.animationFrameId = requestAnimationFrame(this.animate)
    this.controls.update()

    this.darkenNonGlowingObjects()
    this.composer.render()
    this.restoreOriginalMaterials()

    // 最终渲染以确保所有内容（包括非辉光对象和文本）都正确显示
    this.renderer.render(this.scene, this.camera)
  }

  // --- 新增销毁方法 ---
  destroy() {
    console.log('Destroying SceneGraph instance.')
    // 停止动画循环
    if (this.animationFrameId) {
      cancelAnimationFrame(this.animationFrameId)
    }
    // 移除事件监听
    window.removeEventListener('resize', this.onWindowResize)
    if (this.renderer && this.renderer.domElement) {
      this.renderer.domElement.removeEventListener('mousemove', this.onMouseMove)
      this.renderer.domElement.removeEventListener('mouseleave', this.onMouseLeave)
    }

    // 释放 Three.js 资源
    if (this.graphGroup) {
      this.scene.remove(this.graphGroup)
      this.graphGroup.traverse((object) => {
        if (object.geometry) object.geometry.dispose()
        if (object.material) {
          if (Array.isArray(object.material)) {
            object.material.forEach((material) => material.dispose())
          } else {
            object.material.dispose()
          }
        }
        if (object.texture) object.texture.dispose()
      })
    }
    this.renderer.dispose()

    // 从 DOM 中移除 canvas
    if (this.renderer.domElement.parentElement) {
      this.renderer.domElement.parentElement.removeChild(this.renderer.domElement)
    }
  }
}
</script>

<style scoped>
/* 所有的 CSS 样式都从原 HTML 文件中复制到这里 */
.graph-component {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  background-color: #222;
  color: #eee;
  overflow: hidden;
}

.graph-container {
  flex-grow: 1;
  width: 100%;
  background-color: #f8f9fa;
  position: relative;
}

.controls-panel {
  width: 100%;
  padding: 15px;
  background-color: #333;
  box-shadow: 0 -2px 10px rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}

.search-input {
  padding: 8px 12px;
  border: 1px solid #555;
  border-radius: 4px;
  background-color: #444;
  color: #eee;
  font-size: 1em;
  width: 350px;
  outline: none;
}

.search-input::placeholder {
  color: #bbb;
}

.highlight-button,
.clear-button {
  padding: 8px 15px;
  background-color: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 1em;
  transition: background-color 0.2s ease;
}

.highlight-button:hover,
.clear-button:hover {
  background-color: #0056b3;
}

.clear-button {
  background-color: #dc3545;
}

.clear-button:hover {
  background-color: #c82333;
}

/* 圖例樣式 */
.legend-panel {
  position: absolute;
  top: 20px;
  right: 20px;
  background-color: rgba(255, 255, 255, 0.95);
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 15px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  z-index: 1000;
  min-width: 200px;
  backdrop-filter: blur(10px);
}

.legend-title {
  font-size: 14px;
  font-weight: bold;
  color: #333;
  margin-bottom: 10px;
  text-align: center;
  border-bottom: 1px solid #eee;
  padding-bottom: 8px;
}

.legend-items {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.legend-color {
  width: 16px;
  height: 16px;
  border-radius: 50%;
  border: 2px solid #fff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
  flex-shrink: 0;
}

.legend-text {
  font-size: 12px;
  color: #555;
  font-weight: 500;
}
</style>