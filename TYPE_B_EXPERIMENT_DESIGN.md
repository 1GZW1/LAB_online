# Type B 实验数据库设计与用户数据隔离方案

## 概述

为了解决 Type B 实验中学生数据混乱和公用的问题，设计了专门的数据库表结构和状态管理系统，确保每个用户的实验数据完全隔离。

## 数据库设计

### 1. 核心设计理念

- **会话隔离**：每个用户的每次实验执行都创建独立的会话
- **步骤数据分离**：不同步骤的数据存储在独立的表中
- **用户权限控制**：严格的用户身份验证和数据访问控制
- **数据完整性**：保证数据的一致性和完整性

### 2. 数据表结构

#### 2.1 主会话表 (`typeb_experiment_sessions`)

存储每个用户的实验会话信息：

```sql
- id: 会话主键
- session_id: 唯一会话标识符 (UUID)
- user_id: 用户ID (外键)
- experiment_id: 实验ID (外键)
- status: 会话状态 (active/paused/completed/abandoned)
- current_step: 当前步骤 (3/4/5)
- created_at: 创建时间
- updated_at: 更新时间
- completed_at: 完成时间
- session_config: 会话配置 (JSON)
```

#### 2.2 Step 3 数据表 (`typeb_step3_data`)

存储图像选择和描述输入数据：

```sql
- id: 主键
- session_id: 会话ID (外键)
- step_status: 步骤状态
- selected_image_path: 选中图片路径
- selected_image_description: 图片描述
- selected_image_category: 图片类别
- is_uploaded_image: 是否为上传图片
- stage_descriptions: 多阶段描述 (JSON)
- prompt_inputs: 提示输入 (JSON)
- generated_image_description: 生成的图片描述
- created_at/updated_at/completed_at: 时间戳
```

#### 2.3 Step 4 数据表 (`typeb_step4_data`)

存储场景图生成和3D可视化数据：

```sql
- id: 主键
- session_id: 会话ID (外键)
- step_status: 步骤状态
- generation_results: 生成结果 (JSON)
- scene_graph_data: 2D场景图数据 (JSON)
- scene_json_url: 场景图JSON文件URL
- final_3d_scene_graph: 3D场景图数据 (JSON)
- view_mode: 视图模式 ('2d'/'3d')
- cached_session_id: 外部API会话ID
- generation_metadata: 生成元数据 (JSON)
- created_at/updated_at/completed_at: 时间戳
```

#### 2.4 Step 5 数据表 (`typeb_step5_data`)

存储执行计划和评估结果：

```sql
- id: 主键
- session_id: 会话ID (外键)
- step_status: 步骤状态
- plan_list: 计划列表 (JSON)
- execution_steps: 执行步骤 (JSON)
- evaluation_result: 评估结果 (JSON)
- generated_scene_graph: 生成的场景图 (JSON)
- standard_scene_graph: 标准场景图 (JSON)
- similarity_score: 相似度分数
- coverage_score: 覆盖度分数
- accuracy_score: 准确度分数
- final_score: 最终分数
- evaluation_metrics: 详细评估指标 (JSON)
- created_at/updated_at/completed_at: 时间戳
```

#### 2.5 文件存储表 (`typeb_experiment_files`)

存储实验过程中的文件：

```sql
- id: 主键
- session_id: 会话ID (外键)
- file_type: 文件类型
- file_name: 文件名
- file_path: 文件路径
- file_size: 文件大小
- file_format: 文件格式
- step_number: 关联步骤
- file_purpose: 文件用途
- file_metadata: 文件元数据 (JSON)
- created_at: 创建时间
```

## API 接口设计

### 1. 会话管理 API

```javascript
// 创建或获取会话
POST /api/experiments/typeb/sessions
GET /api/experiments/typeb/sessions/{session_id}
PUT /api/experiments/typeb/sessions/{session_id}/step
PUT /api/experiments/typeb/sessions/{session_id}/complete
GET /api/experiments/typeb/my-sessions
```

### 2. 步骤数据 API

```javascript
// Step 3 数据管理
POST /api/experiments/typeb/sessions/{session_id}/step3
GET /api/experiments/typeb/sessions/{session_id}/step3

// Step 4 数据管理  
POST /api/experiments/typeb/sessions/{session_id}/step4
GET /api/experiments/typeb/sessions/{session_id}/step4

// Step 5 数据管理
POST /api/experiments/typeb/sessions/{session_id}/step5
GET /api/experiments/typeb/sessions/{session_id}/step5
```

