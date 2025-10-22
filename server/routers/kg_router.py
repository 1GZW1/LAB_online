import os
import sys
import json
import subprocess
import uuid
import re
import codecs
from typing import Optional, List
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

# 导入用户实验存储管理器
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from utils.user_experiment_utils import UserExperimentStorage

# 关键路径定义 - 完全按照原项目的逻辑
# 从当前文件位置计算到ai-knowledge-graph目录的路径
THIS_DIR = os.path.dirname(__file__)  # server/routers/
PROJECT_ROOT = os.path.abspath(os.path.join(THIS_DIR, "..", ".."))  # LabClass/
KG_REPO_DIR = os.path.join(PROJECT_ROOT, "ai-knowledge-graph")  # ai-knowledge-graph/
KG_OUTPUT_DIR = os.path.join(KG_REPO_DIR, "kg_outputs")
KG_SCRIPT_PATH = os.path.join(KG_REPO_DIR, "generate-graph.py")
KG_CONFIG_PATH = os.path.join(KG_REPO_DIR, "config.toml")

# 确保输出目录存在
os.makedirs(KG_OUTPUT_DIR, exist_ok=True)

# 初始化用户实验存储管理器
user_storage = UserExperimentStorage(KG_OUTPUT_DIR)

# 添加KG项目路径到sys.path - 完全按照原项目
if KG_REPO_DIR not in sys.path:
    sys.path.insert(0, KG_REPO_DIR)

# 添加src目录到sys.path
KG_SRC_DIR = os.path.join(KG_REPO_DIR, "src")
if KG_SRC_DIR not in sys.path:
    sys.path.insert(0, KG_SRC_DIR)

# 尝试导入KG模块（可选）
try:
    from knowledge_graph.config import load_config  # type: ignore
    from knowledge_graph.llm import call_llm, extract_json_from_text  # type: ignore
    # print("✅ Successfully imported knowledge_graph modules")
    pass
except Exception as _e:
    # print("Warning: failed to import knowledge_graph modules:", _e)
    pass
    load_config = None
    call_llm = None
    extract_json_from_text = None

kg_router = APIRouter(tags=["Knowledge Graph"])  # 移除prefix

class KGStageRequest(BaseModel):
    stageIndex: int
    accumulatedText: str
    sessionId: Optional[str] = None
    userId: Optional[int] = None
    useTest: Optional[bool] = False

class KGToSceneReq(BaseModel):
    triples: Optional[List[dict]] = None
    jsonUrl: Optional[str] = None
    sceneTitle: Optional[str] = None
    sessionId: Optional[str] = None
    userId: Optional[int] = None
    stageIndex: Optional[int] = None

class TripleOptimizationReq(BaseModel):
    triples: List[dict]
    imagePath: str
    sceneDescription: str
    sessionId: Optional[str] = None
    userId: Optional[int] = None
    stageIndex: Optional[int] = None

def _run_generate_graph(session_id: str, stage_index: int, text: str, use_test: bool = False, user_id: Optional[int] = None) -> dict:
    """运行知识图谱生成脚本"""
    # 使用用户隔离的目录
    if user_id is not None:
        session_dir = user_storage.get_session_dir(user_id, session_id)
    else:
        # 向后兼容：如果没有user_id，使用原来的逻辑
        session_dir = KG_OUTPUT_DIR
    
    # 为每个阶段创建独立的文件
    input_file = os.path.join(session_dir, f"{session_id}_stage{stage_index+1}.txt")
    output_html = os.path.join(session_dir, f"{session_id}_stage{stage_index+1}.html")
    
    # 保存输入文本
    # print(f"Saving text to {input_file}")
    # print(f"Text preview: {text[:100]}...")
    with open(input_file, "w", encoding="utf-8") as f:
        f.write(text)
    
    python_exe = sys.executable or "python"
    cmd = [
        python_exe,
        KG_SCRIPT_PATH,
        "--output",
        output_html,
        "--config",
        KG_CONFIG_PATH,
    ]
    if use_test:
        cmd.append("--test")
    else:
        cmd.extend(["--input", input_file])
    
    try:
        # print(f"Running command for stage {stage_index+1}: {' '.join(cmd)}")
        
        # 设置环境变量强制使用UTF-8编码
        env = os.environ.copy()
        env['PYTHONIOENCODING'] = 'utf-8'
        env['PYTHONUTF8'] = '1'
        
        completed = subprocess.run(
            cmd, 
            cwd=KG_REPO_DIR,  # 关键：使用KG项目目录作为工作目录
            capture_output=True, 
            text=True, 
            check=True,  # 关键：使用check=True
            encoding='utf-8',
            errors='replace',
            env=env
        )
        
        # 输出日志以便调试
        # if completed.stdout:
        #     print(f"Stage {stage_index+1} stdout:", completed.stdout)
        # if completed.stderr:
        #     print(f"Stage {stage_index+1} stderr:", completed.stderr)
            
    except subprocess.CalledProcessError as e:
        # print(f"Stage {stage_index+1} failed with return code {e.returncode}")
        # if e.stdout:
        #     print(f"stdout: {e.stdout}")
        # if e.stderr:
        #     print(f"stderr: {e.stderr}")
        raise HTTPException(status_code=500, detail=f"Knowledge graph generation failed: {e}")
    
    # 检查输出文件
    html_name = os.path.basename(output_html)
    json_name = f"{session_id}_stage{stage_index+1}.json"
    json_path = os.path.join(session_dir, json_name)
    
    output_html_exists = os.path.exists(output_html)
    output_json_exists = os.path.exists(json_path)
    
    if not output_html_exists and not output_json_exists:
        raise HTTPException(status_code=500, detail="Knowledge graph not generated. Please verify LLM configuration in config.toml and input text.")
    
    return {
        "html_url": f"/kg/{html_name}",
        "json_url": f"/kg/{json_name}" if output_json_exists else None,
        "existsHtml": output_html_exists,
        "existsJson": output_json_exists,
        "stage": stage_index + 1,
        "textLength": len(text)
    }

