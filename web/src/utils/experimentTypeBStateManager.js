/**
 * Type B 实验状态管理器
 * 集成数据库存储，确保用户数据隔离
 */

import experimentTypeBApi from '@/apis/experiment_typeb_api'

class ExperimentTypeBStateManager {
  constructor() {
    this.currentSessionId = null
    this.currentExperimentId = null
    this.isOnline = true // 在线/离线状态标记
    this.syncQueue = [] // 同步队列，用于离线时暂存数据
    this.listeners = new Map()
    
    // 定期同步数据
    this.setupPeriodicSync()
    
    // 监听网络状态
    this.setupNetworkMonitoring()
  }

  // ==================== 会话管理 ====================

  /**
   * 初始化实验会话
   * @param {number} experimentId - 实验ID
   * @returns {Promise<string>} 会话ID
   */
  async initializeSession(experimentId) {
    try {
      console.log('[TypeB StateManager] 初始化会话, 实验ID:', experimentId)
      
      const session = await experimentTypeBApi.getOrCreateActiveSession(experimentId)
      this.currentSessionId = session.session_id
      this.currentExperimentId = experimentId
      
      console.log('[TypeB StateManager] 会话初始化成功:', session)
      
      // 触发会话初始化事件
      this.emit('session_initialized', session)
      
      return this.currentSessionId
    } catch (error) {
      console.error('[TypeB StateManager] 会话初始化失败:', error)
      throw error
    }
  }

  /**
   * 获取当前会话ID
   * @returns {string|null} 当前会话ID
   */
  getCurrentSessionId() {
    return this.currentSessionId
  }

  /**
   * 设置当前会话ID
   * @param {string} sessionId - 会话ID
   */
  setCurrentSessionId(sessionId) {
    this.currentSessionId = sessionId
    // 保存到localStorage作为备份
    localStorage.setItem('typeb_current_session_id', sessionId)
  }

  /**
   * 从localStorage恢复会话ID
   */
  restoreSessionFromStorage() {
    const savedSessionId = localStorage.getItem('typeb_current_session_id')
    if (savedSessionId) {
      this.currentSessionId = savedSessionId
      console.log('[TypeB StateManager] 从localStorage恢复会话ID:', savedSessionId)
    }
  }

  // ==================== 数据保存方法 ====================

  /**
   * 保存Step 3数据
   * @param {Object} data - Step 3数据
   */
  async saveStep3Data(data) {
    if (!this.currentSessionId) {
      console.warn('[TypeB StateManager] 没有活跃的会话ID，无法保存Step 3数据')
      return
    }

    try {
      console.log('[TypeB StateManager] 保存Step 3数据:', data)
      
      if (this.isOnline) {
        const result = await experimentTypeBApi.saveStep3Data(this.currentSessionId, data)
        console.log('[TypeB StateManager] Step 3数据保存成功:', result)
        
        // 触发数据保存事件
        this.emit('step3_data_saved', result)
        
        return result
      } else {
        // 离线时加入同步队列
        this.addToSyncQueue('step3', data)
      }
    } catch (error) {
      console.error('[TypeB StateManager] Step 3数据保存失败:', error)
      
      // 保存失败时，暂存到localStorage
      this.saveToLocalStorage('step3_data', data)
      throw error
    }
  }

  /**
   * 保存Step 4数据
   * @param {Object} data - Step 4数据
   */
  async saveStep4Data(data) {
    if (!this.currentSessionId) {
      console.warn('[TypeB StateManager] 没有活跃的会话ID，无法保存Step 4数据')
      return
    }

    try {
      console.log('[TypeB StateManager] 保存Step 4数据:', data)
      
      if (this.isOnline) {
        const result = await experimentTypeBApi.saveStep4Data(this.currentSessionId, data)
        console.log('[TypeB StateManager] Step 4数据保存成功:', result)
        
        // 触发数据保存事件
        this.emit('step4_data_saved', result)
        
        return result
      } else {
        // 离线时加入同步队列
        this.addToSyncQueue('step4', data)
      }
    } catch (error) {
      console.error('[TypeB StateManager] Step 4数据保存失败:', error)
      
      // 保存失败时，暂存到localStorage
      this.saveToLocalStorage('step4_data', data)
      throw error
    }
  }

