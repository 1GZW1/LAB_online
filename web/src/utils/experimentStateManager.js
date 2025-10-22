/**
 * 實驗狀態管理工具類
 * 負責管理三個步驟之間的狀態持久化和恢復
 */

const STORAGE_KEYS = {
  // 基礎信息
  SELECTED_IMAGE_PATH: 'lab_selected_image_path',
  SELECTED_IMAGE_ID: 'lab_selected_image_id',
  SELECTED_IMAGE_DESCRIPTION: 'lab_selected_image_description',

  // Step3 狀態
  STAGE_OBJECTS: 'lab_stage_objects',
  STAGE_DESCRIPTIONS: 'lab_stage_descriptions',
  PROMPT_INPUTS: 'lab_prompt_inputs',
  IMAGE_DESCRIPTION: 'lab_image_description',

  // Step4 狀態
  GENERATION_RESULTS: 'lab_generation_results',
  SCENE_GRAPH_DATA: 'lab_scene_graph_data',
  SCENE_JSON_URL: 'lab_scene_json_url',
  CURRENT_VISUALIZATION: 'lab_current_visualization',
  VIEW_MODE: 'lab_view_mode',
  FINAL_3D_SCENE_GRAPH: 'lab_final_3d_scene_graph',
  CACHED_SESSION_ID: 'lab_cached_session_id',

  // Step5 狀態
  PLAN_LIST: 'lab_plan_list',
  EXECUTION_STEPS: 'lab_execution_steps',
  EVALUATION_RESULT: 'lab_evaluation_result',
  GENERATED_SCENE_GRAPH: 'lab_generated_scene_graph',
  STANDARD_SCENE_GRAPH: 'lab_standard_scene_graph',

  // 通用狀態
  CURRENT_STEP: 'lab_current_step',
  LAST_UPDATE_TIME: 'lab_last_update_time'
}

class ExperimentStateManager {
  constructor() {
    this.listeners = new Map()
    this.initEventListeners()
  }

