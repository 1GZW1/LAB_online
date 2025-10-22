// 测试图片映射关系的工具函数
import {
  getStandardSceneGraphByImagePath,
  imageSceneGraphMapping,
  dailyImageMapping
} from '@/data/imageSceneGraphMapping.js'
import { standardSceneGraphs } from '@/data/standardSceneGraphs.js'

/**
 * 测试所有图片映射关系
 */
export function testAllImageMappings() {
  console.log('=== 开始测试图片映射关系 ===')

  const results = []

  // 测试日常类别的映射
  console.log('\n--- 测试日常类别映射 ---')
  for (const [fileName, sceneGraphKey] of Object.entries(dailyImageMapping)) {
    const testPath = `/assets/experiment_pics/日常/${fileName}`
    const result = testImageMapping(testPath, fileName, sceneGraphKey)
    results.push(result)
  }

  // 统计结果
  const successCount = results.filter(r => r.success).length
  const totalCount = results.length

  console.log(`\n=== 映射测试结果 ===`)
  console.log(`成功: ${successCount}/${totalCount}`)
  console.log(`失败: ${totalCount - successCount}/${totalCount}`)

  if (totalCount - successCount > 0) {
    console.log('\n失败的映射:')
    results.filter(r => !r.success).forEach(r => {
      console.log(`- ${r.fileName}: ${r.error}`)
    })
  }

  return {
    success: successCount === totalCount,
    successCount,
    totalCount,
    results
  }
}

/**
 * 测试单个图片映射
 */
function testImageMapping(imagePath, fileName, expectedSceneGraphKey) {
  try {
    // 测试获取标准场景图
    const sceneGraph = getStandardSceneGraphByImagePath(imagePath)

    if (!sceneGraph) {
      return {
        success: false,
        fileName,
        imagePath,
        expectedKey: expectedSceneGraphKey,
        error: '未找到对应的标准场景图'
      }
    }

    // 验证场景图数据结构
    if (!sceneGraph.nodes || !sceneGraph.edges) {
      return {
        success: false,
        fileName,
        imagePath,
        expectedKey: expectedSceneGraphKey,
        error: '场景图数据结构不完整，缺少nodes或edges'
      }
    }

    // 检查节点和边的数量
    const nodeCount = sceneGraph.nodes.length
    const edgeCount = sceneGraph.edges.length

    if (nodeCount === 0) {
      return {
        success: false,
        fileName,
        imagePath,
        expectedKey: expectedSceneGraphKey,
        error: '场景图没有节点'
      }
    }

    console.log(`✓ ${fileName} -> ${expectedSceneGraphKey} (${nodeCount}个节点, ${edgeCount}个边)`)

    return {
      success: true,
      fileName,
      imagePath,
      expectedKey: expectedSceneGraphKey,
      actualSceneGraph: sceneGraph,
      nodeCount,
      edgeCount
    }

  } catch (error) {
    return {
      success: false,
      fileName,
      imagePath,
      expectedKey: expectedSceneGraphKey,
      error: error.message
    }
  }
}

/**
 * 检查标准场景图数据的完整性
 */
export function validateStandardSceneGraphs() {
  console.log('=== 验证标准场景图数据完整性 ===')

  const requiredKeys = Object.values(dailyImageMapping)
  const missingKeys = []
  const invalidKeys = []

  for (const key of requiredKeys) {
    if (!standardSceneGraphs[key]) {
      missingKeys.push(key)
    } else {
      const sceneGraph = standardSceneGraphs[key]
      if (!sceneGraph.nodes || !sceneGraph.edges) {
        invalidKeys.push(key)
      }
    }
  }

  if (missingKeys.length > 0) {
    console.log('❌ 缺少的场景图数据:', missingKeys)
  }

  if (invalidKeys.length > 0) {
    console.log('❌ 数据结构不完整的场景图:', invalidKeys)
  }

  if (missingKeys.length === 0 && invalidKeys.length === 0) {
    console.log('✓ 所有标准场景图数据都完整')
    return true
  }

  return false
}

/**
 * 显示映射概览
 */
export function showMappingOverview() {
  console.log('=== 图片映射概览 ===')

  console.log('\n日常类别映射:')
  for (const [fileName, sceneGraphKey] of Object.entries(dailyImageMapping)) {
    const sceneGraph = standardSceneGraphs[sceneGraphKey]
    if (sceneGraph) {
      const nodeCount = sceneGraph.nodes ? sceneGraph.nodes.length : 0
      const edgeCount = sceneGraph.edges ? sceneGraph.edges.length : 0
      console.log(`  ${fileName} -> ${sceneGraphKey} (${nodeCount}节点, ${edgeCount}边)`)
    } else {
      console.log(`  ${fileName} -> ${sceneGraphKey} (❌ 场景图不存在)`)
    }
  }
}

// 导出一个便捷的测试函数
export function runAllTests() {
  console.log('🧪 开始完整的映射测试...\n')

  // 1. 验证标准场景图数据
  const dataValid = validateStandardSceneGraphs()

  // 2. 显示映射概览
  showMappingOverview()

  // 3. 测试所有映射
  const testResult = testAllImageMappings()

  console.log('\n🎯 测试完成!')
  return {
    dataValid,
    mappingTestResult: testResult
  }
}

export default {
  testAllImageMappings,
  validateStandardSceneGraphs,
  showMappingOverview,
  runAllTests
}