  /**
   * 保存Step 5数据
   * @param {Object} data - Step 5数据
   */
  async saveStep5Data(data) {
    if (!this.currentSessionId) {
      console.warn('[TypeB StateManager] 没有活跃的会话ID，无法保存Step 5数据')
      return
    }

    try {
      console.log('[TypeB StateManager] 保存Step 5数据:', data)
      
      if (this.isOnline) {
        const result = await experimentTypeBApi.saveStep5Data(this.currentSessionId, data)
        console.log('[TypeB StateManager] Step 5数据保存成功:', result)
        
        // 触发数据保存事件
        this.emit('step5_data_saved', result)
        
        return result
      } else {
        // 离线时加入同步队列
        this.addToSyncQueue('step5', data)
      }
    } catch (error) {
      console.error('[TypeB StateManager] Step 5数据保存失败:', error)
      
      // 保存失败时，暂存到localStorage
      this.saveToLocalStorage('step5_data', data)
      throw error
    }
  }

  // ==================== 数据获取方法 ====================

  /**
   * 获取Step 3数据
   * @returns {Promise<Object>} Step 3数据
   */
  async getStep3Data() {
    if (!this.currentSessionId) {
      console.warn('[TypeB StateManager] 没有活跃的会话ID，无法获取Step 3数据')
      return null
    }

    try {
      const result = await experimentTypeBApi.getStep3Data(this.currentSessionId)
      console.log('[TypeB StateManager] 获取Step 3数据成功:', result)
      return result
    } catch (error) {
      console.error('[TypeB StateManager] 获取Step 3数据失败:', error)
      
      // 获取失败时，尝试从localStorage恢复
      return this.getFromLocalStorage('step3_data')
    }
  }

  /**
   * 获取Step 4数据
   * @returns {Promise<Object>} Step 4数据
   */
  async getStep4Data() {
    if (!this.currentSessionId) {
      console.warn('[TypeB StateManager] 没有活跃的会话ID，无法获取Step 4数据')
      return null
    }

    try {
      const result = await experimentTypeBApi.getStep4Data(this.currentSessionId)
      console.log('[TypeB StateManager] 获取Step 4数据成功:', result)
      return result
    } catch (error) {
      console.error('[TypeB StateManager] 获取Step 4数据失败:', error)
      
      // 获取失败时，尝试从localStorage恢复
      return this.getFromLocalStorage('step4_data')
    }
  }

  /**
   * 获取Step 5数据
   * @returns {Promise<Object>} Step 5数据
   */
  async getStep5Data() {
    if (!this.currentSessionId) {
      console.warn('[TypeB StateManager] 没有活跃的会话ID，无法获取Step 5数据')
      return null
    }

    try {
      const result = await experimentTypeBApi.getStep5Data(this.currentSessionId)
      console.log('[TypeB StateManager] 获取Step 5数据成功:', result)
      return result
    } catch (error) {
      console.error('[TypeB StateManager] 获取Step 5数据失败:', error)
      
      // 获取失败时，尝试从localStorage恢复
      return this.getFromLocalStorage('step5_data')
    }
  }

  /**
   * 获取完整会话数据
   * @returns {Promise<Object>} 完整会话数据
   */
  async getCompleteSessionData() {
    if (!this.currentSessionId) {
      console.warn('[TypeB StateManager] 没有活跃的会话ID，无法获取完整数据')
      return null
    }

    try {
      const result = await experimentTypeBApi.getCompleteSessionData(this.currentSessionId)
      console.log('[TypeB StateManager] 获取完整会话数据成功:', result)
      return result
    } catch (error) {
      console.error('[TypeB StateManager] 获取完整会话数据失败:', error)
      throw error
    }
  }

