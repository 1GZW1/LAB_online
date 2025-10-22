# 實驗狀態持久化使用指南

## 概述

本系統實現了完整的實驗狀態持久化功能，確保用戶在頁面刷新、瀏覽器關閉重開、或在不同步驟間切換時，不會丟失已完成的實驗進度和數據。

## 功能特性

### 1. 自動狀態保存
- **實時保存**：用戶輸入時自動保存到 localStorage
- **步驟切換保存**：每次進入下一步時保存當前狀態
- **頁面刷新保存**：頁面刷新前自動保存狀態

### 2. 智能狀態恢復
- **頁面刷新恢復**：刷新頁面後自動恢復到之前的步驟
- **步驟間切換恢復**：在不同步驟間切換時保持數據完整性
- **數據完整性檢查**：檢查保存的數據是否完整

### 3. 用戶友好的恢復提示
- **恢復確認彈窗**：檢測到未完成實驗時顯示恢復選項
- **數據完整性顯示**：顯示已保存的數據類型（圖片、描述、場景圖、評估）
- **最後更新時間**：顯示數據最後保存的時間

## 技術實現

### 1. 統一狀態管理器 (`experimentStateManager.js`)

```javascript
// 導入狀態管理器
import experimentStateManager from '@/utils/experimentStateManager'

// 保存狀態
experimentStateManager.saveStep3Data(promptInputs, imageDescription)
experimentStateManager.saveStep4Data(generationResults, sceneGraphData, ...)
experimentStateManager.saveStep5Data(planList, executionSteps, ...)

// 恢復狀態
const step3Data = experimentStateManager.getStep3Data()
const step4Data = experimentStateManager.getStep4Data()
const step5Data = experimentStateManager.getStep5Data()
```

### 2. 組件級狀態管理

每個步驟組件都實現了：
- **狀態恢復函數**：組件掛載時自動恢復狀態
- **狀態保存函數**：數據變化時自動保存
- **Watch 監聽器**：監聽關鍵數據變化並自動保存

### 3. 全局狀態恢復組件

`ExperimentStateRestore.vue` 組件提供：
- 頁面加載時檢查未完成的實驗
- 顯示恢復確認彈窗
- 提供清除數據選項

## 數據結構

### 保存的數據類型

1. **基礎信息**
   - 選中的圖片路徑和描述
   - 當前步驟編號
   - 最後更新時間

2. **Step3 數據**
   - 多階段描述輸入
   - 圖片描述結果
   - 自定義階段配置

3. **Step4 數據**
   - 生成結果列表
   - 場景圖數據
   - 3D 場景圖數據
   - 視圖模式設置

4. **Step5 數據**
   - 執行步驟列表
   - 評估結果
   - 生成的場景圖
   - 標準場景圖

## 使用場景

### 1. 正常使用流程
1. 用戶開始實驗，選擇圖片
2. 輸入多階段描述，系統自動保存
3. 生成場景圖，結果自動保存
4. 進行評估，結果自動保存
5. 完成實驗

### 2. 頁面刷新場景
1. 用戶在任意步驟刷新頁面
2. 系統檢測到未完成的實驗
3. 顯示恢復確認彈窗
4. 用戶選擇恢復，自動跳轉到之前的步驟
5. 所有數據完整恢復

### 3. 步驟間切換場景
1. 用戶在 Step4 完成場景圖生成
2. 返回 Step3 修改描述
3. 再次進入 Step4，場景圖數據仍然存在
4. 無需重新生成

## 配置選項

### 1. 存儲鍵名配置

```javascript
const STORAGE_KEYS = {
  SELECTED_IMAGE_PATH: 'lab_selected_image_path',
  STAGE_OBJECTS: 'lab_stage_objects',
  GENERATION_RESULTS: 'lab_generation_results',
  // ... 更多鍵名
}
```

### 2. 數據完整性檢查

```javascript
const integrity = experimentStateManager.checkDataIntegrity()
// 返回：
// {
//   hasImage: true,
//   hasStep3Data: true,
//   hasStep4Data: false,
//   hasStep5Data: false,
//   lastUpdate: "1703123456789"
// }
```

## 故障排除

### 1. 數據未保存
- 檢查瀏覽器是否支持 localStorage
- 檢查 localStorage 是否已滿
- 查看控制台錯誤信息

### 2. 狀態恢復失敗
- 檢查數據格式是否正確
- 查看控制台錯誤信息
- 嘗試清除數據重新開始

### 3. 數據不完整
- 檢查網絡連接
- 確認所有步驟都正常完成
- 查看數據完整性檢查結果

## 最佳實踐

### 1. 開發建議
- 在組件掛載時調用 `restoreState()`
- 在數據變化時調用 `saveState()`
- 使用 `isStateRestored` 標記避免重複保存

### 2. 用戶體驗
- 提供清晰的恢復提示
- 顯示數據完整性信息
- 允許用戶選擇是否恢復

### 3. 性能優化
- 避免頻繁的 localStorage 操作
- 使用防抖機制減少保存頻率
- 定期清理過期數據

## 更新日誌

### v1.0.0 (2024-01-01)
- 實現基礎狀態持久化功能
- 支持三個步驟的狀態保存和恢復
- 添加全局狀態恢復組件
- 實現數據完整性檢查

## 聯繫支持

如有問題或建議，請聯繫開發團隊或查看項目文檔。
