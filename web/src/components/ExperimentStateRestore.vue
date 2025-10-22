<template>
  <!-- 暫時隱藏狀態恢復彈窗 -->
  <div v-if="false" class="state-restore-prompt">
    <a-modal
      :open="showRestorePrompt"
      title="檢測到未完成的實驗"
      :footer="null"
      :closable="true"
      :mask-closable="true"
      width="500px"
      @cancel="handleIgnore"
    >
      <div class="restore-content">
        <div class="restore-icon">
          <experiment-outlined />
        </div>
        <div class="restore-text">
          <h3>發現未完成的實驗數據</h3>
          <p>檢測到您之前有未完成的實驗，是否要恢復之前的進度？</p>
          <div class="restore-info">
            <div class="info-item">
              <span class="label">當前步驟：</span>
              <span class="value">步驟 {{ currentStep }}</span>
            </div>
            <div class="info-item">
              <span class="label">最後更新：</span>
              <span class="value">{{ lastUpdateTime }}</span>
            </div>
            <div class="info-item">
              <span class="label">數據完整性：</span>
              <span class="value">
                <a-tag v-if="dataIntegrity.hasImage" color="green">圖片</a-tag>
                <a-tag v-if="dataIntegrity.hasStep3Data" color="blue">描述</a-tag>
                <a-tag v-if="dataIntegrity.hasStep4Data" color="orange">場景圖</a-tag>
                <a-tag v-if="dataIntegrity.hasStep5Data" color="purple">評估</a-tag>
              </span>
            </div>
          </div>
        </div>
        <div class="restore-actions">
          <a-button
            @click="
              () => {
                console.log('恢復按鈕直接點擊')
                alert('恢復按鈕直接點擊！')
                handleRestore()
              }
            "
            type="primary"
            size="large"
            :disabled="false"
            @mousedown="() => console.log('恢復按鈕 mousedown')"
            @mouseup="() => console.log('恢復按鈕 mouseup')"
          >
            <template #icon><experiment-outlined /></template>
            恢復實驗
          </a-button>
          <a-button
            @click="handleClear"
            type="default"
            size="large"
            :disabled="false"
            @mousedown="() => console.log('清除按鈕 mousedown')"
            @mouseup="() => console.log('清除按鈕 mouseup')"
          >
            <template #icon><delete-outlined /></template>
            清除數據
          </a-button>
          <a-button
            @click="handleIgnore"
            type="text"
            size="large"
            :disabled="false"
            @mousedown="() => console.log('忽略按鈕 mousedown')"
            @mouseup="() => console.log('忽略按鈕 mouseup')"
          >
            忽略
          </a-button>
        </div>
      </div>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { ExperimentOutlined, DeleteOutlined } from '@ant-design/icons-vue'
import experimentStateManager from '@/utils/experimentStateManager'

const showRestorePrompt = ref(false)
const currentStep = ref(1)
const lastUpdateTime = ref('')
const dataIntegrity = ref({
  hasImage: false,
  hasStep3Data: false,
  hasStep4Data: false,
  hasStep5Data: false
})

// 檢查是否有未完成的實驗數據
const checkForIncompleteExperiment = () => {
  try {
    const integrity = experimentStateManager.checkDataIntegrity()
    const step = experimentStateManager.getCurrentStep()

    // 如果有任何數據，且不是第一步，則顯示恢復提示
    const hasAnyData =
      integrity.hasImage ||
      integrity.hasStep3Data ||
      integrity.hasStep4Data ||
      integrity.hasStep5Data

    if (hasAnyData && step > 1) {
      currentStep.value = step
      lastUpdateTime.value = integrity.lastUpdate
        ? new Date(parseInt(integrity.lastUpdate)).toLocaleString()
        : '未知'
      dataIntegrity.value = integrity
      showRestorePrompt.value = true
      return true
    }
    return false
  } catch (error) {
    console.error('[StateRestore] 檢查實驗數據失敗:', error)
    return false
  }
}

