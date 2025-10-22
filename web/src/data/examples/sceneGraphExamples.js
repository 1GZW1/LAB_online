// 场景图示例数据
// 您可以自定义这些示例数据，包括提示词模板和JSON结果

import exampleImage1 from '@/assets/experiment_pics/日常/1.jpg'


// 室内场景示例数据
export const indoorSceneExample = {
  imageSrc: exampleImage1,
  // promptTemplate: `这是一个室内场景`,

  // 为每个阶段提供不同的场景图JSON数据
  stageGraphData: {
    // 阶段1：基础场景识别
    stage1: {
      'nodes': [
        { 'id': '室内场景', 'type': 'Scene', 'level': 1 }
      ],
      'edges': [],
      'hidden_attributes': [
        { 'entity_id': '室内场景', 'attribute_type': 'location', 'attribute_value': '室内' }
      ]
    },

    // 阶段2：区域划分
    stage2: {
      'nodes': [
        { 'id': '室内场景', 'type': 'Scene', 'level': 1 },
        { 'id': '主体区', 'type': 'Zone', 'level': 2 },
        { 'id': '背景区', 'type': 'Zone', 'level': 2 },
        { 'id': '女孩', 'type': 'Person', 'level': 3 },
        { 'id': '汉堡', 'type': 'Object', 'level': 4 },
        { 'id': '外套', 'type': 'Object', 'level': 4 },
        { 'id': '托盘', 'type': 'Object', 'level': 3 },
      ],
      'edges': [
        { 'source': '室内场景', 'target': '主体区', 'relationship': 'contains' },
        { 'source': '室内场景', 'target': '背景区', 'relationship': 'contains' },
        { 'source': '主体区', 'target': '女孩', 'relationship': 'contains' },
        { 'source': '女孩', 'target': '汉堡', 'relationship': 'holds' },
        { 'source': '女孩', 'target': '外套', 'relationship': 'wears' },
        { 'source': '主体区', 'target': '托盘', 'relationship': 'contains' },
        { 'source': '托盘', 'target': '女孩', 'relationship': 'left_of' }

      ],
      'hidden_attributes': [
        { 'entity_id': '室内场景', 'attribute_type': 'location', 'attribute_value': '室内' },
        { 'entity_id': '主体区', 'attribute_type': 'focus', 'attribute_value': '前景' },
        { 'entity_id': '背景区', 'attribute_type': 'focus', 'attribute_value': '背景' },
        { 'entity_id': '外套', 'attribute_type': 'focus', 'attribute_value': '红色' }
      ]
    },

    // 阶段3：主要实体识别
    stage3: {
      'nodes': [
        { 'id': '室内场景', 'type': 'Scene', 'level': 1 },
        { 'id': '主体区', 'type': 'Zone', 'level': 2 },
        { 'id': '背景区', 'type': 'Zone', 'level': 2 },
        { 'id': '女孩', 'type': 'Person', 'level': 3 },
        { 'id': '汉堡', 'type': 'Object', 'level': 4 },
        { 'id': '外套', 'type': 'Object', 'level': 4 },
        { 'id': '托盘', 'type': 'Object', 'level': 3 },
        { 'id': '窗户', 'type': 'Object', 'level': 3 },
      ],
      'edges': [
        { 'source': '室内场景', 'target': '主体区', 'relationship': 'contains' },
        { 'source': '室内场景', 'target': '背景区', 'relationship': 'contains' },
        { 'source': '主体区', 'target': '女孩', 'relationship': 'contains' },
        { 'source': '女孩', 'target': '汉堡', 'relationship': 'holds' },
        { 'source': '女孩', 'target': '外套', 'relationship': 'wears' },
        { 'source': '主体区', 'target': '托盘', 'relationship': 'contains' },
        { 'source': '背景区', 'target': '窗户', 'relationship': 'contains' },
        { 'source': '托盘', 'target': '女孩', 'relationship': 'left_of' }
      ],
      'hidden_attributes': [
        { 'entity_id': '室内场景', 'attribute_type': 'location', 'attribute_value': '室内' },
        { 'entity_id': '主体区', 'attribute_type': 'focus', 'attribute_value': '前景' },
        { 'entity_id': '背景区', 'attribute_type': 'focus', 'attribute_value': '背景' },
        { 'entity_id': '外套', 'attribute_type': 'focus', 'attribute_value': '红色' }
      ]
    },
    // 阶段4：完整细节分析
    stage4: {
      'nodes': [
        { 'id': '室内场景', 'type': 'Scene', 'level': 1 },
        { 'id': '主体区', 'type': 'Zone', 'level': 2 },
        { 'id': '背景区', 'type': 'Zone', 'level': 2 },
        { 'id': '女孩', 'type': 'Person', 'level': 3 },
        { 'id': '汉堡', 'type': 'Object', 'level': 4 },
        { 'id': '外套', 'type': 'Object', 'level': 4 },
        { 'id': '托盘', 'type': 'Object', 'level': 3 },
        { 'id': '窗户', 'type': 'Object', 'level': 3 },
        { 'id': '薯条', 'type': 'Object', 'level': 4 },
        { 'id': '沙拉', 'type': 'Object', 'level': 4 },
        { 'id': '奶昔', 'type': 'Object', 'level': 4 },

      ],
      'edges': [
        { 'source': '室内场景', 'target': '主体区', 'relationship': 'contains' },
        { 'source': '室内场景', 'target': '背景区', 'relationship': 'contains' },
        { 'source': '主体区', 'target': '女孩', 'relationship': 'contains' },
        { 'source': '女孩', 'target': '汉堡', 'relationship': 'holds' },
        { 'source': '女孩', 'target': '外套', 'relationship': 'wears' },
        { 'source': '主体区', 'target': '托盘', 'relationship': 'contains' },
        { 'source': '背景区', 'target': '窗户', 'relationship': 'contains' },
        { 'source': '托盘', 'target': '奶昔', 'relationship': 'contains' },
        { 'source': '托盘', 'target': '沙拉', 'relationship': 'contains' },
        { 'source': '托盘', 'target': '薯条', 'relationship': 'contains' },
        { 'source': '托盘', 'target': '女孩', 'relationship': 'left_of' },


      ],
      'hidden_attributes': [
        { 'entity_id': '室内场景', 'attribute_type': 'location', 'attribute_value': '室内' },
        { 'entity_id': '主体区', 'attribute_type': 'focus', 'attribute_value': '前景' },
        { 'entity_id': '背景区', 'attribute_type': 'focus', 'attribute_value': '背景' },
        { 'entity_id': '外套', 'attribute_type': 'focus', 'attribute_value': '红色' },
        { 'entity_id': '奶昔', 'attribute_type': 'focus', 'attribute_value': '粉红色' }

      ]
    },
  },

  // 阶段描述 - 您可以自定义这些文字内容
  stages: {
    stage1: {
      title: "阶段1",
      description: "这是一个室内场景，111"
    },
    stage2: {
      title: "阶段2",
      description: "一个穿着红色外套的女孩，手里拿着一个汉堡。旁边放置了一个托盘"
    },
    stage3: {
      title: "阶段3",
      description: "女孩后面有一扇窗户"
    },
    stage4: {
      title: "阶段4",
      description: "红色托盘上放着粉红色奶昔，沙拉和薯条，位于女孩左边"
    }
  },

  resultType: 'json'
}



// 导出所有示例数据
export const exampleCases = {
  case1: indoorSceneExample

}

// 默认导出室内场景示例
export default indoorSceneExample