  // ==================== 便捷方法 ====================

  /**
   * 更新选中图片
   * @param {string} imagePath - 图片路径
   * @param {string} description - 图片描述
   * @param {string} category - 图片类别
   * @param {boolean} isUploaded - 是否为上传图片
   */
  async updateSelectedImage(imagePath, description, category, isUploaded = false) {
    await this.saveStep3Data({
      selected_image_path: imagePath,
      selected_image_description: description,
      selected_image_category: category,
      is_uploaded_image: isUploaded,
      step_status: 'in_progress'
    })
  }

  /**
   * 更新阶段描述
   * @param {Array} stageDescriptions - 阶段描述数组
   * @param {Array} promptInputs - 提示输入数组
   */
  async updateStageDescriptions(stageDescriptions, promptInputs) {
    await this.saveStep3Data({
      stage_descriptions: stageDescriptions,
      prompt_inputs: promptInputs,
      step_status: 'in_progress'
    })
  }

  /**
   * 更新生成结果
   * @param {Array} generationResults - 生成结果
   * @param {Object} sceneGraphData - 场景图数据
   * @param {string} sceneJsonUrl - 场景图JSON URL
   */
  async updateGenerationResults(generationResults, sceneGraphData, sceneJsonUrl) {
    await this.saveStep4Data({
      generation_results: generationResults,
      scene_graph_data: sceneGraphData,
      scene_json_url: sceneJsonUrl,
      step_status: 'in_progress'
    })
  }

  /**
   * 更新评估结果
   * @param {Object} evaluationResult - 评估结果
   * @param {Array} planList - 计划列表
   * @param {Array} executionSteps - 执行步骤
   */
  async updateEvaluationResult(evaluationResult, planList, executionSteps) {
    await this.saveStep5Data({
      evaluation_result: evaluationResult,
      plan_list: planList,
      execution_steps: executionSteps,
      step_status: 'in_progress'
    })
  }

  /**
   * 完成实验会话
   */
  async completeSession() {
    if (!this.currentSessionId) {
      console.warn('[TypeB StateManager] 没有活跃的会话ID，无法完成会话')
      return
    }

    try {
      const result = await experimentTypeBApi.completeSession(this.currentSessionId)
      console.log('[TypeB StateManager] 会话完成成功:', result)
      
      // 清理本地数据
      this.clearLocalData()
      
      // 触发会话完成事件
      this.emit('session_completed', result)
      
      return result
    } catch (error) {
      console.error('[TypeB StateManager] 完成会话失败:', error)
      throw error
    }
  }

  // ==================== 离线支持 ====================

  /**
   * 添加到同步队列
   * @param {string} type - 数据类型
   * @param {Object} data - 数据
   */
  addToSyncQueue(type, data) {
    this.syncQueue.push({
      type,
      data,
      timestamp: Date.now(),
      sessionId: this.currentSessionId
    })
    
    console.log('[TypeB StateManager] 数据已添加到同步队列:', type)
  }

  /**
   * 同步队列数据
   */
  async syncQueuedData() {
    if (this.syncQueue.length === 0) {
      return
    }

    console.log('[TypeB StateManager] 开始同步队列数据，共', this.syncQueue.length, '项')

    const failedItems = []

    for (const item of this.syncQueue) {
      try {
        switch (item.type) {
          case 'step3':
            await experimentTypeBApi.saveStep3Data(item.sessionId, item.data)
            break
          case 'step4':
            await experimentTypeBApi.saveStep4Data(item.sessionId, item.data)
            break
          case 'step5':
            await experimentTypeBApi.saveStep5Data(item.sessionId, item.data)
            break
        }
        console.log('[TypeB StateManager] 同步成功:', item.type)
      } catch (error) {
        console.error('[TypeB StateManager] 同步失败:', item.type, error)
        failedItems.push(item)
      }
    }

    // 更新同步队列，保留失败的项目
    this.syncQueue = failedItems
  }