// 處理恢復實驗
const handleRestore = () => {
  console.log('[StateRestore] 恢復按鈕被點擊')
  alert('恢復按鈕被點擊！') // 添加測試提示
  try {
    showRestorePrompt.value = false

    // 設置標記，防止主頁面初始化新答案
    window.hasRestoreEventWaiting = true

    // 延遲發送恢復事件，確保主頁面已經準備好
    setTimeout(() => {
      // 發送恢復事件
      window.dispatchEvent(
        new CustomEvent('experiment_state_restore', {
          detail: {
            step: currentStep.value,
            dataIntegrity: dataIntegrity.value
          }
        })
      )

      console.log('[StateRestore] 用戶選擇恢復實驗，步驟:', currentStep.value)

      // 清除標記
      setTimeout(() => {
        window.hasRestoreEventWaiting = false
      }, 1000)
    }, 100)
  } catch (error) {
    console.error('[StateRestore] 恢復實驗失敗:', error)
    window.hasRestoreEventWaiting = false
  }
}

// 處理清除數據
const handleClear = () => {
  console.log('[StateRestore] 清除按鈕被點擊')
  alert('清除按鈕被點擊！') // 添加測試提示
  try {
    experimentStateManager.clearAllData()
    showRestorePrompt.value = false

    // 設置標記，防止主頁面初始化新答案
    window.hasRestoreEventWaiting = true

    // 延遲發送清除事件
    setTimeout(() => {
      // 發送清除事件
      window.dispatchEvent(new CustomEvent('experiment_state_clear'))
      console.log('[StateRestore] 用戶選擇清除數據')

      // 清除標記
      setTimeout(() => {
        window.hasRestoreEventWaiting = false
      }, 1000)
    }, 100)
  } catch (error) {
    console.error('[StateRestore] 清除數據失敗:', error)
    window.hasRestoreEventWaiting = false
  }
}

// 處理忽略
const handleIgnore = () => {
  console.log('[StateRestore] 忽略按鈕被點擊')
  alert('忽略按鈕被點擊！') // 添加測試提示
  showRestorePrompt.value = false
  console.log('[StateRestore] 用戶選擇忽略')
  // 清除標記，允許正常初始化
  window.hasRestoreEventWaiting = false
}

// 組件掛載時檢查 - 禁用彈窗但保留狀態持久化
onMounted(() => {
  // 初始化標記
  window.hasRestoreEventWaiting = false

  // 不檢查未完成的實驗，避免彈窗干擾，但保留狀態持久化功能
  console.log('[StateRestore] 狀態恢復彈窗已禁用，但狀態持久化功能保持正常')

  // 延遲檢查，確保其他組件已經初始化
  // setTimeout(() => {
  //   const hasIncompleteExperiment = checkForIncompleteExperiment()
  //   if (hasIncompleteExperiment) {
  //     // 如果有未完成的實驗，設置標記防止狀態被覆蓋
  //     window.hasRestoreEventWaiting = true
  //   }
  // }, 2000) // 增加延遲時間，確保主頁面完全加載
})

// 組件卸載時清理事件監聽器
onUnmounted(() => {
  // 清理可能的事件監聽器
})
</script>

<style scoped>
.state-restore-prompt {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 10000;
}

.restore-content {
  text-align: center;
  padding: 20px;
}

.restore-icon {
  font-size: 48px;
  color: #1890ff;
  margin-bottom: 20px;
}

.restore-text h3 {
  margin: 0 0 10px 0;
  color: #262626;
  font-size: 18px;
}

.restore-text p {
  margin: 0 0 20px 0;
  color: #595959;
  font-size: 14px;
}

.restore-info {
  background: #f5f5f5;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 24px;
  text-align: left;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.info-item:last-child {
  margin-bottom: 0;
}

.info-item .label {
  font-weight: 500;
  color: #262626;
}

.info-item .value {
  color: #595959;
}

.restore-actions {
  display: flex;
  gap: 12px;
  justify-content: center;
  flex-wrap: wrap;
  margin-top: 20px;
}

.restore-actions .ant-btn {
  min-width: 120px;
  z-index: 10000;
  position: relative;
  pointer-events: auto;
  cursor: pointer;
  user-select: none;
  -webkit-user-select: none;
  -moz-user-select: none;
  -ms-user-select: none;
}

.restore-actions .ant-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
}

.restore-actions .ant-btn:active {
  transform: translateY(0);
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}
</style>