  // 初始化事件監聽器
  initEventListeners() {
    // 監聽頁面刷新前的保存事件
    window.addEventListener('beforeunload', () => {
      this.saveCurrentState()
    })

    // 監聽頁面可見性變化
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) {
        this.saveCurrentState()
      }
    })
  }

  // 保存當前狀態
  saveCurrentState() {
    try {
      const timestamp = Date.now()
      localStorage.setItem(STORAGE_KEYS.LAST_UPDATE_TIME, timestamp.toString())
      console.log('[StateManager] 狀態已保存，時間戳:', timestamp)
    } catch (error) {
      console.error('[StateManager] 保存狀態失敗:', error)
    }
  }

  // 保存選中的圖片信息
  saveSelectedImage(imagePath, imageId = null, description = null) {
    try {
      if (imagePath) {
        localStorage.setItem(STORAGE_KEYS.SELECTED_IMAGE_PATH, imagePath)
      }
      if (imageId) {
        localStorage.setItem(STORAGE_KEYS.SELECTED_IMAGE_ID, imageId)
      }
      if (description) {
        localStorage.setItem(STORAGE_KEYS.SELECTED_IMAGE_DESCRIPTION, description)
      }
      this.notifyListeners('imageChanged', { imagePath, imageId, description })
    } catch (error) {
      console.error('[StateManager] 保存圖片信息失敗:', error)
    }
  }

  // 獲取選中的圖片信息
  getSelectedImage() {
    try {
      return {
        path: localStorage.getItem(STORAGE_KEYS.SELECTED_IMAGE_PATH),
        id: localStorage.getItem(STORAGE_KEYS.SELECTED_IMAGE_ID),
        description: localStorage.getItem(STORAGE_KEYS.SELECTED_IMAGE_DESCRIPTION)
      }
    } catch (error) {
      console.error('[StateManager] 獲取圖片信息失敗:', error)
      return { path: null, id: null, description: null }
    }
  }

  // 保存 Step3 的階段數據
  saveStep3Data(promptInputs, imageDescription = null) {
    try {
      // 保存完整的階段對象
      const stageObjects = promptInputs.map((input, idx) => ({
        id: input.id,
        value: input.value || '',
        loading: false, // 不保存loading狀態
        result: input.result || null,
        title: input.title || `阶段 ${idx + 1}`,
        description: input.description || '描述细节',
        isCustom: idx >= 4
      }))

      localStorage.setItem(STORAGE_KEYS.STAGE_OBJECTS, JSON.stringify(stageObjects))
      localStorage.setItem(STORAGE_KEYS.PROMPT_INPUTS, JSON.stringify(promptInputs))

      // 保存簡化版本（向後兼容）
      const simpleDescriptions = promptInputs.map(p => p.value || '')
      localStorage.setItem(STORAGE_KEYS.STAGE_DESCRIPTIONS, JSON.stringify(simpleDescriptions))

      if (imageDescription) {
        localStorage.setItem(STORAGE_KEYS.IMAGE_DESCRIPTION, imageDescription)
      }

      this.notifyListeners('step3DataChanged', { promptInputs, imageDescription })
    } catch (error) {
      console.error('[StateManager] 保存Step3數據失敗:', error)
    }
  }

  // 獲取 Step3 的階段數據
  getStep3Data() {
    try {
      const savedPromptInputs = localStorage.getItem(STORAGE_KEYS.PROMPT_INPUTS)
      const savedStageObjects = localStorage.getItem(STORAGE_KEYS.STAGE_OBJECTS)
      const savedImageDescription = localStorage.getItem(STORAGE_KEYS.IMAGE_DESCRIPTION)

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
      console.error('[StateManager] 獲取Step3數據失敗:', error)
      return { promptInputs: [], imageDescription: null }
    }
  }

  // 保存 Step4 的生成結果
  saveStep4Data(generationResults, sceneGraphData, sceneJsonUrl, viewMode, final3DSceneGraph, cachedSessionId) {
    try {
      if (generationResults) {
        localStorage.setItem(STORAGE_KEYS.GENERATION_RESULTS, JSON.stringify(generationResults))
      }
      if (sceneGraphData) {
        localStorage.setItem(STORAGE_KEYS.SCENE_GRAPH_DATA, JSON.stringify(sceneGraphData))
      }
      if (sceneJsonUrl) {
        localStorage.setItem(STORAGE_KEYS.SCENE_JSON_URL, sceneJsonUrl)
      }
      if (viewMode) {
        localStorage.setItem(STORAGE_KEYS.VIEW_MODE, viewMode)
      }
      if (final3DSceneGraph) {
        localStorage.setItem(STORAGE_KEYS.FINAL_3D_SCENE_GRAPH, JSON.stringify(final3DSceneGraph))
      }
      if (cachedSessionId) {
        localStorage.setItem(STORAGE_KEYS.CACHED_SESSION_ID, cachedSessionId)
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
      console.error('[StateManager] 保存Step4數據失敗:', error)
    }
  }

  // 獲取 Step4 的生成結果
  getStep4Data() {
    try {
      const generationResults = localStorage.getItem(STORAGE_KEYS.GENERATION_RESULTS)
      const sceneGraphData = localStorage.getItem(STORAGE_KEYS.SCENE_GRAPH_DATA)
      const sceneJsonUrl = localStorage.getItem(STORAGE_KEYS.SCENE_JSON_URL)
      const viewMode = localStorage.getItem(STORAGE_KEYS.VIEW_MODE)
      const final3DSceneGraph = localStorage.getItem(STORAGE_KEYS.FINAL_3D_SCENE_GRAPH)
      const cachedSessionId = localStorage.getItem(STORAGE_KEYS.CACHED_SESSION_ID)

      return {
        generationResults: generationResults ? JSON.parse(generationResults) : [],
        sceneGraphData: sceneGraphData ? JSON.parse(sceneGraphData) : null,
        sceneJsonUrl: sceneJsonUrl || '',
        viewMode: viewMode || '2d',
        final3DSceneGraph: final3DSceneGraph ? JSON.parse(final3DSceneGraph) : null,
        cachedSessionId: cachedSessionId || null
      }
    } catch (error) {
      console.error('[StateManager] 獲取Step4數據失敗:', error)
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

  // 保存 Step5 的執行結果
  saveStep5Data(planList, executionSteps, evaluationResult, generatedSceneGraph, standardSceneGraph) {
    try {
      if (planList) {
        localStorage.setItem(STORAGE_KEYS.PLAN_LIST, JSON.stringify(planList))
      }
      if (executionSteps) {
        localStorage.setItem(STORAGE_KEYS.EXECUTION_STEPS, JSON.stringify(executionSteps))
      }
      if (evaluationResult) {
        localStorage.setItem(STORAGE_KEYS.EVALUATION_RESULT, JSON.stringify(evaluationResult))
      }
      if (generatedSceneGraph) {
        localStorage.setItem(STORAGE_KEYS.GENERATED_SCENE_GRAPH, JSON.stringify(generatedSceneGraph))
      }
      if (standardSceneGraph) {
        localStorage.setItem(STORAGE_KEYS.STANDARD_SCENE_GRAPH, JSON.stringify(standardSceneGraph))
      }

      this.notifyListeners('step5DataChanged', {
        planList,
        executionSteps,
        evaluationResult,
        generatedSceneGraph,
        standardSceneGraph
      })
    } catch (error) {
      console.error('[StateManager] 保存Step5數據失敗:', error)
    }
  }

  // 獲取 Step5 的執行結果
  getStep5Data() {
    try {
      const planList = localStorage.getItem(STORAGE_KEYS.PLAN_LIST)
      const executionSteps = localStorage.getItem(STORAGE_KEYS.EXECUTION_STEPS)
      const evaluationResult = localStorage.getItem(STORAGE_KEYS.EVALUATION_RESULT)
      const generatedSceneGraph = localStorage.getItem(STORAGE_KEYS.GENERATED_SCENE_GRAPH)
      const standardSceneGraph = localStorage.getItem(STORAGE_KEYS.STANDARD_SCENE_GRAPH)

      return {
        planList: planList ? JSON.parse(planList) : [],
        executionSteps: executionSteps ? JSON.parse(executionSteps) : [],
        evaluationResult: evaluationResult ? JSON.parse(evaluationResult) : null,
        generatedSceneGraph: generatedSceneGraph ? JSON.parse(generatedSceneGraph) : null,
        standardSceneGraph: standardSceneGraph ? JSON.parse(standardSceneGraph) : null
      }
    } catch (error) {
      console.error('[StateManager] 獲取Step5數據失敗:', error)
      return {
        planList: [],
        executionSteps: [],
        evaluationResult: null,
        generatedSceneGraph: null,
        standardSceneGraph: null
      }
    }
  }

  // 保存標準場景圖
  saveStandardSceneGraph(standardSceneGraph) {
    try {
      if (standardSceneGraph) {
        localStorage.setItem(STORAGE_KEYS.STANDARD_SCENE_GRAPH, JSON.stringify(standardSceneGraph))
        console.log('[StateManager] 標準場景圖已保存')
      } else {
        localStorage.removeItem(STORAGE_KEYS.STANDARD_SCENE_GRAPH)
        console.log('[StateManager] 標準場景圖已清除')
      }
    } catch (error) {
      console.error('[StateManager] 保存標準場景圖失敗:', error)
    }
  }

  // 獲取標準場景圖
  getStandardSceneGraph() {
    try {
      const standardSceneGraph = localStorage.getItem(STORAGE_KEYS.STANDARD_SCENE_GRAPH)
      return standardSceneGraph ? JSON.parse(standardSceneGraph) : null
    } catch (error) {
      console.error('[StateManager] 獲取標準場景圖失敗:', error)
      return null
    }
  }

  // 保存當前步驟
  saveCurrentStep(stepNumber) {
    try {
      localStorage.setItem(STORAGE_KEYS.CURRENT_STEP, stepNumber.toString())
    } catch (error) {
      console.error('[StateManager] 保存當前步驟失敗:', error)
    }
  }

  // 獲取當前步驟
  getCurrentStep() {
    try {
      return parseInt(localStorage.getItem(STORAGE_KEYS.CURRENT_STEP) || '1')
    } catch (error) {
      console.error('[StateManager] 獲取當前步驟失敗:', error)
      return 1
    }
  }

  // 清除所有實驗數據
  clearAllData() {
    try {
      Object.values(STORAGE_KEYS).forEach(key => {
        localStorage.removeItem(key)
      })
      this.notifyListeners('dataCleared', {})
      console.log('[StateManager] 所有實驗數據已清除')
    } catch (error) {
      console.error('[StateManager] 清除數據失敗:', error)
    }
  }

  // 清除特定步驟的數據
  clearStepData(stepNumber) {
    try {
      const stepKeys = {
        3: [STORAGE_KEYS.STAGE_OBJECTS, STORAGE_KEYS.STAGE_DESCRIPTIONS, STORAGE_KEYS.PROMPT_INPUTS, STORAGE_KEYS.IMAGE_DESCRIPTION],
        4: [STORAGE_KEYS.GENERATION_RESULTS, STORAGE_KEYS.SCENE_GRAPH_DATA, STORAGE_KEYS.SCENE_JSON_URL, STORAGE_KEYS.VIEW_MODE, STORAGE_KEYS.FINAL_3D_SCENE_GRAPH, STORAGE_KEYS.CACHED_SESSION_ID],
        5: [STORAGE_KEYS.PLAN_LIST, STORAGE_KEYS.EXECUTION_STEPS, STORAGE_KEYS.EVALUATION_RESULT, STORAGE_KEYS.GENERATED_SCENE_GRAPH, STORAGE_KEYS.STANDARD_SCENE_GRAPH]
      }

      const keysToRemove = stepKeys[stepNumber] || []
      keysToRemove.forEach(key => {
        localStorage.removeItem(key)
      })

      this.notifyListeners('stepDataCleared', { stepNumber })
      console.log(`[StateManager] 步驟${stepNumber}數據已清除`)
    } catch (error) {
      console.error('[StateManager] 清除步驟數據失敗:', error)
    }
  }

  // 檢查數據完整性
  checkDataIntegrity() {
    try {
      const image = this.getSelectedImage()
      const step3Data = this.getStep3Data()
      const step4Data = this.getStep4Data()
      const step5Data = this.getStep5Data()

      return {
        hasImage: !!image.path,
        hasStep3Data: step3Data.promptInputs.length > 0,
        hasStep4Data: step4Data.generationResults.length > 0,
        hasStep5Data: step5Data.planList.length > 0,
        lastUpdate: localStorage.getItem(STORAGE_KEYS.LAST_UPDATE_TIME)
      }
    } catch (error) {
      console.error('[StateManager] 檢查數據完整性失敗:', error)
      return {
        hasImage: false,
        hasStep3Data: false,
        hasStep4Data: false,
        hasStep5Data: false,
        lastUpdate: null
      }
    }
  }

  // 事件監聽器管理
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
          console.error('[StateManager] 事件回調執行失敗:', error)
        }
      })
    }
  }

  // 導出當前所有數據（用於調試）
  exportAllData() {
    try {
      const allData = {}
      Object.entries(STORAGE_KEYS).forEach(([key, storageKey]) => {
        allData[key] = localStorage.getItem(storageKey)
      })
      return allData
    } catch (error) {
      console.error('[StateManager] 導出數據失敗:', error)
      return {}
    }
  }
}

// 創建單例實例
const experimentStateManager = new ExperimentStateManager()

export default experimentStateManager
export { STORAGE_KEYS }