@kg_router.post("/kg-optimize-triples")
def optimize_triples_with_vision(req: TripleOptimizationReq):
    """使用视觉大模型优化三元组，提高层级化效果"""
    try:
        # 1. 构建视觉优化提示词
        system_prompt = """
你是一个专业的视觉场景分析AI，结合图像内容来优化三元组，重点是建立真实、丰富的语义关系。

【核心任务】
1. **视觉理解**：深度理解图像中实体之间的真实关系
2. **关系多样化**：使用丰富多样的关系词，避免过度使用"包含"
3. **语义精确性**：根据实际的物理、空间、功能关系选择最合适的动词

【关系类型指南】
**物理接触关系**：
- 穿着、佩戴、戴着 (服装配饰)
- 拿着、抓着、握着 (手持物品)
- 坐在、站在、躺在 (位置关系)

**空间位置关系**：
- 放在、摆在、位于 (物品放置)
- 支撑、承载、托着 (支撑关系)
- 靠近、旁边、附近 (空间邻近)

**容器装载关系**：
- 装着、盛着、容纳 (容器内容)
- 夹着、包裹着 (食物组成)
- 倒入、注入 (液体关系)

**视觉观察关系**：
- 看向、望着、注视 (视线方向)
- 透过、穿过 (透视关系)
- 展示、显示、呈现 (展现关系)

**功能使用关系**：
- 享用、品尝、食用 (食物消费)
- 使用、操作、控制 (工具使用)
- 依靠、借助 (功能依赖)

【优化示例】
❌ 单调关系:
- {"subject": "小女孩", "predicate": "有", "object": "红色外套"}
- {"subject": "桌子", "predicate": "有", "object": "餐盘"}
- {"subject": "餐盘", "predicate": "有", "object": "薯条"}

✅ 丰富关系:
- {"subject": "小女孩", "predicate": "穿着", "object": "红色外套"}
- {"subject": "桌子", "predicate": "支撑着", "object": "餐盘"}
- {"subject": "餐盘", "predicate": "盛着", "object": "薯条"}
- {"subject": "小女孩", "predicate": "享用着", "object": "汉堡"}
- {"subject": "窗户", "predicate": "展示着", "object": "绿色景物"}
- {"subject": "沙拉碗", "predicate": "装满了", "object": "新鲜蔬菜"}

【关键要求】
1. **避免过度使用"包含"、"有"等通用词**
2. **根据图像中的实际情况选择最准确的动词**
3. **考虑实体的物理性质和功能特点**
4. **让每个关系都有明确的语义含义**

请仔细观察图像，输出语义丰富的三元组JSON数组，只输出JSON，不要解释。
"""

        # 2. 构建用户提示词
        triples_json = json.dumps(req.triples, ensure_ascii=False, indent=2)
        user_prompt = f"""
场景描述：{req.sceneDescription}

当前三元组：
{triples_json}

请基于图像内容优化这些三元组，形成更清晰的层级化结构。重点关注：
1. 人物与其服装、配饰的直接关系（只使用图像中可见的实体）
2. 环境物体与其上面物品的支撑/包含关系
3. 容器与内容物的包含关系
4. 删除图像中不存在的实体
5. 补充明显的层级关系（如桌子支撑餐具）

输出优化后的三元组JSON数组：
"""

        # 3. 使用大模型进行智能三元组优化和层级分析
        optimized_triples = None
        hierarchy_plan = None
        
        if load_config and call_llm:
            try:
                config = load_config(KG_CONFIG_PATH)
                if config and "llm" in config:
                    model = config["llm"]["model"]
                    api_key = config["llm"]["api_key"]
                    base_url = config["llm"]["base_url"]
                    max_tokens = 3000
                    temperature = 0.1
                    
                    # 第一步：让大模型分析并优化三元组
                    optimization_response = call_llm(model, user_prompt, api_key, system_prompt, max_tokens, temperature, base_url)
                    optimized_triples = extract_json_from_text(optimization_response)
                    
                    if isinstance(optimized_triples, list) and len(optimized_triples) > 0:
                        # 第二步：让大模型制定层级化计划
                        hierarchy_plan = _get_llm_hierarchy_plan(optimized_triples, req.sceneDescription, config)
                        print(f"[TripleOptimization] LLM优化成功: {len(req.triples)} -> {len(optimized_triples)}")
                    else:
                        raise Exception("LLM返回格式错误")
                        
            except Exception as e:
                print(f"[TripleOptimization] LLM优化失败: {e}")
                optimized_triples = None
                hierarchy_plan = None

        # 4. Fallback: 规则式优化
        if not optimized_triples:
            optimized_triples = _rule_based_triple_optimization(req.triples, req.sceneDescription)

        # 5. 保存优化结果
        if req.sessionId and req.stageIndex is not None:
            # 使用用户隔离的目录
            user_id = req.userId
            if user_id is not None:
                session_dir = user_storage.get_session_dir(user_id, req.sessionId)
            else:
                session_dir = KG_OUTPUT_DIR
            output_file = os.path.join(session_dir, f"{req.sessionId}_stage{req.stageIndex+1}_optimized.json")
            try:
                with open(output_file, "w", encoding="utf-8") as f:
                    json.dump(optimized_triples, f, ensure_ascii=False, indent=2)
            except Exception as e:
                print(f"保存优化三元组失败: {e}")

        return {
            "status": "success", 
            "optimizedTriples": optimized_triples,
            "hierarchyPlan": hierarchy_plan,
            "originalCount": len(req.triples),
            "optimizedCount": len(optimized_triples) if optimized_triples else 0
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@kg_router.post("/kg-generate")  # 改为原项目的路径
def generate_kg_stage(req: KGStageRequest):
    """生成知识图谱阶段"""
    try:
        session_id = req.sessionId or uuid.uuid4().hex
        user_id = req.userId
        urls = _run_generate_graph(session_id, req.stageIndex, req.accumulatedText, use_test=bool(req.useTest), user_id=user_id)
        
        # 【重要】打印输入的累积文本
        print(f"\n" + "="*60)
        print(f"【用户 {user_id} - 阶段 {req.stageIndex+1} 输入的累积文本】")
        print("-" * 60)
        print(req.accumulatedText)
        print("="*60 + "\n")
        
        # 确定文件所在目录
        if user_id is not None:
            session_dir = user_storage.get_session_dir(user_id, session_id)
        else:
            session_dir = KG_OUTPUT_DIR
        
        # 【重要】打印生成的三元组内容
        if urls.get("json_url"):
            json_name = f"{session_id}_stage{req.stageIndex+1}.json"
            json_path = os.path.join(session_dir, json_name)
            if os.path.exists(json_path):
                try:
                    with open(json_path, "r", encoding="utf-8") as f:
                        triples_data = json.load(f)
                    print(f"\n" + "="*60)
                    print(f"【阶段 {req.stageIndex+1} 生成的三元组内容】")
                    print(f"总计: {len(triples_data)} 个三元组")
                    print("-" * 60)
                    for i, triple in enumerate(triples_data, 1):
                        if isinstance(triple, dict):
                            subject = triple.get("subject", "")
                            predicate = triple.get("predicate", "")
                            obj = triple.get("object", "")
                            print(f"{i:2d}. {subject} -> {predicate} -> {obj}")
                        else:
                            print(f"{i:2d}. {triple}")
                    print("="*60 + "\n")
                except Exception as e:
                    print(f"读取阶段 {req.stageIndex+1} 三元组文件失败: {e}")
        
        return {
            "status": "success",
            "sessionId": session_id,
            "htmlUrl": urls["html_url"],  # 保持前端兼容性
            "jsonUrl": urls["json_url"],  # 保持前端兼容性
            "existsHtml": urls.get("existsHtml", False),
            "existsJson": urls.get("existsJson", False),
        }
    except HTTPException:
        raise
    except Exception as e:
        # print("/kg-generate error:", str(e))
        raise HTTPException(status_code=500, detail=str(e))

# 添加新的辅助函数
def _filter_and_simplify_entity(entity: str):
    """
    过滤并简化实体名称。
    1. 过滤无效实体（基于关键词黑名单）。
    2. 简化复合实体（如 '食物-汉堡' -> '汉堡'）。
    返回简化后的实体名，如果无效则返回 None。
    """
    if not isinstance(entity, str) or len(entity.strip()) < 1:
        return None

    # 黑名单：这些词及其变体通常不代表物理实体
    blacklist = [
        "情感", "开心", "悲伤", "兴奋", "情绪", "氛围", "感觉", "状态", "左边", "右边",
        "前面", "后面", "之上", "之下", "位置", "桌上", "窗外", "颜色", "特征", "头发",
        "美丽", "干净", "明亮", "画面", "场景", "图像", "照片", "描述", "跑", "跳",
        "吃", "看", "坐", "站", "拥有"
    ]
    
    entity_lower = entity.lower()
    if any(keyword in entity_lower for keyword in blacklist):
        return None
    
    # 简化复合实体，例如 "快餐食品-汉堡" -> "汉堡"
    if '-' in entity and len(entity.split('-')) == 2:
        parts = entity.split('-')
        category_words = ["食品", "衣物", "特征", "颜色", "位置", "动物", "植物"]
        if any(cat_word in parts[0] for cat_word in category_words):
            simplified_entity = parts[1].strip()
            if simplified_entity: # 确保简化后不是空字符串
                return simplified_entity

    # 移除不必要的括号和内容
    entity = re.sub(r'[\(（].*?[\)）]', '', entity).strip()
    
    return entity if entity else None

def _classify_entities_for_fallback(triples: list):
    """
    基于语义分析，将实体分为'主要对象'和'背景'。
    主要对象：人物及其直接相关的物品（服装、配饰、个人物品）
    背景：环境元素（建筑、家具、自然景物等）
    """
    all_entities = set()
    for t in triples:
        s = t.get("subject")
        o = t.get("object")
        if s:
            all_entities.add(s)
        if o:
            all_entities.add(o)
    
    if not all_entities:
        return set(), set()
    
    # 人物关键词
    person_keywords = ["人", "女孩", "男孩", "女士", "先生", "小姐", "小孩", "婴儿", "警察", "医生", "老师"]
    
    # 个人物品关键词（属于主体区）
    personal_item_keywords = ["外套", "衣服", "裙子", "裤子", "鞋子", "帽子", "手套", "发夹", "发卡", "眼镜", "手表", "项链", "耳环", "戒指"]
    personal_activity_keywords = ["餐盘", "盘子", "碗", "杯子", "饮料", "食物", "汉堡", "薯条", "沙拉", "蔬菜", "黄瓜", "奶昔"]
    
    # 环境背景关键词（属于背景区）
    background_keywords = ["窗户", "窗", "桌子", "椅子", "墙壁", "墙", "格栅", "木质", "光线", "景物", "绿色", "模糊", "室内", "餐厅", "快餐店", "座位", "靠窗", "木质格栅", "绿色景物", "光线明亮"]
    
    foreground = set()
    background = set()
    
    for entity in all_entities:
        entity_lower = entity.lower()
        
        # 人物直接归为主体区
        if any(keyword in entity for keyword in person_keywords):
            foreground.add(entity)
            continue
            
        # 个人物品归为主体区
        if any(keyword in entity for keyword in personal_item_keywords + personal_activity_keywords):
            foreground.add(entity)
            continue
            
        # 环境背景归为背景区
        if any(keyword in entity for keyword in background_keywords):
            background.add(entity)
            continue
            
        # 如果实体包含颜色+物品的组合，根据物品类型判断
        if any(color in entity for color in ["红色", "黄色", "蓝色", "绿色", "黑色", "白色", "粉色", "紫色"]):
            # 如果包含个人物品关键词，归为主体区
            if any(keyword in entity for keyword in personal_item_keywords + personal_activity_keywords):
                foreground.add(entity)
            # 如果包含背景关键词，归为背景区
            elif any(keyword in entity for keyword in background_keywords):
                background.add(entity)
            else:
                # 默认归为主体区（可能是个人物品）
                foreground.add(entity)
        else:
            # 其他未分类的实体，根据上下文判断
            # 如果实体在主语位置且与人物相关，归为主体区
            is_subject = any(t.get("subject") == entity for t in triples)
            has_person_relation = any(
                (t.get("subject") in foreground or t.get("object") in foreground) 
                for t in triples if entity in [t.get("subject"), t.get("object")]
            )
            
            if is_subject and has_person_relation:
                foreground.add(entity)
            else:
                background.add(entity)
    
    return foreground, background

@kg_router.post("/kg-scene-graph")  # 改为原项目的路径
def kg_to_scene_graph(req: KGToSceneReq):
    """将三元组转换为ThreeDPyramidGraph需要的结构化场景图数据"""
    try:
        # 确定用户会话目录
        user_id = req.userId
        if user_id is not None and req.sessionId:
            session_dir = user_storage.get_session_dir(user_id, req.sessionId)
        else:
            session_dir = KG_OUTPUT_DIR
        
        # --- 缓存逻辑 (保持不变) ---
        fixed_out_name = None
        fixed_out_path = None
        if req.sessionId and (req.stageIndex is not None):
            fixed_out_name = f"{req.sessionId}_stage{req.stageIndex + 1}_scene.json"
            fixed_out_path = os.path.join(session_dir, fixed_out_name)
            if os.path.exists(fixed_out_path):
                try:
                    with open(fixed_out_path, "r", encoding="utf-8") as f:
                        cached_graph = json.load(f)
                    return {
                        "status": "success",
                        "graphData": cached_graph,
                        "sceneJsonUrl": f"/kg/{fixed_out_name}"
                    }
                except Exception as e:
                    # print(f"Failed to read cached scene graph: {e}")
                    pass

        # --- 1) 获取三元组 (保持不变) ---
        triples = req.triples
        if not triples and req.jsonUrl:
            json_url = req.jsonUrl
            # 仅允许从/kg静态目录读取
            if json_url.startswith("/kg/"):
                filename = os.path.basename(json_url)
                json_path = os.path.join(session_dir, filename)
            else:
                json_path = os.path.join(KG_REPO_DIR, json_url.lstrip("/"))

            if not os.path.exists(json_path):
                raise HTTPException(status_code=404, detail=f"Triples JSON not found: {json_url}")
            with open(json_path, "r", encoding="utf-8") as f:
                triples = json.load(f)

        if not triples:
            raise HTTPException(status_code=400, detail="No triples provided")

        # --- 2) 构造提示词 (智能语义分析版本) ---
        system_prompt = (
            "你是一个顶级的场景分析AI，负责将S-P-O三元组转换成一个层级化场景图（Scene Graph）JSON。\n"
            "你需要智能分析三元组中的语义关系，构建自然的层级结构。\n\n"
            "【核心原则】\n"
            "1. **智能语义分析**: 仔细分析每个三元组的语义，理解实体之间的真实关系\n"
            "2. **自然层级构建**: 根据现实世界的包含和归属关系，构建合理的层级\n"
            "3. **树形结构**: 每个实体只有一个直接父节点，形成清晰的树形结构\n\n"
            "【基础框架】\n"
            "- **Level 1**: 场景事件概述（基于场景标题）\n"
            "- **Level 2**: 主体区、背景区（固定的两个区域）\n"
            "- **Level 3+**: 根据语义分析智能确定层级\n\n"
            "【语义分析指导】\n"
            "1. **分析归属关系**: 从三元组中识别'谁属于谁'、'什么在什么里面'、'谁穿着什么'\n"
            "2. **识别主要实体**: 人物、大型物体通常是场景的主要组织者\n"
            "3. **理解包含链条**: A包含B，B包含C，则形成A→B→C的链条\n"
            "4. **避免平行连接**: 不要让上级节点同时连接多个不同层级的下级节点\n\n"
            "【智能分析示例】\n"
            "假设三元组包含：\n"
            "- 小女孩 → 拿着 → 汉堡\n"
            "- 汉堡 → 包含 → 蔬菜叶\n"
            "- 小女孩 → 穿着 → 红色外套\n"
            "- 桌子 → 上有 → 餐盘\n"
            "- 餐盘 → 装着 → 薯条\n\n"
            "**智能分析过程**：\n"
            "1. 识别主要实体：小女孩(人物)、桌子(环境物体) → 都是Level 3\n"
            "2. 分析归属关系：\n"
            "   - 小女孩归属主体区\n"
            "   - 桌子归属背景区\n"
            "   - 汉堡、红色外套归属小女孩\n"
            "   - 餐盘归属桌子\n"
            "   - 蔬菜叶归属汉堡\n"
            "   - 薯条归属餐盘\n"
            "3. 构建层级：主体区→小女孩→{汉堡→蔬菜叶, 红色外套}；背景区→桌子→餐盘→薯条\n\n"
            "【正确层级分配示例】\n"
            "输入：'小女孩坐在桌子旁，拿着汉堡。汉堡里夹着蔬菜叶。桌子上有红色餐盘，餐盘里有薯条。'\n"
            "正确的树形层级结构：\n"
            "```json\\n"
            "{\\n"
            "  \\\"nodes\\\": [\\n"
            "    {\\\"id\\\": \\\"小女孩用餐场景\\\", \\\"type\\\": \\\"Event\\\", \\\"level\\\": 1},\\n"
            "    {\\\"id\\\": \\\"主体区\\\", \\\"type\\\": \\\"Zone\\\", \\\"level\\\": 2},\\n"
            "    {\\\"id\\\": \\\"背景区\\\", \\\"type\\\": \\\"Zone\\\", \\\"level\\\": 2},\\n"
            "    {\\\"id\\\": \\\"小女孩\\\", \\\"type\\\": \\\"Person\\\", \\\"level\\\": 3},\\n"
            "    {\\\"id\\\": \\\"桌子\\\", \\\"type\\\": \\\"Environment\\\", \\\"level\\\": 3},\\n"
            "    {\\\"id\\\": \\\"汉堡\\\", \\\"type\\\": \\\"Food\\\", \\\"level\\\": 4},\\n"
            "    {\\\"id\\\": \\\"红色餐盘\\\", \\\"type\\\": \\\"Container\\\", \\\"level\\\": 4, \\\"color\\\": \\\"红色\\\"},\\n"
            "    {\\\"id\\\": \\\"蔬菜叶\\\", \\\"type\\\": \\\"Food\\\", \\\"level\\\": 5},\\n"
            "    {\\\"id\\\": \\\"薯条\\\", \\\"type\\\": \\\"Food\\\", \\\"level\\\": 5}\\n"
            "  ],\\n"
            "  \\\"edges\\\": [\\n"
            "    {\\\"source\\\": \\\"小女孩用餐场景\\\", \\\"target\\\": \\\"主体区\\\", \\\"relationship\\\": \\\"contains\\\", \\\"relationshipText\\\": \\\"包含\\\"},\\n"
            "    {\\\"source\\\": \\\"小女孩用餐场景\\\", \\\"target\\\": \\\"背景区\\\", \\\"relationship\\\": \\\"contains\\\", \\\"relationshipText\\\": \\\"包含\\\"},\\n"
            "    {\\\"source\\\": \\\"主体区\\\", \\\"target\\\": \\\"小女孩\\\", \\\"relationship\\\": \\\"contains\\\", \\\"relationshipText\\\": \\\"包含\\\"},\\n"
            "    {\\\"source\\\": \\\"背景区\\\", \\\"target\\\": \\\"桌子\\\", \\\"relationship\\\": \\\"contains\\\", \\\"relationshipText\\\": \\\"包含\\\"},\\n"
            "    {\\\"source\\\": \\\"小女孩\\\", \\\"target\\\": \\\"汉堡\\\", \\\"relationship\\\": \\\"holds\\\", \\\"relationshipText\\\": \\\"拿着\\\"},\\n"
            "    {\\\"source\\\": \\\"桌子\\\", \\\"target\\\": \\\"红色餐盘\\\", \\\"relationship\\\": \\\"supports\\\", \\\"relationshipText\\\": \\\"上有\\\"},\\n"
            "    {\\\"source\\\": \\\"汉堡\\\", \\\"target\\\": \\\"蔬菜叶\\\", \\\"relationship\\\": \\\"contains\\\", \\\"relationshipText\\\": \\\"夹着\\\"},\\n"
            "    {\\\"source\\\": \\\"红色餐盘\\\", \\\"target\\\": \\\"薯条\\\", \\\"relationship\\\": \\\"contains\\\", \\\"relationshipText\\\": \\\"装着\\\"}\\n"
            "  ]\\n"
            "}\\n"
            "```\\n"
            "**关键层级逻辑**：主体区→小女孩→汉堡→蔬菜叶；背景区→桌子→红色餐盘→薯条。\\n"
            "**严格树形结构**：每个节点只有一个父节点，如果小女孩穿着红色外套，则主体区不再直接连接红色外套。\\n\\n"
            "【智能构建要求】\n"
            "1. **基础框架**：Level 1(场景概述) → Level 2(主体区/背景区) → Level 3+(智能分析)\n"
            "2. **语义理解优先**：根据三元组的真实语义关系来确定层级，而不是死板的规则\n"
            "3. **识别核心实体**：人物、主要环境物体通常是组织其他实体的核心节点\n"
            "4. **分析归属链条**：跟踪'谁属于谁'的关系链，构建自然的包含层级\n"
            "5. **区域智能分配**：\n"
            "   - 主体区：人物及其直接相关的物品\n"
            "   - 背景区：环境物体及其相关物品\n"
            "6. **树形结构**：每个实体只连接其直接父节点，避免跨级连接\n"
            "7. **属性处理**：颜色、材质等作为节点属性字段，不创建独立节点\n"
            "8. **关系分析**：根据三元组中的动词('穿着'、'包含'、'上有'等)判断连接类型\n"
            "9. 只输出最终的JSON对象，不要包含任何解释或Markdown标记。\n\n"
            "【关键思维过程】\n"
            "在构建场景图时，请按以下步骤思考：\n"
            "1. **三元组语义理解**：理解每个三元组表达的真实关系\n"
            "2. **核心实体识别**：找出场景中的主要组织者（通常是人物和大型物体）\n"
            "3. **归属关系分析**：确定每个物体的直接归属对象\n"
            "4. **层级构建**：根据归属关系构建树形层级\n"
            "5. **连接验证**：确保每个节点只有一个直接父节点\n\n"
            "【避免的错误模式】\n"
            "❌ 区域节点连接所有相关物品\n"
            "✅ 区域节点只连接核心实体，由核心实体组织其相关物品\n"
            "❌ 忽略三元组的语义，机械分配层级\n"
            "✅ 深入理解三元组含义，智能构建归属关系"
        )

        scene_title = req.sceneTitle or "场景"
        triples_json = json.dumps(triples, ensure_ascii=False)
        user_prompt = (
            "请将以下三元组转换为场景图结构化数据。\n"
            f"场景标题（参考）: {scene_title}\n\n"
            f"三元组（JSON 数组）：\n{triples_json}\n"
        )
        
        # --- 智能场景概述生成函数 (优化版) ---


        # 调用LLM (保持不变) ---
        graph_data = None
        if load_config and call_llm and extract_json_from_text:
            try:
                # print(f"[KG Scene] 尝试调用LLM进行场景图转换...")
                config = load_config(KG_CONFIG_PATH)
                if config and "llm" in config:
                    model = config["llm"]["model"]
                    api_key = config["llm"]["api_key"]
                    base_url = config["llm"]["base_url"]
                    max_tokens = min(int(config["llm"].get("max_tokens", 1500)), 3000)
                    temperature = float(config["llm"].get("temperature", 0.2))
                    
                    # print(f"[KG Scene] LLM配置: model={model}, base_url={base_url}, max_tokens={max_tokens}")
                    
                    resp_text = call_llm(model, user_prompt, api_key, system_prompt, max_tokens, temperature, base_url)
                    # print(f"[KG Scene] LLM响应长度: {len(resp_text) if resp_text else 0}")
                    
                    graph_data = extract_json_from_text(resp_text)
                    # print(f"[KG Scene] LLM解析结果: {type(graph_data)}, 有效: {isinstance(graph_data, dict) and 'nodes' in graph_data and 'edges' in graph_data}")
                    
                    if isinstance(graph_data, dict) and "nodes" in graph_data and "edges" in graph_data:
                        # print(f"[KG Scene] LLM成功生成场景图: {len(graph_data.get('nodes', []))} 个节点, {len(graph_data.get('edges', []))} 条边")
                        pass
                else:
                    # print(f"[KG Scene] LLM配置无效或缺失")
                    pass
            except Exception as e:
                # print(f"[KG Scene] LLM调用失败: {e}")
                pass
        else:
            # print(f"[KG Scene] LLM模块不可用，将使用fallback逻辑")
            pass

        # --- 4) Fallback 逻辑 (智能层级化版本) ---
        if not isinstance(graph_data, dict) or "nodes" not in graph_data or "edges" not in graph_data:
            # print("[KG Scene] LLM未返回有效JSON，启动智能层级化fallback逻辑。")
            
            # 步骤 1: 过滤和净化三元组
            valid_triples = []
            for t in triples:
                if not isinstance(t, dict): continue
                
                s_orig = str(t.get("subject", "")).strip()
                o_orig = str(t.get("object", "")).strip()
                p_orig = str(t.get("predicate", "")).strip()
                
                # 解码可能的Unicode转义
                s_decoded = codecs.decode(s_orig, 'unicode_escape') if '\\u' in s_orig else s_orig
                o_decoded = codecs.decode(o_orig, 'unicode_escape') if '\\u' in o_orig else o_orig
                
                s = _filter_and_simplify_entity(s_decoded)
                o = _filter_and_simplify_entity(o_decoded)

                if s and o and p_orig:
                    valid_triples.append({"subject": s, "object": o, "predicate": p_orig})
            
            # print(f"[KG Scene] Fallback: 原始三元组 {len(triples)} -> 有效三元组 {len(valid_triples)}")

            # 步骤 2: 尝试获取LLM层级计划并构建智能场景图
            llm_hierarchy_plan = None
            if load_config and call_llm:
                try:
                    config = load_config(KG_CONFIG_PATH)
                    if config:
                        llm_hierarchy_plan = _get_llm_hierarchy_plan(valid_triples, scene_title, config)
                except Exception as e:
                    print(f"[KG Scene] 获取LLM层级计划失败: {e}")

            # 步骤 3: 使用LLM计划或传统方法构建场景图
            if llm_hierarchy_plan:
                graph_structure = _build_llm_guided_hierarchy(valid_triples, scene_title, llm_hierarchy_plan)
                print(f"[KG Scene] 使用LLM层级计划构建场景图")
            else:
                graph_structure = _build_dynamic_hierarchy(valid_triples, scene_title)
                print(f"[KG Scene] 使用传统方法构建场景图")
                
            nodes = graph_structure["nodes"]
            edges = graph_structure["edges"]

            graph_data = {"nodes": nodes, "edges": edges}
            # print(f"[KG Scene] Fallback生成智能层级场景图: {len(nodes)} 个节点, {len(edges)} 条边")
        
        # --- 5) 保存与返回 (保持不变) ---
        if fixed_out_name and fixed_out_path:
            out_name = fixed_out_name
            out_path = fixed_out_path
        else:
            out_name = f"{uuid.uuid4().hex}_scene.json"
            out_path = os.path.join(KG_OUTPUT_DIR, out_name)
        
        try:
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(graph_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            # print(f"Failed to save scene graph JSON: {e}")
            pass

        return {
            "status": "success",
            "graphData": graph_data,
            "sceneJsonUrl": f"/kg/{out_name}"
        }

    except HTTPException:
        raise
    except Exception as e:
        # print(f"/kg-scene-graph error: {type(e).__name__} {e}")
        # 在调试时，最好能看到具体的traceback
        # import traceback
        # traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


def _rule_based_triple_optimization(triples, scene_description):
    """规则式三元组优化，基于真实实体提高层级化效果"""
    optimized = []
    
    # 1. 分析实体类型和关系
    entities = {}
    entity_connections = {}  # 实体间的连接关系
    
    for triple in triples:
        if not isinstance(triple, dict):
            continue
            
        subj = triple.get("subject", "").strip()
        obj = triple.get("object", "").strip()
        pred = triple.get("predicate", "").strip()
        
        if not (subj and obj and pred):
            continue
            
        # 分类实体
        entities[subj] = _infer_entity_type(subj)
        entities[obj] = _infer_entity_type(obj)
        
        # 记录实体连接
        if subj not in entity_connections:
            entity_connections[subj] = []
        entity_connections[subj].append({"target": obj, "relation": pred})
    
    # 2. 优化策略：基于真实实体的层级关系
    for triple in triples:
        subj = triple.get("subject", "").strip()
        obj = triple.get("object", "").strip() 
        pred = triple.get("predicate", "").strip()
        
        if not (subj and obj and pred):
            continue
            
        subj_type = entities.get(subj, "Object")
        obj_type = entities.get(obj, "Object")
        
        # 3. 基于实体类型优化关系
        if subj_type == "Person" and obj_type == "Clothing":
            # 人物穿着关系
            optimized.append({"subject": subj, "predicate": "穿着", "object": obj})
            
        elif subj_type == "Person" and obj_type == "Accessory":
            # 人物配饰关系
            optimized.append({"subject": subj, "predicate": "佩戴", "object": obj})
            
        elif subj_type == "Person" and obj_type == "Food":
            # 人物与食物关系
            optimized.append({"subject": subj, "predicate": "拿着", "object": obj})
            
        elif subj_type == "Environment" and obj_type in ["Container", "Food", "Object"]:
            # 环境支撑物品
            if pred in ["上", "放", "有"]:
                optimized.append({"subject": subj, "predicate": "支撑", "object": obj})
            else:
                optimized.append({"subject": subj, "predicate": "包含", "object": obj})
                
        elif subj_type == "Container" and obj_type == "Food":
            # 容器装载食物
            optimized.append({"subject": subj, "predicate": "装着", "object": obj})
            
        elif obj_type == "Food" and pred in ["包含", "有", "夹"]:
            # 食物成分关系
            optimized.append({"subject": subj, "predicate": "包含", "object": obj})
            
        else:
            # 保留并标准化其他关系
            standardized_pred = _standardize_predicate(pred)
            optimized.append({"subject": subj, "predicate": standardized_pred, "object": obj})
    
    # 4. 补充明显的层级关系（基于常识推理）
    _add_implied_relationships(optimized, entities)
    
    # 5. 去重和验证
    seen = set()
    final_optimized = []
    for triple in optimized:
        key = f"{triple['subject']}|{triple['predicate']}|{triple['object']}"
        if key not in seen:
            seen.add(key)
            final_optimized.append(triple)
    
    print(f"[RuleOptimization] 三元组优化: {len(triples)} -> {len(final_optimized)}")
    return final_optimized

def _get_llm_hierarchy_plan(triples, scene_description, config):
    """使用大模型制定智能层级化计划"""
    
    hierarchy_system_prompt = """
你是一个专业的场景图层级分析专家。你的任务是分析三元组，制定一个智能的层级化计划，确保构建出清晰的树形结构。

【核心目标】
1. 识别核心实体（应该直接连接到主体区/背景区的实体）
2. 构建父子关系链，确保每个实体只有一个父节点
3. 避免重复连接和跨级连接
4. **重要：确保所有实体都有父节点，不允许孤立节点存在**

【分析维度】
1. **实体重要性**：人物、大型物体、环境结构等核心实体
2. **关系多样性**：避免过度使用"包含"，根据实际情况选择：
   - 穿戴关系：穿着、佩戴、戴着
   - 持有关系：拿着、抓着、握着
   - 享用关系：食用、品尝、喝
   - 支撑关系：支撑、承载、放在
   - 装载关系：盛着、装着、容纳
   - 展示关系：展示、透过、呈现
3. **空间层次**：从大到小的自然包含顺序
4. **语义逻辑**：符合现实世界的归属逻辑和视觉感知

【输出格式】
请输出JSON格式的层级化计划：
{
  "coreEntities": {
    "主体区": ["核心实体1", "核心实体2"],
    "背景区": ["核心实体3", "核心实体4"]
  },
  "parentChild": {
    "子实体": "父实体",
    "孙实体": "子实体"
  },
  "entityLevels": {
    "实体名": 层级数字
  }
}

只输出JSON，不要解释。
"""
    
    triples_json = json.dumps(triples, ensure_ascii=False, indent=2)
    hierarchy_user_prompt = f"""
场景描述：{scene_description}

三元组数据：
{triples_json}

请分析这些三元组，制定一个智能的层级化计划。重点关注：
1. 哪些实体应该作为核心实体直接连接到区域
2. 每个实体的最佳父节点是什么（确保所有实体都有父节点）
3. 如何避免重复连接形成真正的树形结构
4. 优先考虑三元组中显示的关系来确定父子连接

**重要要求：parentChild必须包含所有实体（除了主体区和背景区本身），不能有遗漏！**

输出层级化计划：
"""
    
    try:
        model = config["llm"]["model"]
        api_key = config["llm"]["api_key"]
        base_url = config["llm"]["base_url"]
        max_tokens = 2000
        temperature = 0.2
        
        hierarchy_response = call_llm(model, hierarchy_user_prompt, api_key, hierarchy_system_prompt, max_tokens, temperature, base_url)
        hierarchy_plan = extract_json_from_text(hierarchy_response)
        
        if isinstance(hierarchy_plan, dict):
            # 验证层级计划的完整性
            validated_plan = _validate_and_fix_hierarchy_plan(hierarchy_plan, triples)
            print(f"[HierarchyPlan] LLM成功制定层级计划")
            return validated_plan
        else:
            print(f"[HierarchyPlan] LLM返回格式错误")
            return None
            
    except Exception as e:
        print(f"[HierarchyPlan] LLM层级分析失败: {e}")
        return None

def _validate_and_fix_hierarchy_plan(hierarchy_plan, triples):
    """验证并修复LLM的层级计划，确保所有实体都有父节点"""
    # 提取所有实体
    all_entities = set()
    entity_types = {}
    for t in triples:
        s, o = t["subject"], t["object"]
        all_entities.add(s)
        all_entities.add(o)
        entity_types[s] = _infer_entity_type(s)
        entity_types[o] = _infer_entity_type(o)
    
    core_entities = hierarchy_plan.get("coreEntities", {"主体区": [], "背景区": []})
    parent_child = hierarchy_plan.get("parentChild", {})
    entity_levels = hierarchy_plan.get("entityLevels", {})
    
    # 找出所有有父节点的实体
    entities_with_parents = set()
    
    # 核心实体有父节点（区域）
    for zone, entities in core_entities.items():
        for entity in entities:
            entities_with_parents.add(entity)
    
    # parentChild中的实体有父节点
    for child, parent in parent_child.items():
        entities_with_parents.add(child)
    
    # 找出缺失父节点的实体
    missing_entities = all_entities - entities_with_parents - {"主体区", "背景区"}
    
    if missing_entities:
        print(f"[HierarchyPlan] 发现缺失父节点的实体: {missing_entities}")
        
        # 为缺失的实体分配父节点
        for entity in missing_entities:
            entity_type = entity_types.get(entity, "Object")
            
            # 基于类型和三元组关系分配父节点
            best_parent = _find_parent_in_triples(entity, triples, entities_with_parents)
            
            if not best_parent:
                # 基于类型分配到合适的核心实体或区域
                if entity_type in ["Person", "Clothing", "Accessory", "Food"]:
                    if core_entities.get("主体区"):
                        best_parent = core_entities["主体区"][0]
                    else:
                        best_parent = "主体区"
                        core_entities["主体区"].append(entity)
                        continue
                else:
                    if core_entities.get("背景区"):
                        best_parent = core_entities["背景区"][0]
                    else:
                        best_parent = "背景区"
                        core_entities["背景区"].append(entity)
                        continue
            
            parent_child[entity] = best_parent
            entities_with_parents.add(entity)
            print(f"[HierarchyPlan] 为实体 {entity} 分配父节点: {best_parent}")
    
    # 更新层级计划
    validated_plan = {
        "coreEntities": core_entities,
        "parentChild": parent_child,
        "entityLevels": entity_levels
    }
    
    return validated_plan

def _find_parent_in_triples(entity, triples, existing_entities):
    """在三元组中为实体查找合适的父节点"""
    for t in triples:
        if t["object"] == entity and t["subject"] in existing_entities:
            # entity是宾语，主语可能是父节点
            predicate = t["predicate"]
            if any(keyword in predicate for keyword in ["包含", "装", "有", "里面", "穿", "戴", "拿", "抱", "上", "支撑"]):
                return t["subject"]
    
    return None

def _add_implied_relationships(optimized, entities):
    """补充明显的层级关系（基于真实实体）"""
    # 分析已有实体，寻找明显的包含关系
    containers = [e for e, t in entities.items() if t == "Container"]
    foods = [e for e, t in entities.items() if t == "Food"]
    environments = [e for e, t in entities.items() if t == "Environment"]
    
    # 餐厅场景的常见层级关系
    table_items = ["餐盘", "沙拉碗", "杯子", "饮料"]
    plate_items = ["薯条", "沙拉", "食物"]
    
    existing_relations = {f"{t['subject']}|{t['object']}" for t in optimized}
    
    # 补充桌子支撑餐具的关系
    for env in environments:
        if "桌子" in env:
            for item in table_items:
                if any(item in e for e in entities.keys()):
                    matching_entity = next((e for e in entities.keys() if item in e), None)
                    if matching_entity and f"{env}|{matching_entity}" not in existing_relations:
                        optimized.append({"subject": env, "predicate": "支撑", "object": matching_entity})
    
    # 补充餐盘装载食物的关系  
    for container in containers:
        if "餐盘" in container or "盘" in container:
            for item in plate_items:
                if any(item in e for e in entities.keys()):
                    matching_entity = next((e for e in entities.keys() if item in e), None)
                    if matching_entity and f"{container}|{matching_entity}" not in existing_relations:
                        optimized.append({"subject": container, "predicate": "装着", "object": matching_entity})

def _standardize_predicate(predicate):
    """标准化谓词"""
    pred_map = {
        "穿": "穿着", "戴": "佩戴", "拿": "拿着", "抱": "拿着",
        "有": "包含", "装": "装着", "放": "支撑", "里面": "包含",
        "上": "支撑", "旁": "邻近", "附近": "邻近", "前": "前方",
        "坐": "位于", "站": "位于", "外": "看到"
    }
    
    for key, value in pred_map.items():
        if key in predicate:
            return value
    return "关联"

def _build_llm_guided_hierarchy(triples, scene_title, hierarchy_plan):
    """基于LLM层级计划构建场景图"""
    # 1. 生成事件层节点（Level 1）
    event_node_id = _generate_smart_scene_summary(triples, scene_title)
    nodes = [{"id": event_node_id, "type": "Event", "level": 1}]
    edges = []
    
    # 2. 创建固定的区域层（Level 2）
    fg_zone_id, bg_zone_id = "主体区", "背景区"
    nodes.append({"id": fg_zone_id, "type": "Zone", "level": 2})
    nodes.append({"id": bg_zone_id, "type": "Zone", "level": 2})
    edges.append({"source": event_node_id, "target": fg_zone_id, "relationship": "contains", "relationshipText": "包含"})
    edges.append({"source": event_node_id, "target": bg_zone_id, "relationship": "contains", "relationshipText": "包含"})
    
    # 3. 提取所有实体和类型
    all_entities = set()
    entity_types = {}
    for t in triples:
        s, o = t["subject"], t["object"]
        all_entities.add(s)
        all_entities.add(o)
        entity_types[s] = _infer_entity_type(s)
        entity_types[o] = _infer_entity_type(o)
    
    # 4. 使用LLM的层级计划
    core_entities = hierarchy_plan.get("coreEntities", {"主体区": [], "背景区": []})
    parent_child = hierarchy_plan.get("parentChild", {})
    entity_levels = hierarchy_plan.get("entityLevels", {})
    
    # 5. 创建所有实体节点
    for entity in all_entities:
        entity_type = entity_types.get(entity, "Object")
        
        # 使用LLM指定的层级，或计算默认层级
        if entity in entity_levels:
            level = entity_levels[entity]
        else:
            level = _calculate_default_level(entity, parent_child)
        
        # 创建节点
        node_data = {"id": entity, "type": entity_type, "level": level}
        
        # 添加颜色属性
        color = _extract_color_attribute(entity)
        if color:
            node_data["color"] = color
            
        nodes.append(node_data)
    
    # 6. 根据LLM计划创建边连接
    # 连接核心实体到区域
    for zone, entities in core_entities.items():
        for entity in entities:
            if entity in all_entities:
                edges.append({"source": zone, "target": entity, "relationship": "contains", "relationshipText": "包含"})
    
    # 连接父子关系
    for child, parent in parent_child.items():
        if child in all_entities and parent in all_entities:
            # 从三元组中找到具体关系
            rel, rel_text = _find_relationship_in_triples(parent, child, triples)
            edges.append({"source": parent, "target": child, "relationship": rel, "relationshipText": rel_text})
    
    # 7. 处理剩余的实体（确保所有实体都连接）
    connected_entities = set([event_node_id, fg_zone_id, bg_zone_id])  # 初始连接的实体
    for edge in edges:
        connected_entities.add(edge["target"])
        connected_entities.add(edge["source"])
    
    # 找出所有孤立的实体
    isolated_entities = []
    for entity in all_entities:
        if entity not in connected_entities:
            isolated_entities.append(entity)
    
    print(f"[LLM Guided] 发现孤立实体: {isolated_entities}")
    
    # 为孤立实体智能分配父节点
    for entity in isolated_entities:
        best_parent = _find_best_parent_for_isolated_entity(entity, entity_types, all_entities, triples, core_entities)
        if best_parent:
            rel, rel_text = _find_relationship_in_triples(best_parent, entity, triples)
            edges.append({"source": best_parent, "target": entity, "relationship": rel, "relationshipText": rel_text})
            print(f"[LLM Guided] 连接孤立实体: {best_parent} -> {entity} ({rel_text})")
    
    return {"nodes": nodes, "edges": edges}

def _calculate_default_level(entity, parent_child):
    """计算实体的默认层级"""
    if entity in ["主体区", "背景区"]:
        return 2
    
    # 通过父子关系链计算层级
    level = 3  # 默认从Level 3开始
    current = entity
    while current in parent_child:
        parent = parent_child[current]
        if parent in ["主体区", "背景区"]:
            return level
        level += 1
        current = parent
        if level > 10:  # 防止无限循环
            break
    
    return level

def _find_relationship_in_triples(parent, child, triples):
    """在三元组中查找父子关系的具体类型"""
    for t in triples:
        if t["subject"] == parent and t["object"] == child:
            return _map_predicate_to_relationship(t["predicate"])
    return "contains", "包含"

def _find_best_parent_for_isolated_entity(entity, entity_types, all_entities, triples, core_entities):
    """为孤立实体智能查找最佳父节点"""
    entity_type = entity_types.get(entity, "Object")
    
    # 1. 首先在三元组中查找直接关系
    potential_parents = []
    for t in triples:
        if t["object"] == entity:  # entity是宾语，主语可能是父节点
            potential_parents.append((t["subject"], t["predicate"]))
        elif t["subject"] == entity:  # entity是主语，这种情况较少但也要考虑
            # 某些情况下，主语可能需要一个父节点包含关系
            pass
    
    # 2. 评估潜在父节点的合适性
    best_parent = None
    best_score = 0
    
    for parent, predicate in potential_parents:
        if parent in all_entities:
            score = _calculate_parent_suitability(parent, entity, predicate, entity_types)
            if score > best_score:
                best_score = score
                best_parent = parent
    
    # 3. 如果没有找到合适的父节点，使用类型推断
    if not best_parent:
        best_parent = _infer_parent_by_type(entity, entity_type, entity_types, all_entities, core_entities)
    
    # 4. 如果还是没有找到，直接连接到区域
    if not best_parent:
        if entity_type in ["Person", "Clothing", "Accessory", "Food"]:
            best_parent = "主体区"
        else:
            best_parent = "背景区"
        print(f"[ParentFinder] 实体 {entity} 无合适父节点，直接连接到 {best_parent}")
    
    return best_parent

def _calculate_parent_suitability(parent, child, predicate, entity_types):
    """计算父节点的适合度得分"""
    score = 0
    
    parent_type = entity_types.get(parent, "Object")
    child_type = entity_types.get(child, "Object")
    
    # 基于关系类型评分（优先具体关系，降低通用关系权重）
    if any(keyword in predicate for keyword in ["穿着", "戴着", "佩戴", "享用", "拿着", "抓着"]):
        score += 10  # 具体动作关系
    elif any(keyword in predicate for keyword in ["支撑着", "承载", "托着", "放在"]):
        score += 9   # 具体支撑关系
    elif any(keyword in predicate for keyword in ["盛着", "装着", "容纳", "装满"]):
        score += 8   # 具体容纳关系
    elif any(keyword in predicate for keyword in ["展示", "呈现", "透过"]):
        score += 7   # 展示关系
    elif any(keyword in predicate for keyword in ["位于", "坐在", "站在"]):
        score += 6   # 位置关系
    elif any(keyword in predicate for keyword in ["包含", "有"]):  # 降低通用关系权重
        score += 4   # 通用包含关系
    else:
        score += 3   # 其他关系
    
    # 基于实体类型组合评分
    type_combinations = {
        ("Person", "Clothing"): 5,
        ("Person", "Accessory"): 5,
        ("Person", "Food"): 4,
        ("Container", "Food"): 5,
        ("Environment", "Container"): 4,
        ("Environment", "Object"): 3,
    }
    
    combo_score = type_combinations.get((parent_type, child_type), 1)
    score += combo_score
    
    return score

def _infer_parent_by_type(entity, entity_type, entity_types, all_entities, core_entities):
    """基于类型推断最佳父节点"""
    # 查找已连接的合适父节点
    suitable_parents = []
    
    # 根据实体类型查找最匹配的父节点
    if entity_type in ["Clothing", "Accessory"]:
        # 服装配饰优先连接到人物
        for e in all_entities:
            if entity_types.get(e) == "Person":
                suitable_parents.append((e, 8))  # 高优先级
    
    elif entity_type in ["Food"]:
        # 食物优先连接到容器，次选人物
        for e in all_entities:
            e_type = entity_types.get(e)
            if e_type == "Container":
                suitable_parents.append((e, 7))
            elif e_type == "Person":
                suitable_parents.append((e, 5))
    
    elif entity_type in ["Container"]:
        # 容器优先连接到环境
        for e in all_entities:
            e_type = entity_types.get(e)
            if e_type == "Environment":
                suitable_parents.append((e, 6))
    
    elif entity_type == "Environment":
        # 环境实体通常连接到背景区
        suitable_parents.append(("背景区", 5))
    
    elif entity_type == "Object":
        # 通用对象根据语义判断
        for e in all_entities:
            e_type = entity_types.get(e)
            if e_type in ["Environment", "Container"]:
                suitable_parents.append((e, 4))
            elif e_type == "Person":
                suitable_parents.append((e, 3))
    
    # 如果找到合适的父节点，选择优先级最高的
    if suitable_parents:
        suitable_parents.sort(key=lambda x: x[1], reverse=True)
        return suitable_parents[0][0]
    
    # 最后备选：根据核心实体分配
    if entity_type in ["Person", "Clothing", "Accessory", "Food"]:
        if core_entities.get("主体区"):
            return core_entities["主体区"][0]
        return "主体区"
    else:
        if core_entities.get("背景区"):
            return core_entities["背景区"][0]
        return "背景区"

def _assign_default_parent(entity, entity_types, core_entities):
    """为孤立实体分配默认父节点（备用函数）"""
    entity_type = entity_types.get(entity, "Object")
    
    # 根据实体类型分配到合适的区域核心
    if entity_type in ["Person", "Clothing", "Accessory", "Food"]:
        # 主体区相关，找主体区的核心实体
        if core_entities.get("主体区"):
            return core_entities["主体区"][0]  # 第一个核心实体
        return "主体区"
    else:
        # 背景区相关
        if core_entities.get("背景区"):
            return core_entities["背景区"][0]
        return "背景区"

def _build_dynamic_hierarchy(triples, scene_title):
    """
    构建层级化场景图，前两层固定，第三层开始动态分层
    始终坚持"大物包含小物"的规则
    """
    # print(f"[Fixed+Dynamic Hierarchy] 开始构建层级，输入 {len(triples)} 个三元组")
    
    # 1. 生成事件层节点（Level 1 - 固定）
    event_node_id = _generate_smart_scene_summary(triples, scene_title)
    
    nodes = [{"id": event_node_id, "type": "Event", "level": 1}]
    edges = []
    
    # 2. 创建固定的区域层（Level 2 - 固定）
    fg_zone_id, bg_zone_id = "主体区", "背景区"
    nodes.append({"id": fg_zone_id, "type": "Zone", "level": 2})
    nodes.append({"id": bg_zone_id, "type": "Zone", "level": 2})
    edges.append({"source": event_node_id, "target": fg_zone_id, "relationship": "contains", "relationshipText": "包含"})
    edges.append({"source": event_node_id, "target": bg_zone_id, "relationship": "contains", "relationshipText": "包含"})
    
    # 3. 分析三元组，提取所有实体和关系
    all_entities = set()
    entity_relations = {}
    entity_types = {}
    
    for t in triples:
        s, o, p = t["subject"], t["object"], t["predicate"]
        all_entities.add(s)
        all_entities.add(o)
        
        # 记录实体关系
        if s not in entity_relations:
            entity_relations[s] = []
        entity_relations[s].append({"target": o, "predicate": p})
        
        # 推断实体类型
        entity_types[s] = _infer_entity_type(s)
        entity_types[o] = _infer_entity_type(o)
    
    # 4. 将实体分配到固定区域
    entity_assignments = _assign_entities_to_fixed_zones(all_entities, entity_types)
    
    # 5. 构建树形层级结构
    processed_entities = set()
    entity_parent = {}  # 记录每个实体的父节点
    
    # 首先识别核心实体（直接连接到区域的实体）
    core_entities = {"主体区": [], "背景区": []}
    
    for entity in all_entities:
        zone_id = entity_assignments.get(entity)
        entity_type = entity_types.get(entity, "Object")
        
        # 只有核心实体才直接连接到区域
        if _is_core_entity(entity, entity_type, entity_relations, all_entities):
            if zone_id in core_entities:
                core_entities[zone_id].append(entity)
                entity_parent[entity] = zone_id
    
    # 6. 构建实体层级关系（基于三元组）
    for t in triples:
        s, o, p = t["subject"], t["object"], t["predicate"]
        
        if s not in all_entities or o not in all_entities:
            continue
            
        # 判断是否为包含/归属关系
        if _is_hierarchical_relationship(p):
            # o归属于s，s是o的父节点
            if o not in entity_parent:  # 避免重复分配父节点
                entity_parent[o] = s
    
    # 7. 创建所有节点并分配层级
    for entity in all_entities:
        entity_type = entity_types.get(entity, "Object")
        
        # 计算层级（基于父子关系链）
        entity_level = _calculate_entity_level(entity, entity_parent)
        
        # 创建实体节点
        node_data = {"id": entity, "type": entity_type, "level": entity_level}
        
        # 添加颜色属性
        color = _extract_color_attribute(entity)
        if color:
            node_data["color"] = color
            
        nodes.append(node_data)
        processed_entities.add(entity)
    
    # 8. 创建树形边结构
    for entity, parent in entity_parent.items():
        if parent and entity in processed_entities:
            # 根据关系类型确定边的类型
            rel, rel_text = _determine_edge_relationship(parent, entity, triples)
            edges.append({"source": parent, "target": entity, "relationship": rel, "relationshipText": rel_text})
    
    # 9. 处理孤立节点（传统方法也要确保连通性）
    connected_entities = set([event_node_id, fg_zone_id, bg_zone_id])
    for edge in edges:
        connected_entities.add(edge["target"])
        connected_entities.add(edge["source"])
    
    isolated_entities = [entity for entity in processed_entities if entity not in connected_entities]
    print(f"[Dynamic Hierarchy] 发现孤立实体: {isolated_entities}")
    
    for entity in isolated_entities:
        # 确保core_entities有值
        available_core_entities = {"主体区": [], "背景区": []}
        for zone in ["主体区", "背景区"]:
            for other_entity in all_entities:
                if entity_assignments.get(other_entity) == zone and _is_core_entity(other_entity, entity_types.get(other_entity), entity_relations, all_entities):
                    available_core_entities[zone].append(other_entity)
        
        best_parent = _find_best_parent_for_isolated_entity(entity, entity_types, all_entities, triples, available_core_entities)
        if best_parent:
            rel, rel_text = _determine_edge_relationship(best_parent, entity, triples)
            edges.append({"source": best_parent, "target": entity, "relationship": rel, "relationshipText": rel_text})
            print(f"[Dynamic Hierarchy] 连接孤立实体: {best_parent} -> {entity} ({rel_text})")
    
    # print(f"[Fixed+Dynamic Hierarchy] 构建完成: {len(nodes)} 个节点, {len(edges)} 条边")
    return {"nodes": nodes, "edges": edges}


def _infer_entity_type(entity):
    """推断实体类型"""
    entity_lower = entity.lower()
    
    # 人物关键词
    person_keywords = ["人", "女孩", "男孩", "女士", "先生", "小姐", "小孩", "婴儿", "警察", "医生", "老师"]
    if any(k in entity for k in person_keywords):
        return "Person"
    
    # 服装关键词
    clothing_keywords = ["外套", "衣服", "裙子", "裤子", "鞋子", "帽子", "手套"]
    if any(k in entity for k in clothing_keywords):
        return "Clothing"
    
    # 配饰关键词
    accessory_keywords = ["发夹", "发卡", "眼镜", "手表", "项链", "耳环", "戒指"]
    if any(k in entity for k in accessory_keywords):
        return "Accessory"
    
    # 食物关键词
    food_keywords = ["食物", "蔬菜", "水果", "饮料", "沙拉", "黄瓜", "奶昔", "汉堡", "薯条"]
    if any(k in entity for k in food_keywords):
        return "Food"
    
    # 环境关键词
    environment_keywords = ["窗户", "窗", "桌子", "椅子", "墙壁", "墙", "格栅", "光线", "景物"]
    if any(k in entity for k in environment_keywords):
        return "Environment"
    
    # 容器关键词
    container_keywords = ["碗", "盘", "杯子", "瓶子", "盒子"]
    if any(k in entity for k in container_keywords):
        return "Container"
    
    return "Object"


def _assign_entities_to_fixed_zones(entities, entity_types):
    """智能分配实体到主体区和背景区，基于实体类型和语义分析"""
    assignments = {}
    
    # 第一步：基于实体类型的初步分配
    for entity in entities:
        entity_type = entity_types.get(entity, "Object")
        
        # 人物类 -> 主体区（活动主体）
        if entity_type == "Person":
            assignments[entity] = "主体区"
        
        # 服装配饰类 -> 主体区（人物相关）
        elif entity_type in ["Clothing", "Accessory"]:
            assignments[entity] = "主体区"
        
        # 环境类 -> 背景区（环境设施）
        elif entity_type == "Environment":
            assignments[entity] = "背景区"
            
        # 容器类 -> 智能判断
        elif entity_type == "Container":
            # 基于大小和用途判断
            if _is_large_container(entity):
                assignments[entity] = "背景区"  # 大型容器（桌子、柜子等）
            else:
                assignments[entity] = "主体区"  # 小型容器（杯子、盘子等）
        
        # 食物类 -> 主体区（活动相关）
        elif entity_type == "Food":
            assignments[entity] = "主体区"
            
        else:
            # 其他类型基于语义判断
            assignments[entity] = _semantic_zone_assignment(entity)
    
    return assignments

def _is_large_container(entity):
    """判断是否为大型容器（应分配到背景区）"""
    large_container_hints = [
        "桌子", "台", "柜", "架", "床", "沙发", "椅子",  # 家具
        "墙", "地", "房", "建筑", "平台", "表面"         # 环境结构
    ]
    return any(hint in entity for hint in large_container_hints)

def _semantic_zone_assignment(entity):
    """基于语义的区域分配"""
    # 动态物体倾向于主体区
    dynamic_hints = ["移动", "活动", "手持", "携带", "拿", "穿", "戴"]
    if any(hint in entity for hint in dynamic_hints):
        return "主体区"
    
    # 静态/环境物体倾向于背景区  
    static_hints = ["固定", "背景", "景", "光", "影", "氛围", "环境"]
    if any(hint in entity for hint in static_hints):
        return "背景区"
    
    # 颜色+物体：基于物体性质判断
    if any(color in entity for color in ["红", "黄", "蓝", "绿", "黑", "白", "粉", "紫", "橙", "棕"]):
        # 移除颜色部分，分析物体本身
        cleaned_entity = entity
        for color in ["红色", "黄色", "蓝色", "绿色", "黑色", "白色", "粉色", "紫色", "橙色", "棕色"]:
            cleaned_entity = cleaned_entity.replace(color, "")
        
        # 基于清理后的实体重新判断
        if any(hint in cleaned_entity for hint in ["衣", "帽", "鞋", "包", "饰"]):
            return "主体区"  # 服装配饰
        elif any(hint in cleaned_entity for hint in ["桌", "椅", "墙", "地", "窗"]):
            return "背景区"  # 环境物体
    
    # 默认分配到主体区（保守策略）
    return "主体区"


def _is_core_entity(entity, entity_type, entity_relations, all_entities):
    """通用的核心实体识别算法"""
    # 1. 基于实体类型的核心判断
    if entity_type == "Person":
        return True
    
    # 2. 基于关系度的判断：如果一个实体被很多其他实体引用，它可能是核心
    incoming_count = sum(1 for other_entity, relations in entity_relations.items() 
                        if any(rel["target"] == entity for rel in relations))
    
    # 3. 基于大小/重要性的判断：大型物体更可能是核心
    large_object_hints = ["桌子", "椅子", "床", "沙发", "车", "房子", "建筑", "树", "山", "海", "湖"]
    if any(hint in entity for hint in large_object_hints):
        return True
    
    # 4. 环境核心：如果实体类型是Environment且有子实体
    if entity_type == "Environment":
        outgoing_count = len(entity_relations.get(entity, []))
        if outgoing_count > 0:  # 有子实体的环境物体
            return True
    
    # 5. 容器核心：如果是容器且包含多个物品
    if entity_type == "Container":
        outgoing_count = len(entity_relations.get(entity, []))
        if outgoing_count >= 2:  # 包含多个物品的容器
            return True
    
    # 6. 如果实体被引用次数较多，可能是核心
    if incoming_count >= 2:
        return True
    
    return False

def _is_hierarchical_relationship(predicate):
    """智能判断是否为层级关系（包含/归属关系）"""
    # 物理包含关系
    containment_words = ["包含", "装", "有", "里面", "内", "中有", "存放", "放置"]
    
    # 穿戴关系
    wearing_words = ["穿", "戴", "佩戴", "佩", "著", "系", "挂"]
    
    # 持有关系  
    holding_words = ["拿", "抱", "握", "持", "捧", "举", "托", "拿着", "手持"]
    
    # 支撑关系
    support_words = ["上", "支撑", "承载", "托", "顶", "载", "负载", "搭"]
    
    # 归属关系
    belonging_words = ["属于", "归", "从属", "隶属", "是"]
    
    # 空间关系（可能表示包含）
    spatial_words = ["在", "位于", "处于", "坐落", "置于"]
    
    all_hierarchical = (containment_words + wearing_words + holding_words + 
                       support_words + belonging_words + spatial_words)
    
    return any(keyword in predicate for keyword in all_hierarchical)

def _calculate_entity_level(entity, entity_parent):
    """计算实体层级（基于父子关系链）"""
    # 基础层级
    base_levels = {
        "小女孩餐厅用餐场景": 1,
        "主体区": 2,
        "背景区": 2
    }
    
    if entity in base_levels:
        return base_levels[entity]
    
    # 递归计算层级
    if entity in entity_parent:
        parent = entity_parent[entity]
        parent_level = _calculate_entity_level(parent, entity_parent)
        return parent_level + 1
    
    # 默认层级3（孤立节点）
    return 3

def _determine_edge_relationship(parent, child, triples):
    """智能确定边的关系类型"""
    # 在三元组中查找对应的关系
    for t in triples:
        if t["subject"] == parent and t["object"] == child:
            pred = t["predicate"]
            return _map_predicate_to_relationship(pred)
    
    # 如果没找到直接关系，基于实体类型推断
    return _infer_relationship_by_types(parent, child)

def _map_predicate_to_relationship(predicate):
    """将谓词映射为标准化的关系类型，避免过度使用'包含'"""
    pred_lower = predicate.lower()
    
    # 物理接触关系
    if any(word in pred_lower for word in ["穿着", "穿", "戴着", "戴", "佩戴", "佩", "系着", "戴上"]):
        return "wears", "穿戴"
    
    # 持有/抓取关系  
    elif any(word in pred_lower for word in ["拿着", "拿", "抓着", "抓", "握着", "握", "持", "捧", "举", "托", "手持"]):
        return "holds", "拿着"
    
    # 食用/享用关系
    elif any(word in pred_lower for word in ["享用", "品尝", "食用", "吃", "喝", "品", "尝"]):
        return "consumes", "享用"
    
    # 支撑/承载关系
    elif any(word in pred_lower for word in ["支撑着", "支撑", "承载", "托着", "托", "载着", "载", "搭", "放在"]):
        return "supports", "支撑"
    
    # 容纳/装载关系
    elif any(word in pred_lower for word in ["装着", "装", "盛着", "盛", "容纳", "装满", "填满"]):
        return "contains", "装着"
    
    # 展示/呈现关系
    elif any(word in pred_lower for word in ["展示", "显示", "呈现", "展现", "表现", "透过", "穿过"]):
        return "displays", "展示"
    
    # 观察/视觉关系
    elif any(word in pred_lower for word in ["看向", "望着", "注视", "观察", "看", "望", "视", "见"]):
        return "observes", "观察"
    
    # 空间邻近关系
    elif any(word in pred_lower for word in ["靠近", "旁边", "附近", "邻近", "毗邻", "相邻"]):
        return "near", "邻近"
    
    # 位置关系
    elif any(word in pred_lower for word in ["位于", "坐在", "站在", "躺在", "处于", "在"]):
        return "located_at", "位于"
    
    # 组成/成分关系
    elif any(word in pred_lower for word in ["夹着", "包裹", "含有", "由", "组成", "构成"]):
        return "consists_of", "由...组成"
    
    # 使用/操作关系
    elif any(word in pred_lower for word in ["使用", "操作", "控制", "运用", "利用"]):
        return "uses", "使用"
    
    # 一般包含关系（作为最后备选）
    elif any(word in pred_lower for word in ["有", "里面", "内", "包含", "存放"]):
        return "contains", "包含"
    
    # 如果都不匹配，保持原始关系但分析语义
    else:
        # 尝试基于语义推断关系类型
        semantic_type = _infer_semantic_relationship_type(predicate)
        return semantic_type, predicate

def _infer_semantic_relationship_type(predicate):
    """基于语义推断关系类型"""
    pred_lower = predicate.lower()
    
    # 动作类关系
    if any(char in pred_lower for char in ["着", "了", "过"]):  # 带动作标记
        return "action"
    
    # 状态类关系
    elif any(word in pred_lower for word in ["是", "为", "成为", "变成"]):
        return "state"
    
    # 空间类关系
    elif any(word in pred_lower for word in ["上", "下", "左", "右", "前", "后", "中", "外"]):
        return "spatial"
    
    # 默认关系
    else:
        return "relates_to"

def _infer_relationship_by_types(parent, child):
    """基于实体类型推断关系"""
    parent_type = _infer_entity_type(parent)
    child_type = _infer_entity_type(child)
    
    # 人物相关关系
    if parent_type == "Person":
        if child_type == "Clothing":
            return "wears", "穿着"
        elif child_type == "Accessory":
            return "wears", "佩戴"
        elif child_type == "Food":
            return "consumes", "享用"
        elif child_type == "Container":
            return "uses", "使用"
        else:
            return "holds", "拿着"
    
    # 容器相关关系
    elif parent_type == "Container":
        if child_type == "Food":
            return "contains", "盛着"
        elif child_type == "Object":
            return "contains", "装着"
        else:
            return "contains", "容纳"
    
    # 环境相关关系
    elif parent_type == "Environment":
        if child_type in ["Container", "Food", "Object"]:
            return "supports", "支撑"
        elif child_type == "Person":
            return "contains", "包含"
        else:
            return "located_at", "位于"
    
    # 食物相关关系
    elif parent_type == "Food" and child_type == "Food":
        return "consists_of", "含有"
    
    # 区域相关关系
    elif parent in ["主体区", "背景区"]:
        if child_type == "Person":
            return "contains", "包含"
        elif child_type == "Environment":
            return "contains", "包含"
        else:
            return "contains", "位于"
    
    # 窗户/透明物体的特殊关系
    elif "窗" in parent:
        return "displays", "展示"
    
    # 默认关系
    else:
        # 基于名称特征判断
        if any(word in parent for word in ["桌", "台", "架", "柜"]):
            return "supports", "支撑"
        elif any(word in parent for word in ["碗", "盘", "杯", "瓶"]):
            return "contains", "装着"
        else:
            return "relates_to", "关联"

def _determine_entity_level_fixed(entity, entity_relations, entity_types):
    """确定实体层级（从Level 3开始）"""
    entity_type = entity_types.get(entity, "Object")
    
    # 基础层级映射（从Level 3开始）
    base_levels = {
        "Person": 3,
        "Environment": 3,
        "Object": 3,
        "Clothing": 4,
        "Accessory": 4,
        "Food": 4,
        "Container": 3
    }
    
    base_level = base_levels.get(entity_type, 3)
    
    # 根据关系调整层级
    if entity in entity_relations:
        relations = entity_relations[entity]
        # 如果实体有很多子关系，可能需要在更高层级
        if len(relations) > 2:
            base_level += 1
    
    return base_level


def _extract_color_attribute(entity):
    """提取颜色属性"""
    color_keywords = ["红色", "黄色", "蓝色", "绿色", "黑色", "白色", "粉色", "紫色"]
    for color in color_keywords:
        if color in entity:
            return color
    return None


def _map_relationship(predicate):
    """映射关系"""
    rel_map = {
        "穿": ("wears", "穿着"), "着": ("wears", "穿着"), "戴": ("wears", "佩戴"),
        "包含": ("contains", "包含"), "里面": ("contains", "里面"), "中有": ("contains", "包含"),
        "坐": ("sits_on", "坐在"), "站": ("stands_on", "站在"),
        "拿": ("holds", "拿着"), "抱": ("hugs", "抱着"),
        "左": ("left_of", "左侧"), "右": ("right_of", "右侧"),
        "上": ("above", "上方"), "下": ("below", "下方"),
        "前": ("in_front_of", "前面"), "后": ("behind", "后面"),
        "旁边": ("next_to", "旁边"), "附近": ("near", "附近")
    }
    
    for key, value in rel_map.items():
        if key in predicate:
            return value
    
    return ("relates_to", predicate)


def _generate_smart_scene_summary(triples, scene_title):
    """根据三元组内容智能生成场景概述"""
    # 如果场景标题有效且不是默认值，直接使用
    if scene_title and scene_title != "场景" and len(scene_title) <= 20:
        return scene_title
    
    # 根据三元组内容智能生成场景概述
    if triples and len(triples) > 0:
        # 提取关键实体和动作
        entities = set()
        actions = set()
        
        for triple in triples:
            if isinstance(triple, dict):
                s = triple.get("subject", "")
                o = triple.get("object", "")
                p = triple.get("predicate", "")
                
                entities.add(s)
                entities.add(o)
                actions.add(p)
        
        # 检查是否包含人物
        person_keywords = ["女孩", "男孩", "小孩", "人", "女士", "先生", "小女孩"]
        has_person = any(any(kw in entity for kw in person_keywords) for entity in entities)
        
        # 检查是否包含食物相关
        food_keywords = ["餐", "吃", "食物", "汉堡", "薯条", "沙拉", "饮料", "餐盘", "沙拉碗"]
        has_food = any(any(kw in entity or kw in action for kw in food_keywords) for entity in entities for action in actions)
        
        # 检查是否包含室内场景
        indoor_keywords = ["室内", "餐厅", "桌子", "椅子", "窗户", "快餐店"]
        has_indoor = any(any(kw in entity for kw in indoor_keywords) for entity in entities)
        
        # 检查是否包含户外场景
        outdoor_keywords = ["户外", "公园", "街道", "广场", "花园"]
        has_outdoor = any(any(kw in entity for kw in outdoor_keywords) for entity in entities)
        
        # 检查是否包含学习场景
        study_keywords = ["学习", "上课", "教室", "书本", "笔记本"]
        has_study = any(any(kw in entity or kw in action for kw in study_keywords) for entity in entities for action in actions)
        
        # 检查是否包含运动场景
        sport_keywords = ["运动", "跑步", "打球", "健身", "游泳"]
        has_sport = any(any(kw in entity or kw in action for kw in sport_keywords) for entity in entities for action in actions)
        
        # 根据内容生成更具体的概述
        if has_person and has_food and has_indoor:
            return "小女孩餐厅用餐场景"
        elif has_person and has_food:
            return "人物用餐场景"
        elif has_person and has_indoor:
            return "室内人物活动场景"
        elif has_person and has_outdoor:
            return "户外人物活动场景"
        elif has_person and has_study:
            return "学习场景"
        elif has_person and has_sport:
            return "运动场景"
        elif has_person:
            return "人物活动场景"
        elif has_food:
            return "用餐场景"
        elif has_indoor:
            return "室内场景"
        elif has_outdoor:
            return "户外场景"
        else:
            return "活动场景"
    
    return "场景"


def _build_sub_levels(nodes, edges, triples, processed_entities, entity_types):
    """构建子层级"""
    # 处理包含关系，创建子层级
    for t in triples:
        s, o, p = t["subject"], t["object"], t["predicate"]
        
        # 如果存在包含关系，创建子层级
        if any(k in p for k in ["包含", "里面", "中有", "装着"]) and s in processed_entities and o in processed_entities:
            # 找到父实体的层级
            parent_level = None
            for node in nodes:
                if node["id"] == s:
                    parent_level = node["level"]
                    break
            
            if parent_level:
                # 子实体层级比父实体高1
                child_level = parent_level + 1
                
                # 更新子实体的层级
                for node in nodes:
                    if node["id"] == o:
                        node["level"] = child_level
                        break
