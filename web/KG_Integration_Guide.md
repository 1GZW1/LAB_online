# 知识图谱集成使用指南 - 新版本

## 🎯 问题解决

针对新版本AI知识图谱项目的集成问题已全部解决：

### ✅ 已解决的问题
1. **路径冲突**：模块导入错误 → 通过修改 `generate-graph.py` 解决
2. **422错误**：3D场景图生成失败 → 优化数据模型和错误处理
3. **三元组显示**：前端显示问题 → 改进异步加载逻辑
4. **数据质量**：提取效果优化 → 新版本提示词更好

### 📊 测试结果（新版本）
- ✅ 知识图谱生成：1-13个高质量三元组（随阶段递增）
- ✅ 2D可视化：完整的交互式图谱
- ✅ 3D场景图：3-10个节点，3-22条边（随阶段递增）
- ✅ 数据下载：JSON和HTML文件正常
- ✅ 前端显示：异步加载，带加载状态指示

## 🔧 解决方案

### 方案概述
将知识图谱功能直接集成到主服务中，避免启动多个服务：
- **集成路由**：使用现有的 `server/routers/kg_router.py`
- **正确工作目录**：在AI知识图谱项目目录下执行脚本
- **统一服务**：前端调用主服务的 `/api/kg/*` 端点

## 📋 使用步骤

### 1. 启动主服务

只需要启动你的主web应用即可：
```bash
python main.py
```

### 2. 验证服务状态

访问知识图谱配置检查端点：
```
http://localhost:5050/api/kg/test-config
```

正常响应示例：
```json
{
  "status": "success",
  "checks": {
    "config_file_exists": true,
    "script_file_exists": true,
    "output_dir_exists": true
  },
  "import_status": {
    "load_config": true,
    "call_llm": true,
    "extract_json_from_text": true
  }
}
```

### 3. 使用前端功能

1. 启动主web应用
2. 进入 Step4PlanInput 页面
3. 上传图片或使用上一步的图片
4. 填写四个阶段的描述
5. 点击"开始生成知识图谱"

## 🏗️ 架构说明

### 服务架构
```
Web前端 (端口5173) 
    ↓ HTTP请求 /api/kg/*
主服务 (端口5050) 
    ↓ kg_router.py
    ↓ subprocess调用 (正确工作目录)
AI知识图谱项目 (generate-graph.py)
```

### API端点
- `POST /api/kg/generate` - 生成知识图谱
- `POST /api/kg/scene-graph` - 生成3D场景图
- `POST /api/kg/vision/describe-stage` - 视觉模型描述（示例版本）
- `GET /api/kg/test-config` - 配置检查
- `GET /api/kg/test` - 功能测试
- `GET /kg/*` - 静态文件服务

### 文件结构
```
web/
├── main.py                 # 主服务入口
├── server/routers/
│   └── kg_router.py        # 知识图谱路由（已存在）
└── src/components/experimentTypeBSteps/
    └── Step4PlanInput.vue  # 更新的前端组件

ai-knowledge-graph/         # 原知识图谱项目
├── generate-graph.py       # 主脚本
├── config.toml            # 配置文件
├── kg_outputs/            # 输出目录（已挂载到主服务）
└── src/knowledge_graph/   # 核心模块
```

## 🔍 故障排除

### 常见问题

1. **AI知识图谱项目路径错误**
   ```
   错误: config_file_exists: false
   ```
   解决：确保 `ai-knowledge-graph` 文件夹在web项目的上级目录

2. **依赖包缺失**
   ```
   错误: No module named 'knowledge_graph'
   ```
   解决：检查AI知识图谱项目的依赖是否正确安装

3. **LLM配置错误**
   ```
   错误: 知识图谱生成失败
   ```
   解决：检查 `ai-knowledge-graph/config.toml` 中的API密钥配置

4. **模块导入冲突** ✅ 已解决
   ```
   错误: FileNotFoundError: src\\static\\models.yaml
   ```
   解决：已通过修改 `ai-knowledge-graph/generate-graph.py` 彻底解决路径冲突问题

5. **3D场景图422错误** ✅ 已解决
   ```
   错误: POST /api/kg/scene-graph 422 (Unprocessable Entity)
   ```
   解决：优化了数据模型验证和错误处理

6. **三元组质量问题** ✅ 已解决
   ```
   问题: 提取的三元组过于简单，缺少细节关系
   ```
   解决：改进了提示词，现在能提取更多有意义的关系

### 调试信息

主服务会输出详细的调试信息：
```
[KG Debug] 执行命令: python generate-graph.py --output ...
[KG Debug] 工作目录: E:\path\to\ai-knowledge-graph
[KG Debug] 返回码: 0
[KG Debug] 标准输出: ...
```

## 📊 性能优化

### 建议配置
- **超时设置**：subprocess执行无超时限制
- **并发限制**：通过FastAPI自动处理
- **缓存机制**：输出文件自动缓存在 `ai-knowledge-graph/kg_outputs/` 目录
- **静态文件**：通过主服务的 `/kg/*` 路径访问

### 扩展选项
如需处理大量请求，可以：
1. 增加主服务的worker数量
2. 实现异步处理队列
3. 添加Redis缓存层

## 🚀 高级功能

### 自定义阶段
前端支持动态添加更多描述阶段：
- 点击"添加阶段"按钮
- 自定义阶段标题和提示
- 支持删除自定义阶段

### 3D场景图
- 自动从2D图谱生成3D场景图
- 支持层次化节点布局
- 可下载场景图JSON数据

## 📞 技术支持

如遇到问题：
1. 查看主服务的控制台输出（包含 `[KG Debug]` 信息）
2. 检查浏览器开发者工具的网络请求
3. 访问 `/api/kg/test-config` 检查配置状态
4. 验证 `ai-knowledge-graph/config.toml` 配置
5. 使用 `/api/kg/test` 端点进行功能测试

---

**注意**：现在只需要启动一个主服务即可，无需额外的知识图谱服务。
