// 调试图片映射关系的工具
import {
  getStandardSceneGraphByImagePath,
  hasStandardSceneGraph,
  dailyImageMapping,
  imageSceneGraphMapping
} from '@/data/imageSceneGraphMapping.js'
import { standardSceneGraphs } from '@/data/standardSceneGraphs.js'

/**
 * 调试特定图片路径的映射
 */
export function debugImageMapping(imagePath) {
  console.group(`[调试] 图片映射: ${imagePath}`)

  try {
    // 1. 检查路径解析
    const pathParts = imagePath.split('/')
    const fileName = pathParts[pathParts.length - 1]
    console.log('🔍 路径分析:')
    console.log('  - 完整路径:', imagePath)
    console.log('  - 路径部分:', pathParts)
    console.log('  - 文件名:', fileName)

    // 2. 检查类别识别
    let category = null
    for (const part of pathParts) {
      if (imageSceneGraphMapping[part]) {
        category = part
        break
      }
    }
    console.log('  - 识别类别:', category)

    // 3. 检查文件映射
    if (category) {
      const mapping = imageSceneGraphMapping[category]
      const sceneGraphKey = mapping[fileName]
      console.log('🗂️ 文件映射:')
      console.log('  - 类别映射:', mapping)
      console.log('  - 文件对应key:', sceneGraphKey)

      // 4. 检查场景图数据
      if (sceneGraphKey) {
        const sceneGraph = standardSceneGraphs[sceneGraphKey]
        console.log('📊 场景图数据:')
        console.log('  - 场景图存在:', !!sceneGraph)
        if (sceneGraph) {
          console.log('  - 节点数量:', sceneGraph.nodes?.length || 0)
          console.log('  - 边数量:', sceneGraph.edges?.length || 0)
        }
      }
    }

    // 5. 测试函数调用
    console.log('🧪 函数测试:')
    const hasMapping = hasStandardSceneGraph(imagePath)
    const sceneGraph = getStandardSceneGraphByImagePath(imagePath)
    console.log('  - hasStandardSceneGraph:', hasMapping)
    console.log('  - getStandardSceneGraphByImagePath:', !!sceneGraph)

    return {
      success: !!sceneGraph,
      category,
      fileName,
      sceneGraph,
      hasMapping
    }

  } catch (error) {
    console.error('❌ 调试过程中出错:', error)
    return {
      success: false,
      error: error.message
    }
  } finally {
    console.groupEnd()
  }
}

/**
 * 测试所有日常类别的映射
 */
export function testAllDailyMappings() {
  console.group('[调试] 测试所有日常映射')

  const results = []
  for (const [fileName, sceneGraphKey] of Object.entries(dailyImageMapping)) {
    const testPath1 = `/assets/experiment_pics/日常/${fileName}`
    const testPath2 = `src/assets/experiment_pics/日常/${fileName}`
    const testPath3 = `/src/assets/experiment_pics/%E6%97%A5%E5%B8%B8/${fileName}` // URL编码的路径

    console.log(`\n测试文件: ${fileName}`)

    const result1 = debugImageMapping(testPath1)
    const result2 = debugImageMapping(testPath2)
    const result3 = debugImageMapping(testPath3)

    results.push({
      fileName,
      sceneGraphKey,
      absolutePath: { path: testPath1, ...result1 },
      relativePath: { path: testPath2, ...result2 },
      encodedPath: { path: testPath3, ...result3 }
    })
  }

  console.groupEnd()
  return results
}

/**
 * 检查当前选择的图片
 */
export function debugCurrentSelectedImage() {
  console.group('[调试] 当前选择的图片')

  try {
    // 从localStorage获取当前图片
    const imagePath = localStorage.getItem('lab_selected_image_path')
    const imageId = localStorage.getItem('lab_selected_image_id')

    console.log('💾 存储信息:')
    console.log('  - lab_selected_image_path:', imagePath)
    console.log('  - lab_selected_image_id:', imageId)

    if (imagePath) {
      const result = debugImageMapping(imagePath)
      console.log('🎯 映射结果:', result)
      return result
    } else {
      console.warn('⚠️ 没有找到选择的图片路径')
      return null
    }

  } catch (error) {
    console.error('❌ 调试当前图片失败:', error)
    return null
  } finally {
    console.groupEnd()
  }
}
