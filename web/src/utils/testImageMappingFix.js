// 测试图片映射修复的脚本
import { debugCurrentSelectedImage, testAllDailyMappings } from './debugImageMapping.js'

/**
 * 在浏览器控制台运行的测试函数
 */
export function runImageMappingTests() {
  console.log('🧪 开始图片映射测试...')

  // 1. 测试所有日常映射
  console.log('\n=== 测试所有日常映射 ===')
  const allResults = testAllDailyMappings()

  // 2. 测试当前选择的图片
  console.log('\n=== 测试当前选择的图片 ===')
  const currentResult = debugCurrentSelectedImage()

  // 3. 总结结果
  console.log('\n=== 测试总结 ===')
  const successCount = allResults.filter(r => r.absolutePath.success || r.relativePath.success).length
  console.log(`映射成功率: ${successCount}/${allResults.length}`)

  if (currentResult) {
    console.log(`当前图片映射: ${currentResult.success ? '✅ 成功' : '❌ 失败'}`)
  } else {
    console.log('当前图片映射: ⚠️ 未选择图片')
  }

  return {
    allResults,
    currentResult,
    successCount,
    totalCount: allResults.length
  }
}

/**
 * 测试特定图片路径
 */
export function testSpecificImagePath(imagePath) {
  console.log(`🔍 测试特定路径: ${imagePath}`)
  return debugImageMapping(imagePath)
}

// 在开发环境下自动运行测试
if (process.env.NODE_ENV === 'development') {
  window.testImageMapping = {
    runImageMappingTests,
    testSpecificImagePath,
    debugCurrentSelectedImage,
    testAllDailyMappings
  }

  console.log('📋 图片映射测试工具已加载到 window.testImageMapping')
  console.log('可用命令:')
  console.log('  - window.testImageMapping.runImageMappingTests() // 运行完整测试')
  console.log('  - window.testImageMapping.debugCurrentSelectedImage() // 调试当前图片')
  console.log('  - window.testImageMapping.testSpecificImagePath(path) // 测试特定路径')
}
