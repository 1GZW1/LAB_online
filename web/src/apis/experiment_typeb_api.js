// web/src/apis/experiment_typeb_api.js

/**
 * Type B 实验 API 接口
 * 提供与后端 Type B 实验数据交互的方法
 */

const BASE_URL = '/api/experiments/typeb'

// 通用请求处理函数
async function makeRequest(url, options = {}) {
  try {
    const token = localStorage.getItem('user_token')
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers
    }

    if (token) {
      headers['Authorization'] = `Bearer ${token}`
    }

    const response = await fetch(url, {
      ...options,
      headers
    })

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}))
      throw new Error(errorData.detail || `HTTP ${response.status}: ${response.statusText}`)
    }

    return await response.json()
  } catch (error) {
    console.error('API请求失败:', error)
    throw error
  }
}

// ==================== 会话管理 API ====================

/**
 * 创建新的实验会话
 * @param {number} experimentId - 实验ID
 * @param {Object} sessionConfig - 会话配置
 * @returns {Promise<Object>} 会话信息
 */
export async function createSession(experimentId, sessionConfig = null) {
  return makeRequest(`${BASE_URL}/sessions`, {
    method: 'POST',
    body: JSON.stringify({
      experiment_id: experimentId,
      session_config: sessionConfig
    })
  })
}

/**
 * 获取会话信息
 * @param {string} sessionId - 会话ID
 * @returns {Promise<Object>} 会话详情
 */
export async function getSession(sessionId) {
  return makeRequest(`${BASE_URL}/sessions/${sessionId}`)
}

/**
 * 更新会话当前步骤
 * @param {string} sessionId - 会话ID
 * @param {number} step - 步骤号 (3, 4, 5)
 * @returns {Promise<Object>} 更新结果
 */
export async function updateSessionStep(sessionId, step) {
  return makeRequest(`${BASE_URL}/sessions/${sessionId}/step?step=${step}`, {
    method: 'PUT'
  })
}

/**
 * 完成实验会话
 * @param {string} sessionId - 会话ID
 * @returns {Promise<Object>} 完成结果
 */
export async function completeSession(sessionId) {
  return makeRequest(`${BASE_URL}/sessions/${sessionId}/complete`, {
    method: 'PUT'
  })
}

/**
 * 获取用户的所有会话
 * @param {number} experimentId - 实验ID (可选)
 * @param {string} status - 会话状态 (可选)
 * @returns {Promise<Array>} 会话列表
 */
export async function getMySessions(experimentId = null, status = null) {
  const params = new URLSearchParams()
  if (experimentId) params.append('experiment_id', experimentId)
  if (status) params.append('status', status)
  
  const url = `${BASE_URL}/my-sessions${params.toString() ? '?' + params.toString() : ''}`
  return makeRequest(url)
}

// ==================== Step 3 数据管理 API ====================

/**
 * 保存或更新 Step 3 数据
 * @param {string} sessionId - 会话ID
 * @param {Object} step3Data - Step 3 数据
 * @returns {Promise<Object>} 保存结果
 */
export async function saveStep3Data(sessionId, step3Data) {
  return makeRequest(`${BASE_URL}/sessions/${sessionId}/step3`, {
    method: 'POST',
    body: JSON.stringify(step3Data)
  })
}

/**
 * 获取 Step 3 数据
 * @param {string} sessionId - 会话ID
 * @returns {Promise<Object>} Step 3 数据
 */
export async function getStep3Data(sessionId) {
  return makeRequest(`${BASE_URL}/sessions/${sessionId}/step3`)
}

/**
 * 更新选中的图片信息
 * @param {string} sessionId - 会话ID
 * @param {string} imagePath - 图片路径
 * @param {string} description - 图片描述
 * @param {string} category - 图片类别
 * @param {boolean} isUploaded - 是否为上传图片
 * @returns {Promise<Object>} 更新结果
 */
export async function updateSelectedImage(sessionId, imagePath, description, category, isUploaded = false) {
  return saveStep3Data(sessionId, {
    selected_image_path: imagePath,
    selected_image_description: description,
    selected_image_category: category,
    is_uploaded_image: isUploaded,
    step_status: 'in_progress'
  })
}

/**
 * 更新阶段描述数据
 * @param {string} sessionId - 会话ID
 * @param {Array} stageDescriptions - 阶段描述数组
 * @param {Array} promptInputs - 提示输入数组
 * @returns {Promise<Object>} 更新结果
 */
export async function updateStageDescriptions(sessionId, stageDescriptions, promptInputs) {
  return saveStep3Data(sessionId, {
    stage_descriptions: stageDescriptions,
    prompt_inputs: promptInputs,
    step_status: 'in_progress'
  })
}

/**
 * 完成 Step 3
 * @param {string} sessionId - 会话ID
 * @param {string} generatedDescription - 生成的图片描述
 * @returns {Promise<Object>} 完成结果
 */
export async function completeStep3(sessionId, generatedDescription) {
  return saveStep3Data(sessionId, {
    generated_image_description: generatedDescription,
    step_status: 'completed'
  })
}