### 3. 文件管理 API

```javascript
// 文件上传和获取
POST /api/experiments/typeb/sessions/{session_id}/upload
GET /api/experiments/typeb/sessions/{session_id}/files
```

## 前端状态管理

### 1. ExperimentTypeBStateManager

专门的 Type B 实验状态管理器，提供：

- **会话初始化**：自动创建或恢复用户会话
- **数据同步**：实时同步数据到数据库
- **离线支持**：网络断开时暂存数据，连接后自动同步
- **错误恢复**：保存失败时的本地备份和恢复机制

### 2. 使用示例

```javascript
import experimentTypeBStateManager from '@/utils/experimentTypeBStateManager'

// 初始化会话
const sessionId = await experimentTypeBStateManager.initializeSession(experimentId)

// 保存 Step 3 数据
await experimentTypeBStateManager.saveStep3Data({
  selected_image_path: '/path/to/image.jpg',
  stage_descriptions: [...],
  step_status: 'in_progress'
})

// 获取 Step 4 数据
const step4Data = await experimentTypeBStateManager.getStep4Data()

// 完成实验
await experimentTypeBStateManager.completeSession()
```

## 数据隔离保证

### 1. 用户身份验证

- 所有 API 接口都需要用户认证
- 使用 JWT Token 或会话 Cookie 验证用户身份
- 支持多种认证方式（Token、Cookie、Kiosk模式）

### 2. 会话权限控制

- 每个会话都绑定到特定用户
- 用户只能访问自己的会话数据
- 严格的数据库查询权限控制

### 3. 数据库约束

- 所有数据表都通过 `session_id` 关联
- 每个 `session_id` 对应唯一的用户
- 外键约束确保数据一致性

## 部署和迁移

### 1. 数据库迁移

```bash
# 创建 Type B 实验表
python server/utils/typeb_migration.py create

# 检查表结构
python server/utils/typeb_migration.py check

# 显示表结构
python server/utils/typeb_migration.py schema
```

### 2. 服务器配置

确保新的路由和模型已正确导入：

```python
# server/models/__init__.py 已更新
# server/routers/__init__.py 已添加 typeb_router
```

### 3. 前端集成

```javascript
// 导入新的 API 和状态管理器
import experimentTypeBApi from '@/apis/experiment_typeb_api'
import experimentTypeBStateManager from '@/utils/experimentTypeBStateManager'
```

## 优势和特性

### 1. 数据隔离

- ✅ 每个用户的数据完全独立
- ✅ 无法访问其他用户的实验数据
- ✅ 会话级别的数据管理

### 2. 状态持久化

- ✅ 数据库持久化存储
- ✅ 页面刷新后状态恢复
- ✅ 支持多设备访问同一会话

### 3. 错误处理

- ✅ 网络故障时的本地备份
- ✅ 自动重试和数据同步
- ✅ 详细的错误日志和调试信息

### 4. 扩展性

- ✅ 支持添加新的实验步骤
- ✅ 灵活的 JSON 数据存储
- ✅ 完整的文件管理系统

## 使用指南

### 1. 开发者集成

在现有的 Type B 实验组件中集成新的状态管理：

```javascript
// 在组件中使用
import experimentTypeBStateManager from '@/utils/experimentTypeBStateManager'

export default {
  async mounted() {
    // 初始化会话
    await experimentTypeBStateManager.initializeSession(this.experimentId)
    
    // 恢复数据
    const step3Data = await experimentTypeBStateManager.getStep3Data()
    if (step3Data) {
      this.restoreFromDatabase(step3Data)
    }
  },
  
  methods: {
    async saveCurrentState() {
      // 保存当前状态
      await experimentTypeBStateManager.saveStep3Data({
        selected_image_path: this.selectedImagePath,
        stage_descriptions: this.stageDescriptions,
        step_status: 'in_progress'
      })
    }
  }
}
```

### 2. 管理员监控

```javascript
// 获取用户的所有会话
const sessions = await experimentTypeBApi.getMySessions()

// 获取完整会话数据
const completeData = await experimentTypeBApi.getCompleteSessionData(sessionId)
```

这个设计确保了每个学生的 Type B 实验数据完全隔离，解决了原有的数据混乱问题，同时提供了强大的状态管理和错误恢复能力。




