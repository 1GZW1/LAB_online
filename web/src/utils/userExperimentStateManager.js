/**
 * 用户实验状态管理工具类（支持多用户隔离）
 * 每个用户的数据独立存储，互不干扰
 */

// 从 localStorage 或其他地方获取当前用户信息
const getCurrentUser = () => {
  try {
    // 尝试从 localStorage 获取用户信息
    const userInfo = localStorage.getItem('user_info')
    if (userInfo) {
      const user = JSON.parse(userInfo)
      return {
        userId: user.user_id || user.id,
        username: user.username
      }
    }

    // 尝试从 sessionStorage 获取
    const sessionUser = sessionStorage.getItem('user_info')
    if (sessionUser) {
      const user = JSON.parse(sessionUser)
      return {
        userId: user.user_id || user.id,
        username: user.username
      }
    }

    // 如果没有用户信息，返回游客模式
    console.warn('[UserExperimentState] 未找到用户信息，使用游客模式')
    return {
      userId: 'guest',
      username: 'Guest'
    }
  } catch (error) {
    console.error('[UserExperimentState] 获取用户信息失败:', error)
    return {
      userId: 'guest',
      username: 'Guest'
    }
  }
}

// 生成用户专属的 storage key
const getUserStorageKey = (baseKey) => {
  const user = getCurrentUser()
  return `user_${user.userId}_${baseKey}`
}

// 生成用户专属的 sessionId
const generateUserSessionId = () => {
  const user = getCurrentUser()
  const timestamp = Date.now()
  const random = Math.random().toString(36).substring(2, 8)
  return `${user.userId}_${timestamp}_${random}`
}

// 存储键配置（会自动添加用户ID前缀）
const BASE_STORAGE_KEYS = {
  // 基础信息
  SELECTED_IMAGE_PATH: 'lab_selected_image_path',
  SELECTED_IMAGE_ID: 'lab_selected_image_id',
  SELECTED_IMAGE_DESCRIPTION: 'lab_selected_image_description',

  // 实验会话
  EXPERIMENT_SESSION_ID: 'lab_experiment_session_id',
  EXPERIMENT_START_TIME: 'lab_experiment_start_time',

  // Step3 状态
  STAGE_OBJECTS: 'lab_stage_objects',
  STAGE_DESCRIPTIONS: 'lab_stage_descriptions',
  PROMPT_INPUTS: 'lab_prompt_inputs',
  IMAGE_DESCRIPTION: 'lab_image_description',

  // Step4 状态
  GENERATION_RESULTS: 'lab_generation_results',
  SCENE_GRAPH_DATA: 'lab_scene_graph_data',
  SCENE_JSON_URL: 'lab_scene_json_url',
  CURRENT_VISUALIZATION: 'lab_current_visualization',
  VIEW_MODE: 'lab_view_mode',
  FINAL_3D_SCENE_GRAPH: 'lab_final_3d_scene_graph',
  CACHED_SESSION_ID: 'lab_cached_session_id',

  // Step5 状态
  PLAN_LIST: 'lab_plan_list',
  EXECUTION_STEPS: 'lab_execution_steps',
  EVALUATION_RESULT: 'lab_evaluation_result',
  GENERATED_SCENE_GRAPH: 'lab_generated_scene_graph',
  STANDARD_SCENE_GRAPH: 'lab_standard_scene_graph',

  // 通用状态
  CURRENT_STEP: 'lab_current_step',
  LAST_UPDATE_TIME: 'lab_last_update_time'
}

class UserExperimentStateManager {
  constructor() {
    this.listeners = new Map()
    this.currentUser = getCurrentUser()
    this.currentSessionId = null
    this.initEventListeners()
    console.log('[UserExperimentState] 初始化完成，当前用户:', this.currentUser)
  }