// ==================== Step 4 数据管理 API ====================

/**
 * 保存或更新 Step 4 数据
 * @param {string} sessionId - 会话ID
 * @param {Object} step4Data - Step 4 数据
 * @returns {Promise<Object>} 保存结果
 */
export async function saveStep4Data(sessionId, step4Data) {
  return makeRequest(`${BASE_URL}/sessions/${sessionId}/step4`, {
    method: 'POST',
    body: JSON.stringify(step4Data)
  })
}

/**
 * 获取 Step 4 数据
 * @param {string} sessionId - 会话ID
 * @returns {Promise<Object>} Step 4 数据
 */
export async function getStep4Data(sessionId) {
  return makeRequest(`${BASE_URL}/sessions/${sessionId}/step4`)
}

/**
 * 更新生成结果
 * @param {string} sessionId - 会话ID
 * @param {Array} generationResults - 生成结果数组
 * @param {Object} metadata - 生成元数据
 * @returns {Promise<Object>} 更新结果
 */
export async function updateGenerationResults(sessionId, generationResults, metadata = null) {
  return saveStep4Data(sessionId, {
    generation_results: generationResults,
    generation_metadata: metadata,
    step_status: 'in_progress'
  })
}

/**
 * 更新场景图数据
 * @param {string} sessionId - 会话ID
 * @param {Object} sceneGraphData - 2D场景图数据
 * @param {string} sceneJsonUrl - 场景图JSON URL
 * @returns {Promise<Object>} 更新结果
 */
export async function updateSceneGraphData(sessionId, sceneGraphData, sceneJsonUrl) {
  return saveStep4Data(sessionId, {
    scene_graph_data: sceneGraphData,
    scene_json_url: sceneJsonUrl,
    step_status: 'in_progress'
  })
}

/**
 * 更新3D场景图数据
 * @param {string} sessionId - 会话ID
 * @param {Object} final3DSceneGraph - 3D场景图数据
 * @param {string} viewMode - 视图模式
 * @returns {Promise<Object>} 更新结果
 */
export async function update3DSceneGraph(sessionId, final3DSceneGraph, viewMode = '3d') {
  return saveStep4Data(sessionId, {
    final_3d_scene_graph: final3DSceneGraph,
    view_mode: viewMode,
    step_status: 'in_progress'
  })
}

/**
 * 完成 Step 4
 * @param {string} sessionId - 会话ID
 * @param {string} cachedSessionId - 缓存的会话ID
 * @returns {Promise<Object>} 完成结果
 */
export async function completeStep4(sessionId, cachedSessionId = null) {
  return saveStep4Data(sessionId, {
    cached_session_id: cachedSessionId,
    step_status: 'completed'
  })
}

// ==================== Step 5 数据管理 API ====================

/**
 * 保存或更新 Step 5 数据
 * @param {string} sessionId - 会话ID
 * @param {Object} step5Data - Step 5 数据
 * @returns {Promise<Object>} 保存结果
 */
export async function saveStep5Data(sessionId, step5Data) {
  return makeRequest(`${BASE_URL}/sessions/${sessionId}/step5`, {
    method: 'POST',
    body: JSON.stringify(step5Data)
  })
}

/**
 * 获取 Step 5 数据
 * @param {string} sessionId - 会话ID
 * @returns {Promise<Object>} Step 5 数据
 */
export async function getStep5Data(sessionId) {
  return makeRequest(`${BASE_URL}/sessions/${sessionId}/step5`)
}

/**
 * 更新执行计划
 * @param {string} sessionId - 会话ID
 * @param {Array} planList - 计划列表
 * @param {Array} executionSteps - 执行步骤
 * @returns {Promise<Object>} 更新结果
 */
export async function updateExecutionPlan(sessionId, planList, executionSteps) {
  return saveStep5Data(sessionId, {
    plan_list: planList,
    execution_steps: executionSteps,
    step_status: 'in_progress'
  })
}

/**
 * 更新评估结果
 * @param {string} sessionId - 会话ID
 * @param {Object} evaluationResult - 评估结果
 * @param {Object} generatedSceneGraph - 生成的场景图
 * @param {Object} standardSceneGraph - 标准场景图
 * @returns {Promise<Object>} 更新结果
 */
export async function updateEvaluationResult(sessionId, evaluationResult, generatedSceneGraph, standardSceneGraph) {
  return saveStep5Data(sessionId, {
    evaluation_result: evaluationResult,
    generated_scene_graph: generatedSceneGraph,
    standard_scene_graph: standardSceneGraph,
    step_status: 'in_progress'
  })
}

/**
 * 保存评估分数
 * @param {string} sessionId - 会话ID
 * @param {number} similarityScore - 相似度分数
 * @param {number} coverageScore - 覆盖度分数
 * @param {number} accuracyScore - 准确度分数
 * @param {number} finalScore - 最终分数
 * @param {Object} metrics - 详细评估指标
 * @returns {Promise<Object>} 更新结果
 */