  /**
   * 设置定期同步
   */
  setupPeriodicSync() {
    setInterval(() => {
      if (this.isOnline && this.syncQueue.length > 0) {
        this.syncQueuedData()
      }
    }, 30000) // 每30秒同步一次
  }

  /**
   * 设置网络状态监控
   */
  setupNetworkMonitoring() {
    window.addEventListener('online', () => {
      console.log('[TypeB StateManager] 网络已连接')
      this.isOnline = true
      this.syncQueuedData()
    })

    window.addEventListener('offline', () => {
      console.log('[TypeB StateManager] 网络已断开')
      this.isOnline = false
    })

    // 初始化网络状态
    this.isOnline = navigator.onLine
  }

  // ==================== 本地存储备份 ====================

  /**
   * 保存到localStorage
   * @param {string} key - 键名
   * @param {Object} data - 数据
   */
  saveToLocalStorage(key, data) {
    try {
      const storageKey = `typeb_${this.currentSessionId}_${key}`
      localStorage.setItem(storageKey, JSON.stringify({
        data,
        timestamp: Date.now()
      }))
      console.log('[TypeB StateManager] 数据已备份到localStorage:', key)
    } catch (error) {
      console.error('[TypeB StateManager] 备份到localStorage失败:', error)
    }
  }

  /**
   * 从localStorage获取数据
   * @param {string} key - 键名
   * @returns {Object|null} 数据
   */
  getFromLocalStorage(key) {
    try {
      const storageKey = `typeb_${this.currentSessionId}_${key}`
      const stored = localStorage.getItem(storageKey)
      if (stored) {
        const parsed = JSON.parse(stored)
        console.log('[TypeB StateManager] 从localStorage恢复数据:', key)
        return parsed.data
      }
    } catch (error) {
      console.error('[TypeB StateManager] 从localStorage恢复数据失败:', error)
    }
    return null
  }

  /**
   * 清理本地数据
   */
  clearLocalData() {
    if (!this.currentSessionId) return

    const keys = ['step3_data', 'step4_data', 'step5_data']
    keys.forEach(key => {
      const storageKey = `typeb_${this.currentSessionId}_${key}`
      localStorage.removeItem(storageKey)
    })
    
    localStorage.removeItem('typeb_current_session_id')
    console.log('[TypeB StateManager] 已清理本地数据')
  }

  // ==================== 事件系统 ====================

  /**
   * 监听事件
   * @param {string} event - 事件名
   * @param {Function} callback - 回调函数
   */
  on(event, callback) {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, [])
    }
    this.listeners.get(event).push(callback)
  }

  /**
   * 移除事件监听
   * @param {string} event - 事件名
   * @param {Function} callback - 回调函数
   */
  off(event, callback) {
    if (this.listeners.has(event)) {
      const callbacks = this.listeners.get(event)
      const index = callbacks.indexOf(callback)
      if (index > -1) {
        callbacks.splice(index, 1)
      }
    }
  }

  /**
   * 触发事件
   * @param {string} event - 事件名
   * @param {*} data - 事件数据
   */
  emit(event, data) {
    if (this.listeners.has(event)) {
      this.listeners.get(event).forEach(callback => {
        try {
          callback(data)
        } catch (error) {
          console.error('[TypeB StateManager] 事件回调执行失败:', error)
        }
      })
    }
  }
}

// 创建单例实例
const experimentTypeBStateManager = new ExperimentTypeBStateManager()

// 页面加载时尝试恢复会话
if (typeof window !== 'undefined') {
  experimentTypeBStateManager.restoreSessionFromStorage()
}

export default experimentTypeBStateManager

