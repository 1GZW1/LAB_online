// 图片到标准场景图的映射关系
import { standardSceneGraphs } from './standardSceneGraphs.js'

// 日常类别图片映射 (按照文件名顺序)
export const dailyImageMapping = {
  '1.jpg': 'indoor_scene',     // 对应 standardSceneGraphs.indoor_scene
  '2.png': '2',                // 对应 standardSceneGraphs[2] 
  '3.jpg': '3',                // 对应 standardSceneGraphs[3]
  '4.jpg': '4',                // 对应 standardSceneGraphs[4]
  '5.jpg': '5',                // 对应 standardSceneGraphs[5]
  '6.jpg': '6'                 // 对应 standardSceneGraphs[6]
}

// 完整的图片映射系统
export const imageSceneGraphMapping = {
  日常: dailyImageMapping,
  // 如需要可以扩展其他类别
  // 教育: educationImageMapping,
  // 地理: geographyImageMapping,
  // 生物: biologyImageMapping
}

/**
 * 根据图片路径获取对应的标准场景图
 * @param {string} imagePath - 图片路径
 * @returns {object|null} 标准场景图数据
 */
export const getStandardSceneGraphByImagePath = (imagePath) => {
  if (!imagePath) return null

  try {
    // 从路径中提取类别和文件名，处理URL编码
    const decodedPath = decodeURIComponent(imagePath)
    const pathParts = decodedPath.split('/')
    const fileName = pathParts[pathParts.length - 1] // 获取文件名

    console.log('[ImageMapping] 原始路径:', imagePath)
    console.log('[ImageMapping] 解码路径:', decodedPath)
    console.log('[ImageMapping] 路径部分:', pathParts)
    console.log('[ImageMapping] 文件名:', fileName)

    // 查找类别
    let category = null
    for (const part of pathParts) {
      if (imageSceneGraphMapping[part]) {
        category = part
        break
      }
    }

    console.log('[ImageMapping] 找到类别:', category)

    if (!category) {
      console.warn('[ImageMapping] 未找到图片类别:', imagePath)
      console.warn('[ImageMapping] 可用类别:', Object.keys(imageSceneGraphMapping))
      return null
    }

    // 获取文件名对应的场景图key
    const sceneGraphKey = imageSceneGraphMapping[category][fileName]
    console.log('[ImageMapping] 查找场景图key:', fileName, '->', sceneGraphKey)
    console.log('[ImageMapping] 可用文件映射:', Object.keys(imageSceneGraphMapping[category]))

    if (!sceneGraphKey) {
      console.warn('[ImageMapping] 未找到文件映射:', fileName, 'in category:', category)
      return null
    }

    // 获取标准场景图数据
    const sceneGraph = standardSceneGraphs[sceneGraphKey]
    console.log('[ImageMapping] 查找标准场景图:', sceneGraphKey, '->', !!sceneGraph)

    if (!sceneGraph) {
      console.warn('[ImageMapping] 未找到场景图数据:', sceneGraphKey)
      console.warn('[ImageMapping] 可用场景图keys:', Object.keys(standardSceneGraphs))
      return null
    }

    console.log('[ImageMapping] ✅ 成功映射:', fileName, '->', sceneGraphKey, '-> 场景:', sceneGraph.nodes?.[0]?.name)
    return sceneGraph

  } catch (error) {
    console.error('[ImageMapping] 映射失败:', error, 'for path:', imagePath)
    return null
  }
}

/**
 * 根据图片信息获取标准场景图
 * @param {object} imageInfo - 图片信息对象 {path, description}
 * @returns {object|null} 标准场景图数据
 */
export const getStandardSceneGraphByImageInfo = (imageInfo) => {
  if (!imageInfo || !imageInfo.path) return null
  return getStandardSceneGraphByImagePath(imageInfo.path)
}

/**
 * 检查图片是否有对应的标准场景图
 * @param {string} imagePath - 图片路径
 * @returns {boolean} 是否有对应的标准场景图
 */
export const hasStandardSceneGraph = (imagePath) => {
  return getStandardSceneGraphByImagePath(imagePath) !== null
}

export default {
  imageSceneGraphMapping,
  getStandardSceneGraphByImagePath,
  getStandardSceneGraphByImageInfo,
  hasStandardSceneGraph
}