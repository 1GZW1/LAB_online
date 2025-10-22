# 示例数据说明文档

## 概述
此目录包含用于场景图生成组件的示例数据。您可以通过修改这些文件来自定义示例内容。

## 文件结构
```
web/src/data/examples/
├── sceneGraphExamples.js    # 主要的示例数据文件
└── README.md               # 本说明文档
```

## 如何自定义示例数据

### 1. 修改现有示例

编辑 `sceneGraphExamples.js` 文件中的 `indoorSceneExample` 或 `biologicalSceneExample` 对象：

```javascript
export const indoorSceneExample = {
  imageSrc: exampleImage1,           // 图片来源（通常不需要修改）
  promptTemplate: `您的自定义提示词`,    // 修改此处的提示词模板
  
  // 修改场景图JSON数据
  sceneGraphData: {
    'nodes': [
      // 添加、删除或修改节点
      {'id': '您的节点名称', 'type': '节点类型', 'level': 1}
    ],
    'edges': [
      // 添加、删除或修改边
      {'source': '源节点', 'target': '目标节点', 'relationship': '关系类型'}
    ],
    'hidden_attributes': [
      // 添加、删除或修改隐藏属性
      {'entity_id': '实体ID', 'attribute_type': '属性类型', 'attribute_value': '属性值'}
    ]
  },
  
  // 修改各阶段的描述文字
  stages: {
    stage1: {
      title: "阶段1",
      description: "您的自定义阶段1描述"
    },
    stage2: {
      title: "阶段2", 
      description: "您的自定义阶段2描述"
    },
    stage3: {
      title: "阶段3",
      description: "您的自定义阶段3描述"
    },
    stage4: {
      title: "阶段4",
      description: "您的自定义阶段4描述"
    }
  },
  
  resultType: 'json'  // 结果类型：'json' 或 'markdown'
}
```

### 2. 添加新的示例

在 `sceneGraphExamples.js` 文件中：

1. 创建新的示例对象：
```javascript
export const yourNewExample = {
  imageSrc: yourImageImport,
  promptTemplate: `您的提示词`,
  sceneGraphData: { /* 您的场景图数据 */ },
  stages: { /* 您的阶段描述 */ },
  resultType: 'json'
}
```

2. 将新示例添加到 `exampleCases` 对象：
```javascript
export const exampleCases = {
  case1: indoorSceneExample,
  case2: biologicalSceneExample,
  case3: yourNewExample  // 添加您的新示例
}
```

3. 在组件中更新选择器以包含新的案例。

### 3. 数据结构说明

#### 节点（nodes）
- `id`: 节点的唯一标识符
- `type`: 节点类型（Scene, Zone, Object, Part, Person, Animal等）
- `level`: 层级（1-4，1为最高层级）

#### 边（edges）
- `source`: 源节点ID
- `target`: 目标节点ID  
- `relationship`: 关系类型（contains, interacts_with, wears等）

#### 隐藏属性（hidden_attributes）
- `entity_id`: 实体ID（对应节点的ID）
- `attribute_type`: 属性类型（color, material, size, age等）
- `attribute_value`: 属性值

### 4. 注意事项

- 修改文件后，开发服务器会自动重新加载
- 确保JSON数据格式正确，避免语法错误
- 节点ID在同一个场景图中必须唯一
- 边的source和target必须对应存在的节点ID
- 建议先备份原始数据，然后进行修改

### 5. 示例用途

这些示例数据用于：
- 展示多阶段图像描述的工作流程
- 提供场景图可视化的测试数据
- 帮助用户理解输入输出格式
- 作为用户自定义的起点和参考

## 支持的图片格式

目前支持常见的图片格式：
- JPG/JPEG
- PNG
- GIF
- WebP

图片应放置在 `web/src/assets/experiment_pics/` 目录下的相应分类文件夹中。