export async function saveEvaluationScores(sessionId, similarityScore, coverageScore, accuracyScore, finalScore, metrics = null) {
  return saveStep5Data(sessionId, {
    similarity_score: similarityScore,
    coverage_score: coverageScore,
    accuracy_score: accuracyScore,
    final_score: finalScore,
    evaluation_metrics: metrics,
    step_status: 'in_progress'
  })
}

/**
 * 完成 Step 5
 * @param {string} sessionId - 会话ID
 * @returns {Promise<Object>} 完成结果
 */
export async function completeStep5(sessionId) {
  return saveStep5Data(sessionId, {
    step_status: 'completed'
  })
}

// ==================== 文件管理 API ====================

/**
 * 上传文件
 * @param {string} sessionId - 会话ID
 * @param {File} file - 文件对象
 * @param {string} fileType - 文件类型
 * @param {number} stepNumber - 步骤号
 * @param {string} purpose - 文件用途
 * @returns {Promise<Object>} 上传结果
 */
export async function uploadFile(sessionId, file, fileType = 'image', stepNumber = null, purpose = null) {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('file_type', fileType)
  if (stepNumber) formData.append('step_number', stepNumber)
  if (purpose) formData.append('file_purpose', purpose)

  const token = localStorage.getItem('user_token')
  const headers = {}
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }

  try {
    const response = await fetch(`${BASE_URL}/sessions/${sessionId}/upload`, {
      method: 'POST',
      headers,
      body: formData
    })

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}))
      throw new Error(errorData.detail || `上传失败: ${response.statusText}`)
    }

    return await response.json()
  } catch (error) {
    console.error('文件上传失败:', error)
    throw error
  }
}

/**
 * 获取会话文件列表
 * @param {string} sessionId - 会话ID
 * @param {string} fileType - 文件类型过滤
 * @returns {Promise<Array>} 文件列表
 */
export async function getSessionFiles(sessionId, fileType = null) {
  const params = fileType ? `?file_type=${fileType}` : ''
  return makeRequest(`${BASE_URL}/sessions/${sessionId}/files${params}`)
}

// ==================== 完整数据获取 API ====================

/**
 * 获取完整的会话数据
 * @param {string} sessionId - 会话ID
 * @returns {Promise<Object>} 完整会话数据
 */
export async function getCompleteSessionData(sessionId) {
  return makeRequest(`${BASE_URL}/sessions/${sessionId}/complete`)
}

// ==================== 便捷方法 ====================

/**
 * 获取或创建活跃会话
 * @param {number} experimentId - 实验ID
 * @returns {Promise<Object>} 会话信息
 */
export async function getOrCreateActiveSession(experimentId) {
  try {
    // 先尝试获取现有的活跃会话
    const sessions = await getMySessions(experimentId, 'active')
    if (sessions && sessions.length > 0) {
      return sessions[0] // 返回最新的活跃会话
    }
    
    // 如果没有活跃会话，创建新会话
    return await createSession(experimentId)
  } catch (error) {
    console.error('获取或创建会话失败:', error)
    throw error
  }
}

/**
 * 保存实验状态到数据库
 * @param {string} sessionId - 会话ID
 * @param {number} step - 当前步骤
 * @param {Object} stepData - 步骤数据
 * @returns {Promise<Object>} 保存结果
 */
export async function saveExperimentState(sessionId, step, stepData) {
  try {
    // 更新会话步骤
    await updateSessionStep(sessionId, step)
    
    // 根据步骤保存对应数据
    switch (step) {
      case 3:
        return await saveStep3Data(sessionId, stepData)
      case 4:
        return await saveStep4Data(sessionId, stepData)
      case 5:
        return await saveStep5Data(sessionId, stepData)
      default:
        throw new Error(`无效的步骤号: ${step}`)
    }
  } catch (error) {
    console.error('保存实验状态失败:', error)
    throw error
  }
}

/**
 * 从数据库恢复实验状态
 * @param {string} sessionId - 会话ID
 * @returns {Promise<Object>} 恢复的状态数据
 */
export async function restoreExperimentState(sessionId) {
  try {
    return await getCompleteSessionData(sessionId)
  } catch (error) {
    console.error('恢复实验状态失败:', error)
    throw error
  }
}

// 导出默认对象，包含所有方法
export default {
  // 会话管理
  createSession,
  getSession,
  updateSessionStep,
  completeSession,
  getMySessions,
  
  // Step 3
  saveStep3Data,
  getStep3Data,
  updateSelectedImage,
  updateStageDescriptions,
  completeStep3,
  
  // Step 4
  saveStep4Data,
  getStep4Data,
  updateGenerationResults,
  updateSceneGraphData,
  update3DSceneGraph,
  completeStep4,
  
  // Step 5
  saveStep5Data,
  getStep5Data,
  updateExecutionPlan,
  updateEvaluationResult,
  saveEvaluationScores,
  completeStep5,
  
  // 文件管理
  uploadFile,
  getSessionFiles,
  
  // 完整数据
  getCompleteSessionData,
  
  // 便捷方法
  getOrCreateActiveSession,
  saveExperimentState,
  restoreExperimentState
}