  // 初始化事件监听器
  initEventListeners() {
    // 监听页面刷新前的保存事件
    window.addEventListener('beforeunload', () => {
      this.saveCurrentState()
    })

    // 监听页面可见性变化
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) {
        this.saveCurrentState()
      }
    })

    // 监听用户登录/登出事件
    window.addEventListener('user_login', (event) => {
      console.log('[UserExperimentState] 检测到用户登录，重新初始化')
      this.currentUser = getCurrentUser()
      this.clearAllData() // 清除之前用户的数据
    })

    window.addEventListener('user_logout', () => {
      console.log('[UserExperimentState] 检测到用户登出，清除数据')
      this.clearAllData()
      this.currentUser = { userId: 'guest', username: 'Guest' }
    })
  }

  // 获取用户专属的存储键
  getStorageKey(baseKey) {
    return getUserStorageKey(baseKey)
  }

  // 创建新的实验会话
  createNewSession() {
    const sessionId = generateUserSessionId()
    const startTime = new Date().toISOString()

    this.currentSessionId = sessionId
    localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.EXPERIMENT_SESSION_ID), sessionId)
    localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.EXPERIMENT_START_TIME), startTime)

    console.log('[UserExperimentState] 创建新会话:', sessionId)
    return sessionId
  }

  // 获取当前会话ID
  getCurrentSessionId() {
    if (!this.currentSessionId) {
      const saved = localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.EXPERIMENT_SESSION_ID))
      this.currentSessionId = saved || this.createNewSession()
    }
    return this.currentSessionId
  }

  // 获取当前用户信息
  getCurrentUser() {
    return this.currentUser
  }

  // 保存当前状态
  saveCurrentState() {
    try {
      const timestamp = Date.now()
      localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.LAST_UPDATE_TIME), timestamp.toString())
      console.log('[UserExperimentState] 状态已保存，用户:', this.currentUser.username, '时间戳:', timestamp)
    } catch (error) {
      console.error('[UserExperimentState] 保存状态失败:', error)
    }
  }

  // 保存选中的图片信息
  saveSelectedImage(imagePath, imageId = null, description = null) {
    try {
      if (imagePath) {
        localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.SELECTED_IMAGE_PATH), imagePath)
      }
      if (imageId) {
        localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.SELECTED_IMAGE_ID), imageId)
      }
      if (description) {
        localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.SELECTED_IMAGE_DESCRIPTION), description)
      }
      this.notifyListeners('imageChanged', { imagePath, imageId, description })
    } catch (error) {
      console.error('[UserExperimentState] 保存图片信息失败:', error)
    }
  }

  // 获取选中的图片信息
  getSelectedImage() {
    try {
      return {
        path: localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.SELECTED_IMAGE_PATH)),
        id: localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.SELECTED_IMAGE_ID)),
        description: localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.SELECTED_IMAGE_DESCRIPTION))
      }
    } catch (error) {
      console.error('[UserExperimentState] 获取图片信息失败:', error)
      return { path: null, id: null, description: null }
    }
  }

  // 保存 Step3 的阶段数据
  saveStep3Data(promptInputs, imageDescription = null) {
    try {
      const stageObjects = promptInputs.map((input, idx) => ({
        id: input.id,
        value: input.value || '',
        loading: false,
        result: input.result || null,
        title: input.title || `阶段 ${idx + 1}`,
        description: input.description || '描述细节',
        isCustom: idx >= 4
      }))

      localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.STAGE_OBJECTS), JSON.stringify(stageObjects))
      localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.PROMPT_INPUTS), JSON.stringify(promptInputs))

      const simpleDescriptions = promptInputs.map(p => p.value || '')
      localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.STAGE_DESCRIPTIONS), JSON.stringify(simpleDescriptions))

      if (imageDescription) {
        localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.IMAGE_DESCRIPTION), imageDescription)
      }

      this.notifyListeners('step3DataChanged', { promptInputs, imageDescription })
    } catch (error) {
      console.error('[UserExperimentState] 保存Step3数据失败:', error)
    }
  }

  // 获取 Step3 的阶段数据
  getStep3Data() {
    try {
      const savedPromptInputs = localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.PROMPT_INPUTS))
      const savedStageObjects = localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.STAGE_OBJECTS))
      const savedImageDescription = localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.IMAGE_DESCRIPTION))

      let promptInputs = []

      if (savedPromptInputs) {
        promptInputs = JSON.parse(savedPromptInputs)
      } else if (savedStageObjects) {
        const stageObjects = JSON.parse(savedStageObjects)
        promptInputs = stageObjects.map((stage, idx) => ({
          id: stage.id || idx + 1,
          value: stage.value || stage.text || '',
          loading: false,
          result: stage.result || null,
          title: stage.title || `阶段 ${idx + 1}`,
          description: stage.description || stage.hint || '描述细节',
          isCustom: stage.isCustom || idx >= 4
        }))
      }

      return {
        promptInputs,
        imageDescription: savedImageDescription
      }
    } catch (error) {
      console.error('[UserExperimentState] 获取Step3数据失败:', error)
      return { promptInputs: [], imageDescription: null }
    }
  }

  // 保存 Step4 的生成结果
  saveStep4Data(generationResults, sceneGraphData, sceneJsonUrl, viewMode, final3DSceneGraph, cachedSessionId) {
    try {
      if (generationResults) {
        localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.GENERATION_RESULTS), JSON.stringify(generationResults))
      }
      if (sceneGraphData) {
        localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.SCENE_GRAPH_DATA), JSON.stringify(sceneGraphData))
      }
      if (sceneJsonUrl) {
        localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.SCENE_JSON_URL), sceneJsonUrl)
      }
      if (viewMode) {
        localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.VIEW_MODE), viewMode)
      }
      if (final3DSceneGraph) {
        localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.FINAL_3D_SCENE_GRAPH), JSON.stringify(final3DSceneGraph))
      }
      if (cachedSessionId) {
        localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.CACHED_SESSION_ID), cachedSessionId)
      }

      this.notifyListeners('step4DataChanged', {
        generationResults,
        sceneGraphData,
        sceneJsonUrl,
        viewMode,
        final3DSceneGraph,
        cachedSessionId
      })
    } catch (error) {
      console.error('[UserExperimentState] 保存Step4数据失败:', error)
    }
  }

  // 获取 Step4 的生成结果
  getStep4Data() {
    try {
      const generationResults = localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.GENERATION_RESULTS))
      const sceneGraphData = localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.SCENE_GRAPH_DATA))
      const sceneJsonUrl = localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.SCENE_JSON_URL))
      const viewMode = localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.VIEW_MODE))
      const final3DSceneGraph = localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.FINAL_3D_SCENE_GRAPH))
      const cachedSessionId = localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.CACHED_SESSION_ID))

      return {
        generationResults: generationResults ? JSON.parse(generationResults) : [],
        sceneGraphData: sceneGraphData ? JSON.parse(sceneGraphData) : null,
        sceneJsonUrl: sceneJsonUrl || '',
        viewMode: viewMode || '2d',
        final3DSceneGraph: final3DSceneGraph ? JSON.parse(final3DSceneGraph) : null,
        cachedSessionId: cachedSessionId || null
      }
    } catch (error) {
      console.error('[UserExperimentState] 获取Step4数据失败:', error)
      return {
        generationResults: [],
        sceneGraphData: null,
        sceneJsonUrl: '',
        viewMode: '2d',
        final3DSceneGraph: null,
        cachedSessionId: null
      }
    }
  }

  // 保存 Step5 的执行结果
  saveStep5Data(planList, executionSteps, evaluationResult, generatedSceneGraph, standardSceneGraph) {
    try {
      if (planList) {
        localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.PLAN_LIST), JSON.stringify(planList))
      }
      if (executionSteps) {
        localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.EXECUTION_STEPS), JSON.stringify(executionSteps))
      }
      if (evaluationResult) {
        localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.EVALUATION_RESULT), JSON.stringify(evaluationResult))
      }
      if (generatedSceneGraph) {
        localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.GENERATED_SCENE_GRAPH), JSON.stringify(generatedSceneGraph))
      }
      if (standardSceneGraph) {
        localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.STANDARD_SCENE_GRAPH), JSON.stringify(standardSceneGraph))
      }

      this.notifyListeners('step5DataChanged', {
        planList,
        executionSteps,
        evaluationResult,
        generatedSceneGraph,
        standardSceneGraph
      })
    } catch (error) {
      console.error('[UserExperimentState] 保存Step5数据失败:', error)
    }
  }

  // 获取 Step5 的执行结果
  getStep5Data() {
    try {
      const planList = localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.PLAN_LIST))
      const executionSteps = localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.EXECUTION_STEPS))
      const evaluationResult = localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.EVALUATION_RESULT))
      const generatedSceneGraph = localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.GENERATED_SCENE_GRAPH))
      const standardSceneGraph = localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.STANDARD_SCENE_GRAPH))

      return {
        planList: planList ? JSON.parse(planList) : [],
        executionSteps: executionSteps ? JSON.parse(executionSteps) : [],
        evaluationResult: evaluationResult ? JSON.parse(evaluationResult) : null,
        generatedSceneGraph: generatedSceneGraph ? JSON.parse(generatedSceneGraph) : null,
        standardSceneGraph: standardSceneGraph ? JSON.parse(standardSceneGraph) : null
      }
    } catch (error) {
      console.error('[UserExperimentState] 获取Step5数据失败:', error)
      return {
        planList: [],
        executionSteps: [],
        evaluationResult: null,
        generatedSceneGraph: null,
        standardSceneGraph: null
      }
    }
  }

  // 保存标准场景图
  saveStandardSceneGraph(standardSceneGraph) {
    try {
      if (standardSceneGraph) {
        localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.STANDARD_SCENE_GRAPH), JSON.stringify(standardSceneGraph))
        console.log('[UserExperimentState] 标准场景图已保存')
      } else {
        localStorage.removeItem(this.getStorageKey(BASE_STORAGE_KEYS.STANDARD_SCENE_GRAPH))
        console.log('[UserExperimentState] 标准场景图已清除')
      }
    } catch (error) {
      console.error('[UserExperimentState] 保存标准场景图失败:', error)
    }
  }

  // 获取标准场景图
  getStandardSceneGraph() {
    try {
      const standardSceneGraph = localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.STANDARD_SCENE_GRAPH))
      return standardSceneGraph ? JSON.parse(standardSceneGraph) : null
    } catch (error) {
      console.error('[UserExperimentState] 获取标准场景图失败:', error)
      return null
    }
  }

  // 保存当前步骤
  saveCurrentStep(stepNumber) {
    try {
      localStorage.setItem(this.getStorageKey(BASE_STORAGE_KEYS.CURRENT_STEP), stepNumber.toString())
    } catch (error) {
      console.error('[UserExperimentState] 保存当前步骤失败:', error)
    }
  }

  // 获取当前步骤
  getCurrentStep() {
    try {
      return parseInt(localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.CURRENT_STEP)) || '1')
    } catch (error) {
      console.error('[UserExperimentState] 获取当前步骤失败:', error)
      return 1
    }
  }

  // 清除当前用户的所有实验数据
  clearAllData() {
    try {
      Object.values(BASE_STORAGE_KEYS).forEach(baseKey => {
        const key = this.getStorageKey(baseKey)
        localStorage.removeItem(key)
      })
      this.currentSessionId = null
      this.notifyListeners('dataCleared', {})
      console.log('[UserExperimentState] 当前用户所有实验数据已清除')
    } catch (error) {
      console.error('[UserExperimentState] 清除数据失败:', error)
    }
  }

  // 清除特定步骤的数据
  clearStepData(stepNumber) {
    try {
      const stepKeys = {
        3: [BASE_STORAGE_KEYS.STAGE_OBJECTS, BASE_STORAGE_KEYS.STAGE_DESCRIPTIONS, BASE_STORAGE_KEYS.PROMPT_INPUTS, BASE_STORAGE_KEYS.IMAGE_DESCRIPTION],
        4: [BASE_STORAGE_KEYS.GENERATION_RESULTS, BASE_STORAGE_KEYS.SCENE_GRAPH_DATA, BASE_STORAGE_KEYS.SCENE_JSON_URL, BASE_STORAGE_KEYS.VIEW_MODE, BASE_STORAGE_KEYS.FINAL_3D_SCENE_GRAPH, BASE_STORAGE_KEYS.CACHED_SESSION_ID],
        5: [BASE_STORAGE_KEYS.PLAN_LIST, BASE_STORAGE_KEYS.EXECUTION_STEPS, BASE_STORAGE_KEYS.EVALUATION_RESULT, BASE_STORAGE_KEYS.GENERATED_SCENE_GRAPH, BASE_STORAGE_KEYS.STANDARD_SCENE_GRAPH]
      }

      const keysToRemove = stepKeys[stepNumber] || []
      keysToRemove.forEach(baseKey => {
        const key = this.getStorageKey(baseKey)
        localStorage.removeItem(key)
      })

      this.notifyListeners('stepDataCleared', { stepNumber })
      console.log(`[UserExperimentState] 步骤${stepNumber}数据已清除`)
    } catch (error) {
      console.error('[UserExperimentState] 清除步骤数据失败:', error)
    }
  }

  // 检查数据完整性
  checkDataIntegrity() {
    try {
      const image = this.getSelectedImage()
      const step3Data = this.getStep3Data()
      const step4Data = this.getStep4Data()
      const step5Data = this.getStep5Data()

      return {
        userId: this.currentUser.userId,
        username: this.currentUser.username,
        sessionId: this.getCurrentSessionId(),
        hasImage: !!image.path,
        hasStep3Data: step3Data.promptInputs.length > 0,
        hasStep4Data: step4Data.generationResults.length > 0,
        hasStep5Data: step5Data.planList.length > 0,
        lastUpdate: localStorage.getItem(this.getStorageKey(BASE_STORAGE_KEYS.LAST_UPDATE_TIME))
      }
    } catch (error) {
      console.error('[UserExperimentState] 检查数据完整性失败:', error)
      return {
        userId: this.currentUser.userId,
        username: this.currentUser.username,
        sessionId: null,
        hasImage: false,
        hasStep3Data: false,
        hasStep4Data: false,
        hasStep5Data: false,
        lastUpdate: null
      }
    }
  }

  // 事件监听器管理
  addListener(event, callback) {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, [])
    }
    this.listeners.get(event).push(callback)
  }

  removeListener(event, callback) {
    if (this.listeners.has(event)) {
      const callbacks = this.listeners.get(event)
      const index = callbacks.indexOf(callback)
      if (index > -1) {
        callbacks.splice(index, 1)
      }
    }
  }

  notifyListeners(event, data) {
    if (this.listeners.has(event)) {
      this.listeners.get(event).forEach(callback => {
        try {
          callback(data)
        } catch (error) {
          console.error('[UserExperimentState] 事件回调执行失败:', error)
        }
      })
    }
  }

  // 导出当前所有数据（用于调试）
  exportAllData() {
    try {
      const allData = {
        userInfo: this.currentUser,
        sessionId: this.getCurrentSessionId(),
        data: {}
      }
      Object.entries(BASE_STORAGE_KEYS).forEach(([key, baseKey]) => {
        allData.data[key] = localStorage.getItem(this.getStorageKey(baseKey))
      })
      return allData
    } catch (error) {
      console.error('[UserExperimentState] 导出数据失败:', error)
      return {}
    }
  }
}

// 创建单例实例
const userExperimentStateManager = new UserExperimentStateManager()

export default userExperimentStateManager
export { BASE_STORAGE_KEYS, getCurrentUser, generateUserSessionId }

