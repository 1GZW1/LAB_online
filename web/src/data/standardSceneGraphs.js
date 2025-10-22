// 標準場景圖數據示例
export const standardSceneGraphs = {
  // 示例1：室內場景
  indoor_scene: {
  "nodes": [
          {
            "id": "餐厅",
            "name": "餐厅",
            "type": "场景",
            "level": 1,
            "attributes": []
          },
          {
            "id": "主体区",
            "name": "主体区",
            "type": "场景",
            "level": 2,
          },
          {
            "id": "背景区",
            "name": "背景区",
            "type": "场景",
            "level": 2,
          },
          {
            "id": "托盘",
            "name": "托盘",
            "type": "物体",
            "level": 3,
            "attributes": ["红色", "塑料"]
          },
          {
            "id": "女孩",
            "name": "女孩",
            "type": "人物",
            "level": 3,
            "attributes": []
          },
          {
            "id": "奶昔",
            "name": "奶昔",
            "type": "物体",
            "level": 4,
            "attributes": ["粉色"]
          },
          {
            "id": "薯条",
            "name": "薯条",
            "type": "物体",
            "level": 4,
            "attributes": []
          },
          {
            "id": "沙拉",
            "name": "沙拉",
            "type": "物体",
            "level": 4,
            "attributes": []
          },
          {
            "id": "汉堡",
            "name": "汉堡",
            "type": "物体",
            "level": 4,
            "attributes": []
          },
          {
            "id": "外套",
            "name": "外套",
            "type": "物体",
            "level": 4,
            "attributes": ["红色"]
          },
          {
            "id": "发夹",
            "name": "发夹",
            "type": "物体",
            "level": 4,
            "attributes": ["红色"]
          },
          {
            "id": "窗户",
            "name": "窗户",
            "type": "物体",
            "level": 3,
            "attributes": []
          },
          {
            "id": "格栅",
            "name": "格栅",
            "type": "物体",
            "level": 3,
            "attributes": ["木质"]
          },
          {
            "id": "黄瓜片",
            "name": "黄瓜片",
            "type": "物体",
            "level": 5,
            "attributes": []
          },
          {
            "id": "上衣",
            "name": "上衣",
            "type": "物体",
            "level": 4,
            "attributes": ["黄色"]
          },
          {
            "id": "头发",
            "name": "头发",
            "type": "物体",
            "level": 4,
            "attributes": ["浅棕色"]
          }
        ],
        "edges": [
          { "source": "餐厅", "target": "主体区", "relationship": "包含" },
          { "source": "餐厅", "target": "背景区", "relationship": "包含" },
          { "source": "主体区", "target": "女孩", "relationship": "包含" },
          { "source": "主体区", "target": "托盘", "relationship": "包含" },
          { "source": "背景区", "target": "窗户", "relationship": "包含" },
          { "source": "背景区", "target": "格栅", "relationship": "包含" },
    
          { "source": "女孩", "target": "汉堡", "relationship": "拿着" },
          { "source": "女孩", "target": "外套", "relationship": "穿着" },
          { "source": "女孩", "target": "上衣", "relationship": "穿着" },
          { "source": "女孩", "target": "头发", "relationship": "有" },
          { "source": "女孩", "target": "发夹", "relationship": "戴着" },
          { "source": "女孩", "target": "窗户", "relationship": "在旁边" },
    
          { "source": "托盘", "target": "女孩", "relationship": "在左边" },
          { "source": "托盘", "target": "奶昔", "relationship": "支撑" },
          { "source": "托盘", "target": "薯条", "relationship": "支撑" },
          { "source": "托盘", "target": "沙拉", "relationship": "支撑" },
          { "source": "沙拉", "target": "黄瓜片", "relationship": "包含" },
      ]
  },

  2: {
    nodes: [
      {
                "id": "户外餐桌",
                "name": "户外餐桌",
                "type": "场景",
                "level": 1,
                "attributes": []
              },
              {
                "id": "主体区",
                "name": "主体区",
                "type": "场景",
                "level": 2,
              },
              {
                "id": "背景区",
                "name": "背景区",
                "type": "场景",
                "level": 2,
              },
              {
                "id": "桌子",
                "name": "桌子",
                "type": "物体",
                "level": 3,
                "attributes": ["木质"]
              },
              {
                "id": "砧板",
                "name": "砧板",
                "type": "物体",
                "level": 3,
                "attributes": ["白色"]
              },
              {
                "id": "盘子",
                "name": "盘子",
                "type": "物体",
                "level": 3,
                "attributes": []
              },
              {
                "id": "酸奶",
                "name": "酸奶",
                "type": "物体",
                "level": 3,
                "attributes": []
              },
              {
                "id": "橄榄油",
                "name": "橄榄油",
                "type": "物体",
                "level": 3,
                "attributes": []
              },
              {
                "id": "鹌鹑蛋",
                "name": "鹌鹑蛋",
                "type": "物体",
                "level": 4,
                "attributes": []
              },
              {
                "id": "胡萝卜",
                "name": "胡萝卜",
                "type": "物体",
                "level": 4,
                "attributes": []
              },
              {
                "id": "其他蔬菜",
                "name": "其他蔬菜",
                "type": "物体",
                "level": 4,
                "attributes": ["绿色"]
              },
              {
                "id": "刀",
                "name": "刀",
                "type": "物体",
                "level": 4,
                "attributes": []
              },
              {
                "id": "番茄",
                "name": "番茄",
                "type": "物体",
                "level": 4,
                "attributes": ["红色"]
              },
              {
                "id": "碗",
                "name": "碗",
                "type": "物体",
                "level": 4,
                "attributes": []
              },
              {
                "id": "虾仁",
                "name": "虾仁",
                "type": "物体",
                "level": 5,
                "attributes": []
              }
          ],
        
            "edges": [
              { "source": "户外餐桌", "target": "主体区", "relationship": "包含" },
              { "source": "户外餐桌", "target": "背景区", "relationship": "包含" },
              { "source": "主体区", "target": "盘子", "relationship": "包含" },
              { "source": "主体区", "target": "砧板", "relationship": "包含" },
              { "source": "主体区", "target": "橄榄油", "relationship": "包含" },
              { "source": "主体区", "target": "酸奶", "relationship": "包含" },
              { "source": "背景区", "target": "桌子", "relationship": "包含" },
        
              { "source": "桌子", "target": "砧板", "relationship": "支撑" },
              { "source": "桌子", "target": "盘子", "relationship": "支撑" },
              { "source": "桌子", "target": "橄榄油", "relationship": "支撑" },
              { "source": "桌子", "target": "酸奶", "relationship": "支撑" },
              { "source": "盘子", "target": "鹌鹑蛋", "relationship": "支撑" },
              { "source": "盘子", "target": "胡萝卜", "relationship": "支撑" },
              { "source": "盘子", "target": "其他蔬菜", "relationship": "支撑" },
              { "source": "砧板", "target": "盘子", "relationship": "在右边" },
              { "source": "酸奶", "target": "盘子", "relationship": "在后边" },
              { "source": "橄榄油", "target": "酸奶", "relationship": "在左边" },
              { "source": "砧板", "target": "刀", "relationship": "支撑" },
              { "source": "砧板", "target": "番茄", "relationship": "支撑" },
              { "source": "砧板", "target": "碗", "relationship": "支撑" },
              { "source": "碗", "target": "虾仁", "relationship": "里面" }
          ]
  },

  // 示例3：廚房場景
  3: {
    nodes: [
      {
                "id": "户外热狗比赛",
                "name": "户外热狗比赛",
                "type": "场景",
                "level": 1,
                "attributes": []
              },
              {
                "id": "主体区",
                "name": "主体区",
                "type": "场景",
                "level": 2,
              },
              {
                "id": "背景区",
                "name": "背景区",
                "type": "场景",
                "level": 2,
              },
              {
                "id": "参赛者",
                "name": "参赛者",
                "type": "人物",
                "level": 3,
                "attributes": []
              },
              {
                "id": "裁判",
                "name": "裁判",
                "type": "人物",
                "level": 3,
                "attributes": []
              },
              {
                "id": "工作人员",
                "name": "工作人员",
                "type": "人物",
                "level": 3,
                "attributes": []
              },
              {
                "id": "广告牌",
                "name": "广告牌",
                "type": "场景",
                "level": 3,
                "attributes": []
              },
              {
                "id": "海报",
                "name": "海报",
                "type": "场景",
                "level": 3,
                "attributes": []
              },
              {
                "id": "热狗模型",
                "name": "热狗模型",
                "type": "物体",
                "level": 3,
                "attributes": []
              },
              {
                "id": "桌子",
                "name": "桌子",
                "type": "物体",
                "level": 3,
                "attributes": []
              },
              {
                "id": "热狗",
                "name": "热狗",
                "type": "物体",
                "level": 4,
                "attributes": []
              },
              {
                "id": "T恤",
                "name": "T恤",
                "type": "物体",
                "level": 4,
                "attributes": ["白色"]
              },
              {
                "id": "棒球帽",
                "name": "棒球帽",
                "type": "物体",
                "level": 4,
                "attributes": ["绿色"]
              },
              {
                "id": "记分牌",
                "name": "记分牌",
                "type": "物体",
                "level": 4,
                "attributes": ["蓝色","黄色"]
              },
              {
                "id": "nathan's",
                "name": "nathan's",
                "type": "物体",
                "level": 4,
                "attributes": ["绿色"]
              }
          ],
        
            "edges": [
              { "source": "户外热狗比赛", "target": "主体区", "relationship": "包含" },
              { "source": "户外热狗比赛", "target": "背景区", "relationship": "包含" },
              { "source": "主体区", "target": "参赛者", "relationship": "包含" },
              { "source": "主体区", "target": "裁判", "relationship": "包含" },
              { "source": "主体区", "target": "工作人员", "relationship": "包含" },
              { "source": "主体区", "target": "桌子", "relationship": "包含" },
              { "source": "主体区", "target": "热狗模型", "relationship": "包含" },
              { "source": "背景区", "target": "广告牌", "relationship": "包含" },
              { "source": "背景区", "target": "海报", "relationship": "包含" },
        
              { "source": "工作人员", "target": "参赛者", "relationship": "在后面" },
              { "source": "工作人员", "target": "记分牌", "relationship": "拿着" },
              { "source": "裁判", "target": "参赛者", "relationship": "观看" },
              { "source": "裁判", "target": "棒球帽", "relationship": "戴着" },
              { "source": "参赛者", "target": "桌子", "relationship": "站在后面" },
              { "source": "参赛者", "target": "热狗", "relationship": "吃" },
              { "source": "参赛者", "target": "T恤", "relationship": "穿着" },
              { "source": "桌子", "target": "热狗", "relationship": "支撑" },
              { "source": "热狗模型", "target": "nathan's", "relationship": "贴着" },
              { "source": "热狗模型", "target": "工作人员", "relationship": "在上面" },
              { "source": "广告牌", "target": "工作人员", "relationship": "在后面" },
              { "source": "海报", "target": "广告牌", "relationship": "在后面" }
          ]
  },
  4: {
    nodes: [
      {
                "id": "室内",
                "name": "室内",
                "type": "场景",
                "level": 1,
                "attributes": []
              },
              {
                "id": "主体区",
                "name": "主体区",
                "type": "场景",
                "level": 2,
              },
              {
                "id": "背景区",
                "name": "背景区",
                "type": "场景",
                "level": 2,
              },
              {
                "id": "小男孩",
                "name": "小男孩",
                "type": "人物",
                "level": 3,
                "attributes": []
              },
              {
                "id": "泰迪熊",
                "name": "泰迪熊",
                "type": "物体",
                "level": 3,
                "attributes": ["棕色"]
              },
              {
                "id": "栏杆",
                "name": "栏杆",
                "type": "物体",
                "level": 3,
                "attributes": ["白色"]
              },
              {
                "id": "头发",
                "name": "头发",
                "type": "物体",
                "level": 4,
                "attributes": ["浅金色"]
              },
              {
                "id": "T恤",
                "name": "T恤",
                "type": "物体",
                "level": 4,
                "attributes": ["红色"]
              },
              {
                "id": "饼干",
                "name": "饼干",
                "type": "物体",
                "level": 4,
                "attributes": []
              },
              {
                "id": "蝴蝶结",
                "name": "蝴蝶结",
                "type": "物体",
                "level": 4,
                "attributes": ["红色"]
              },
              {
                "id": "标签",
                "name": "标签",
                "type": "物体",
                "level": 4,
                "attributes": ["白色"]
              }
          ],
        
            "edges": [
              { "source": "室内", "target": "主体区", "relationship": "包含" },
              { "source": "室内", "target": "背景区", "relationship": "包含" },
              { "source": "主体区", "target": "小男孩", "relationship": "包含" },
              { "source": "主体区", "target": "泰迪熊", "relationship": "包含" },
              { "source": "背景区", "target": "栏杆", "relationship": "包含" },
        
              { "source": "栏杆", "target": "小男孩", "relationship": "在后面" },
              { "source": "小男孩", "target": "头发", "relationship": "有" },
              { "source": "小男孩", "target": "T恤", "relationship": "穿着" },
              { "source": "小男孩", "target": "饼干", "relationship": "拿着" },
              { "source": "泰迪熊", "target": "小男孩", "relationship": "在左边" },
              { "source": "泰迪熊", "target": "蝴蝶结", "relationship": "戴着" },
              { "source": "泰迪熊", "target": "标签", "relationship": "有" }
          ]
  },
  5: {
    nodes: [
        {
                "id": "公园",
                "name": "公园",
                "type": "场景",
                "level": 1,
                "attributes": []
              },
              {
                "id": "主体区",
                "name": "主体区",
                "type": "场景",
                "level": 2,
              },
              {
                "id": "背景区",
                "name": "背景区",
                "type": "场景",
                "level": 2,
              },
              {
                "id": "长椅",
                "name": "长椅",
                "type": "物体",
                "level": 3,
                "attributes": ["绿色"]
              },
              {
                "id": "女人",
                "name": "女人",
                "type": "人物",
                "level": 3,
                "attributes": []
              },
              {
                "id": "柏油路",
                "name": "柏油路",
                "type": "场景",
                "level": 3,
                "attributes": []
              },
              {
                "id": "草地",
                "name": "草地",
                "type": "场景",
                "level": 3,
                "attributes": []
              },
              {
                "id": "杂志",
                "name": "杂志",
                "type": "物体",
                "level": 4,
                "attributes": []
              },
              {
                "id": "手提包",
                "name": "手提包",
                "type": "物体",
                "level": 4,
                "attributes": ["红棕色"]
              },
              {
                "id": "项链",
                "name": "项链",
                "type": "物体",
                "level": 4,
                "attributes": ["黄色"]
              },
              {
                "id": "墨镜",
                "name": "墨镜",
                "type": "物体",
                "level": 4,
                "attributes": ["黑色"]
              },
              {
                "id": "靴子",
                "name": "靴子",
                "type": "物体",
                "level": 4,
                "attributes": ["棕色"]
              },
              {
                "id": "T恤",
                "name": "T恤",
                "type": "物体",
                "level": 4,
                "attributes": ["白色"]
              },
              {
                "id": "头发",
                "name": "头发",
                "type": "物体",
                "level": 4,
                "attributes": ["棕色"]
              },
              {
                "id": "丝袜",
                "name": "丝袜",
                "type": "物体",
                "level": 4,
                "attributes": ["豹纹"]
              }
            ],
        
            "edges": [
              { "source": "公园", "target": "主体区", "relationship": "包含" },
              { "source": "公园", "target": "背景区", "relationship": "包含" },
              { "source": "主体区", "target": "女人", "relationship": "包含" },
              { "source": "主体区", "target": "长椅", "relationship": "包含" },
              { "source": "背景区", "target": "柏油路", "relationship": "包含" },
              { "source": "背景区", "target": "草地", "relationship": "包含" },
        
              { "source": "女人", "target": "T恤", "relationship": "穿着" },
              { "source": "女人", "target": "丝袜", "relationship": "穿着" },
              { "source": "女人", "target": "靴子", "relationship": "穿着" },
              { "source": "女人", "target": "手提包", "relationship": "支撑" },
              { "source": "女人", "target": "杂志", "relationship": "在阅读" },
              { "source": "女人", "target": "头发", "relationship": "有" },
              { "source": "女人", "target": "墨镜", "relationship": "戴着" },
              { "source": "女人", "target": "项链", "relationship": "戴着" },
              { "source": "女人", "target": "长椅", "relationship": "坐着" },
        
              { "source": "柏油路", "target": "长椅", "relationship": "支撑" },
              { "source": "草地", "target": "柏油路", "relationship": "在后面" }
          ]
  },
  6: {
    nodes: [
         {
                "id": "街景",
                "name": "街景",
                "type": "场景",
                "level": 1,
                "attributes": []
              },
              {
                "id": "主体区",
                "name": "主体区",
                "type": "场景",
                "level": 2,
              },
              {
                "id": "背景区",
                "name": "背景区",
                "type": "场景",
                "level": 2,
              },
              {
                "id": "行人",
                "name": "行人",
                "type": "人物",
                "level": 3,
                "attributes": []
              },
              {
                "id": "红绿灯",
                "name": "红绿灯",
                "type": "物体",
                "level": 3,
                "attributes": ["亮红灯"]
              },
              {
                "id": "汽车1",
                "name": "汽车1",
                "type": "物体",
                "level": 3,
                "attributes": ["黑色"]
              },
              {
                "id": "汽车2",
                "name": "汽车1",
                "type": "物体",
                "level": 3,
                "attributes": ["白色"]
              },
              {
                "id": "街道",
                "name": "街道",
                "type": "场景",
                "level": 3,
                "attributes": []
              },
              {
                "id": "人行道",
                "name": "人行道",
                "type": "场景",
                "level": 4,
                "attributes": []
              },
              {
                "id": "建筑",
                "name": "建筑",
                "type": "场景",
                "level": 3,
                "attributes": []
              },
              {
                "id": "树林",
                "name": "树林",
                "type": "场景",
                "level": 3,
                "attributes": []
              },
              {
                "id": "天空",
                "name": "天空",
                "type": "场景",
                "level": 3,
                "attributes": []
              },
              {
                "id": "背包",
                "name": "背包",
                "type": "物体",
                "level": 4,
                "attributes": ["黑色"]
              }
          ],
        
            "edges": [
              { "source": "街景", "target": "主体区", "relationship": "包含" },
              { "source": "街景", "target": "背景区", "relationship": "包含" },
              { "source": "主体区", "target": "行人", "relationship": "包含" },
              { "source": "主体区", "target": "红绿灯", "relationship": "包含" },
              { "source": "主体区", "target": "汽车1", "relationship": "包含" },
              { "source": "主体区", "target": "汽车2", "relationship": "包含" },
              { "source": "背景区", "target": "街道", "relationship": "包含" },
              { "source": "背景区", "target": "建筑", "relationship": "包含" },
              { "source": "背景区", "target": "树林", "relationship": "包含" },
              { "source": "背景区", "target": "天空", "relationship": "包含" },
        
              { "source": "街道", "target": "人行道", "relationship": "包含" },
              { "source": "行人", "target": "人行道", "relationship": "通过" },
              { "source": "行人", "target": "背包", "relationship": "背着" },
              { "source": "红绿灯", "target": "人行道", "relationship": "在旁边" },
              { "source": "汽车1", "target": "汽车2", "relationship": "在后面" },
              { "source": "汽车2", "target": "街道", "relationship": "行驶" }
          ]
  },
}

// 根據圖像描述獲取對應的標準場景圖
export const getStandardSceneGraph = (imageDescription) => {
  // 處理 null 或 undefined 的情況
  if (!imageDescription || typeof imageDescription !== 'string') {
    console.log('getStandardSceneGraph: 圖像描述為空，返回默認室內場景')
    return standardSceneGraphs.indoor_scene
  }

  const description = imageDescription.toLowerCase()

  if (description.includes('房間') || description.includes('室內') || description.includes('桌子') || description.includes('椅子')) {
    return standardSceneGraphs.indoor_scene
  } else if (description.includes('公園') || description.includes('戶外') || description.includes('樹木') || description.includes('長椅')) {
    return standardSceneGraphs.outdoor_scene
  } else if (description.includes('廚房') || description.includes('烹飪') || description.includes('爐子') || description.includes('冰箱')) {
    return standardSceneGraphs.kitchen_scene
  }

  // 默認返回室內場景
  return standardSceneGraphs.indoor_scene
}

// 每张具体图片对应的标准场景图
export const imageSceneGraphMapping = {
  // 地理类图片
  'img_地理_1': {
    nodes: [
      { id: "地理场景", name: "地理场景", type: "Scene", level: 1 },
      { id: "山脉", name: "山脉", type: "Object", level: 2 },
      { id: "河流", name: "河流", type: "Object", level: 2 },
      { id: "森林", name: "森林", type: "Object", level: 2 },
      { id: "山峰", name: "山峰", type: "Object", level: 3 },
      { id: "峡谷", name: "峡谷", type: "Object", level: 3 },
      { id: "瀑布", name: "瀑布", type: "Object", level: 3 }
    ],
    edges: [
      { source: "地理场景", target: "山脉", relationship: "contains", relationshipText: "包含" },
      { source: "地理场景", target: "河流", relationship: "contains", relationshipText: "包含" },
      { source: "地理场景", target: "森林", relationship: "contains", relationshipText: "包含" },
      { source: "山脉", target: "山峰", relationship: "contains", relationshipText: "包含" },
      { source: "山脉", target: "峡谷", relationship: "contains", relationshipText: "包含" },
      { source: "河流", target: "瀑布", relationship: "connects_to", relationshipText: "连接" },
      { source: "森林", target: "山脉", relationship: "near", relationshipText: "附近" }
    ]
  },

  'img_地理_2': {
    nodes: [
      { id: "地理场景", name: "地理场景", type: "Scene", level: 1 },
      { id: "海洋", name: "海洋", type: "Object", level: 2 },
      { id: "岛屿", name: "岛屿", type: "Object", level: 2 },
      { id: "沙滩", name: "沙滩", type: "Object", level: 2 },
      { id: "礁石", name: "礁石", type: "Object", level: 3 },
      { id: "椰子树", name: "椰子树", type: "Object", level: 3 },
      { id: "海浪", name: "海浪", type: "Object", level: 3 }
    ],
    edges: [
      { source: "地理场景", target: "海洋", relationship: "contains", relationshipText: "包含" },
      { source: "地理场景", target: "岛屿", relationship: "contains", relationshipText: "包含" },
      { source: "地理场景", target: "沙滩", relationship: "contains", relationshipText: "包含" },
      { source: "岛屿", target: "礁石", relationship: "contains", relationshipText: "包含" },
      { source: "岛屿", target: "椰子树", relationship: "contains", relationshipText: "包含" },
      { source: "海洋", target: "海浪", relationship: "contains", relationshipText: "包含" },
      { source: "沙滩", target: "海浪", relationship: "near", relationshipText: "附近" }
    ]
  },

  // 教育类图片
  'img_教育_1': {
    nodes: [
      { id: "教育场景", name: "教育场景", type: "Scene", level: 1 },
      { id: "教室", name: "教室", type: "Object", level: 2 },
      { id: "学生", name: "学生", type: "Person", level: 2 },
      { id: "老师", name: "老师", type: "Person", level: 2 },
      { id: "黑板", name: "黑板", type: "Object", level: 3 },
      { id: "课桌", name: "课桌", type: "Object", level: 3 },
      { id: "书本", name: "书本", type: "Object", level: 3 }
    ],
    edges: [
      { source: "教育场景", target: "教室", relationship: "contains", relationshipText: "包含" },
      { source: "教育场景", target: "学生", relationship: "contains", relationshipText: "包含" },
      { source: "教育场景", target: "老师", relationship: "contains", relationshipText: "包含" },
      { source: "教室", target: "黑板", relationship: "contains", relationshipText: "包含" },
      { source: "教室", target: "课桌", relationship: "contains", relationshipText: "包含" },
      { source: "学生", target: "课桌", relationship: "sits_on", relationshipText: "坐在" },
      { source: "学生", target: "书本", relationship: "holds", relationshipText: "拿着" },
      { source: "老师", target: "黑板", relationship: "in_front_of", relationshipText: "前面有" }
    ]
  },

  'img_教育_2': {
    nodes: [
      { id: "教育场景", name: "教育场景", type: "Scene", level: 1 },
      { id: "实验室", name: "实验室", type: "Object", level: 2 },
      { id: "学生", name: "学生", type: "Person", level: 2 },
      { id: "实验器材", name: "实验器材", type: "Object", level: 2 },
      { id: "显微镜", name: "显微镜", type: "Object", level: 3 },
      { id: "试管", name: "试管", type: "Object", level: 3 },
      { id: "实验台", name: "实验台", type: "Object", level: 3 }
    ],
    edges: [
      { source: "教育场景", target: "实验室", relationship: "contains", relationshipText: "包含" },
      { source: "教育场景", target: "学生", relationship: "contains", relationshipText: "包含" },
      { source: "教育场景", target: "实验器材", relationship: "contains", relationshipText: "包含" },
      { source: "实验室", target: "显微镜", relationship: "contains", relationshipText: "包含" },
      { source: "实验室", target: "试管", relationship: "contains", relationshipText: "包含" },
      { source: "实验室", target: "实验台", relationship: "contains", relationshipText: "包含" },
      { source: "学生", target: "实验台", relationship: "stands_on", relationshipText: "站在" },
      { source: "学生", target: "显微镜", relationship: "holds", relationshipText: "拿着" }
    ]
  },

  // 日常类图片
  'img_日常_1': {
    nodes: [
      { id: "日常场景", name: "日常场景", type: "Scene", level: 1 },
      { id: "家庭", name: "家庭", type: "Object", level: 2 },
      { id: "客厅", name: "客厅", type: "Object", level: 2 },
      { id: "沙发", name: "沙发", type: "Object", level: 3 },
      { id: "电视", name: "电视", type: "Object", level: 3 },
      { id: "茶几", name: "茶几", type: "Object", level: 3 }
    ],
    edges: [
      { source: "日常场景", target: "家庭", relationship: "contains", relationshipText: "包含" },
      { source: "家庭", target: "客厅", relationship: "contains", relationshipText: "包含" },
      { source: "客厅", target: "沙发", relationship: "contains", relationshipText: "包含" },
      { source: "客厅", target: "电视", relationship: "contains", relationshipText: "包含" },
      { source: "客厅", target: "茶几", relationship: "contains", relationshipText: "包含" },
      { source: "沙发", target: "茶几", relationship: "in_front_of", relationshipText: "前面有" },
      { source: "电视", target: "沙发", relationship: "in_front_of", relationshipText: "前面有" }
    ]
  },

  'img_日常_2': {
    nodes: [
      { id: "日常场景", name: "日常场景", type: "Scene", level: 1 },
      { id: "厨房", name: "厨房", type: "Object", level: 2 },
      { id: "厨师", name: "厨师", type: "Person", level: 2 },
      { id: "炉子", name: "炉子", type: "Object", level: 2 },
      { id: "平底锅", name: "平底锅", type: "Object", level: 3 },
      { id: "食材", name: "食材", type: "Object", level: 3 },
      { id: "冰箱", name: "冰箱", type: "Object", level: 3 }
    ],
    edges: [
      { source: "日常场景", target: "厨房", relationship: "contains", relationshipText: "包含" },
      { source: "日常场景", target: "厨师", relationship: "contains", relationshipText: "包含" },
      { source: "日常场景", target: "炉子", relationship: "contains", relationshipText: "包含" },
      { source: "厨房", target: "平底锅", relationship: "contains", relationshipText: "包含" },
      { source: "厨房", target: "食材", relationship: "contains", relationshipText: "包含" },
      { source: "厨房", target: "冰箱", relationship: "contains", relationshipText: "包含" },
      { source: "厨师", target: "炉子", relationship: "uses", relationshipText: "使用" },
      { source: "炉子", target: "平底锅", relationship: "supports", relationshipText: "支撑" }
    ]
  },

  // 生物类图片
  'img_生物_1': {
    nodes: [
      { id: "生物场景", name: "生物场景", type: "Scene", level: 1 },
      { id: "动物", name: "动物", type: "Object", level: 2 },
      { id: "植物", name: "植物", type: "Object", level: 2 },
      { id: "环境", name: "环境", type: "Object", level: 2 },
      { id: "狮子", name: "狮子", type: "Animal", level: 3 },
      { id: "草原", name: "草原", type: "Object", level: 3 },
      { id: "树木", name: "树木", type: "Object", level: 3 }
    ],
    edges: [
      { source: "生物场景", target: "动物", relationship: "contains", relationshipText: "包含" },
      { source: "生物场景", target: "植物", relationship: "contains", relationshipText: "包含" },
      { source: "生物场景", target: "环境", relationship: "contains", relationshipText: "包含" },
      { source: "动物", target: "狮子", relationship: "contains", relationshipText: "包含" },
      { source: "植物", target: "树木", relationship: "contains", relationshipText: "包含" },
      { source: "环境", target: "草原", relationship: "contains", relationshipText: "包含" },
      { source: "狮子", target: "草原", relationship: "stands_on", relationshipText: "站在" },
      { source: "树木", target: "草原", relationship: "stands_on", relationshipText: "站在" }
    ]
  },

  'img_生物_2': {
    nodes: [
      { id: "生物场景", name: "生物场景", type: "Scene", level: 1 },
      { id: "海洋", name: "海洋", type: "Object", level: 2 },
      { id: "鱼类", name: "鱼类", type: "Object", level: 2 },
      { id: "珊瑚", name: "珊瑚", type: "Object", level: 2 },
      { id: "鲨鱼", name: "鲨鱼", type: "Animal", level: 3 },
      { id: "海豚", name: "海豚", type: "Animal", level: 3 },
      { id: "海草", name: "海草", type: "Object", level: 3 }
    ],
    edges: [
      { source: "生物场景", target: "海洋", relationship: "contains", relationshipText: "包含" },
      { source: "生物场景", target: "鱼类", relationship: "contains", relationshipText: "包含" },
      { source: "生物场景", target: "珊瑚", relationship: "contains", relationshipText: "包含" },
      { source: "鱼类", target: "鲨鱼", relationship: "contains", relationshipText: "包含" },
      { source: "鱼类", target: "海豚", relationship: "contains", relationshipText: "包含" },
      { source: "珊瑚", target: "海草", relationship: "contains", relationshipText: "包含" },
      { source: "鲨鱼", target: "海洋", relationship: "inside", relationshipText: "内部" },
      { source: "海豚", target: "海洋", relationship: "inside", relationshipText: "内部" }
    ]
  }
}

// 根据图片ID获取对应的标准场景图
export const getStandardSceneGraphByImageId = (imageId) => {
  return imageSceneGraphMapping[imageId] || null
}

// 根据图片路径生成图片ID
export const generateImageIdFromPath = (imagePath) => {
  if (!imagePath) return ''

  // 从路径中提取类别和序号
  const pathParts = imagePath.split('/')
  const fileName = pathParts[pathParts.length - 1]
  const nameWithoutExt = fileName.split('.')[0]

  // 尝试从路径中提取类别信息
  if (imagePath.includes('地理')) {
    return `img_地理_${nameWithoutExt}`
  } else if (imagePath.includes('教育')) {
    return `img_教育_${nameWithoutExt}`
  } else if (imagePath.includes('日常')) {
    return `img_日常_${nameWithoutExt}`
  } else if (imagePath.includes('生物')) {
    return `img_生物_${nameWithoutExt}`
  }

  // 如果无法从路径提取，使用hash生成
  let hash = 0
  for (let i = 0; i < imagePath.length; i++) {
    const char = imagePath.charCodeAt(i)
    hash = (hash << 5) - hash + char
    hash = hash & hash
  }
  return `img_${Math.abs(hash).toString(36)}`
}