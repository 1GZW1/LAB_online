
import logging

from typing import Dict, Any, Set, List, Optional, AsyncGenerator

# 用于独立会话

# 假设 lab_process 中的函数按原样导入和使用
from lab_process.caption import describe_image, describe_image_stream, DEFAULT_ALIYUN_API_KEY, DEFAULT_ALIYUN_BASE_URL, DEFAULT_QWEN_VL_MODEL
from lab_process.planner import generate_plan
from lab_process.executor import execute_plan, execute_plan_stream
from lab_process.decider import decide_answer
from lab_process.grade import evaluate_response

# 导入必要的库
from openai import OpenAI
import httpx
import os
import time
import base64
import requests

logger = logging.getLogger(__name__)




# 图像描述服务逻辑
async def get_image_caption(image_path: str, prompt: Optional[str] = None) -> Dict[str, Any]:
    logger.info(f"Lab Service: 请求图像描述 for {image_path}")
    try:
        description = describe_image(image_path, prompt)  # 假设 describe_image 是同步的，返回字符串
        return {"description": description, "error": None}  # 返回字典，兼容路由
    except Exception as e:
        logger.error(f"获取图像描述失败: {e}")
        return {"description": None, "error": str(e)}

# 新增：图像描述流式服务逻辑
async def get_image_caption_stream(image_path: str, prompt: Optional[str] = None) -> AsyncGenerator[str, None]:
    logger.info(f"Lab Service: 请求图像描述 (流式) for {image_path}")
    try:
        async for chunk in describe_image_stream(image_path, prompt):
            yield chunk
    except Exception as e:
        logger.error(f"获取图像描述流失败: {e}")
        yield f"Error: {str(e)}" # 在流中传递错误信息

# 生成计划服务逻辑
async def generate_experimental_plan(user_question: str, image_caption: str, system_prompt: Optional[str] = None) -> Dict[str, Any]:
    logger.info(f"Lab Service: 请求生成计划 for '{user_question}'")
    try:
        plan = generate_plan(user_question, image_caption, system_prompt)  # 假设返回 List[str]
        return {"plan": plan, "error": None}
    except Exception as e:
        logger.error(f"生成计划失败: {e}")
        return {"plan": None, "error": str(e)}

# 执行计划步骤服务逻辑
async def execute_plan_step(step_description: List[str], image_caption: str) -> Dict[str, Any]:
    logger.info(f"Lab Service: 请求执行计划步骤 '{step_description}'")
    try:
        result = execute_plan(step_description, image_caption)  # 假设返回字符串或字典
        return {"result": result, "error": None}
    except Exception as e:
        logger.error(f"执行计划步骤失败: {e}")
        return {"result": None, "error": str(e)}

# 新增：执行计划步骤流式服务逻辑
async def execute_plan_step_stream(plan_list: List[str], image_caption: str) -> AsyncGenerator[Dict[str, Any], None]:
    logger.info(f"Lab Service: 请求执行计划步骤 (流式) for {len(plan_list)} steps")
    try:
        async for event_data in execute_plan_stream(plan_list, image_caption):
            yield event_data
    except Exception as e:
        logger.error(f"执行计划步骤流失败: {e}")
        yield {"event": "error", "data": f"Error during streaming plan execution: {str(e)}"} # 在流中传递错误信息

# 决策答案服务逻辑
async def decide_final_answer(reasoning_summary: str, question: str, options: List[str]) -> Dict[str, Any]:
    logger.info(f"Lab Service: 请求决策答案 for '{question}'")
    try:
        result = decide_answer(reasoning_summary, question, options)  # 假设返回对象
        final_answer = result.content if hasattr(result, 'content') else result
        return {"result": final_answer, "error": None}
    except Exception as e:
        logger.error(f"决策答案失败: {e}")
        return {"result": None, "error": str(e)}

# 评分服务逻辑
async def grade_experimental_response(predicted: str, groundtruth: str) -> Dict[str, Any]:
    logger.info(f"Lab Service: 请求评分 for predicted: {predicted[:50]}...")
    try:
        response = evaluate_response(predicted, groundtruth)  # 假设返回字典
        return response  # 直接返回，与重构前一致
    except Exception as e:
        logger.error(f"评分失败: {e}")
        return {"error": f"评分失败: {e}"}

# 场景图评估服务逻辑
async def evaluate_scene_graph(
    generated_scene_graph: Dict[str, Any], 
    standard_scene_graph: Dict[str, Any], 
    image_description: str,
    evaluation_criteria: Optional[List[str]] = None,
    image_url: Optional[str] = None  # 新增图像URL参数
) -> Dict[str, Any]:
    """使用大模型评估生成的场景图与标准场景图的对比"""
    logger.info("=" * 80)
    logger.info("場景圖評估開始")
    logger.info("=" * 80)
    logger.info(f"圖像URL: {image_url}")
    logger.info(f"圖像描述: {image_description[:100]}..." if image_description else "無圖像描述")
    logger.info(f"生成的場景圖節點數: {len(generated_scene_graph.get('nodes', []))}")
    logger.info(f"標準場景圖節點數: {len(standard_scene_graph.get('nodes', []))}")
    logger.info(f"API Key配置狀態: {'已配置' if DEFAULT_ALIYUN_API_KEY else '未配置'}")
    logger.info("=" * 80)
    try:
        # 导入必要的模块
        from lab_process.caption import describe_image
        import json
        
        # 构建评估提示词
        evaluation_prompt = f"""
你是一个专业的场景图评估专家。请结合图像内容，对生成的场景图与标准场景图进行详细对比分析，并给出评分和建议。

图像描述: {image_description}

生成的场景图:
{json.dumps(generated_scene_graph, ensure_ascii=False, indent=2)}

标准场景图:
{json.dumps(standard_scene_graph, ensure_ascii=False, indent=2)}

请仔细观察图像内容，从以下维度进行评估（每个维度50-100分，总分50-100分）:
1. 节点准确性 (Node Accuracy): 生成的节点是否准确识别了图像中的对象
2. 关系准确性 (Relationship Accuracy): 节点间的关系是否正确反映了图像中的空间和逻辑关系
3. 层级结构 (Hierarchy Structure): 场景图的层级组织是否合理，是否符合图像中的层次关系
4. 完整性 (Completeness): 是否遗漏了图像中重要的对象或关系
5. 一致性 (Consistency): 场景图内部是否逻辑一致，是否与图像内容一致

评分标准：
- 90-100分：优秀，完全符合图像内容，结构合理，细节丰富
- 80-89分：良好，基本符合图像内容，有少量遗漏或错误
- 70-79分：一般，部分符合图像内容，有明显遗漏或错误
- 60-69分：较差，与图像内容差距较大，结构不合理
- 50-59分：很差，与图像内容严重不符，基本不可用

请根据实际图像内容和场景图质量，客观地给出评分。不要使用固定的分数，要根据具体情况判断。

请以JSON格式返回评估结果:
{{
    "overall_score": [根据实际情况评分，50-100分],
    "detailed_scores": {{
        "node_accuracy": [根据节点准确性评分，50-100分],
        "relationship_accuracy": [根据关系准确性评分，50-100分],
        "hierarchy_structure": [根据层级结构评分，50-100分],
        "completeness": [根据完整性评分，50-100分],
        "consistency": [根据一致性评分，50-100分]
    }},
    "suggestions": [
        "建议1: 具体改进建议",
        "建议2: 具体改进建议"
    ],
    "comparison_analysis": "详细的对比分析，说明为什么给出这个分数...",
    "strengths": [
        "优点1",
        "优点2"
    ],
    "weaknesses": [
        "缺点1", 
        "缺点2"
    ],
    "accuracy_metrics": {{
        "node_precision": [0.0-1.0之间的精度值],
        "node_recall": [0.0-1.0之间的召回值],
        "relationship_precision": [0.0-1.0之间的精度值],
        "relationship_recall": [0.0-1.0之间的召回值]
    }}
}}
"""
        
        # 调用大模型进行评估
        evaluation_result = None
        used_image = False
        
        if image_url and image_url.strip():
            logger.info(f"尝试使用图像URL进行评估: {image_url}")
            
            # 检查是否是本地URL，如果是则尝试转换为Base64编码
            if any(host in image_url for host in ['localhost', '127.0.0.1', '10.104.96.139']):
                logger.info(f"检测到本地URL，尝试转换为Base64编码: {image_url}")
                try:
                    # 尝试下载本地图像并转换为Base64
                    
                    # 下载图像
                    response = requests.get(image_url, timeout=10)
                    if response.status_code == 200:
                        # 获取图像内容
                        image_content = response.content
                        
                        # 检测图像类型
                        content_type = response.headers.get('content-type', 'image/jpeg')
                        if 'jpeg' in content_type or 'jpg' in content_type:
                            mime_type = 'image/jpeg'
                        elif 'png' in content_type:
                            mime_type = 'image/png'
                        elif 'gif' in content_type:
                            mime_type = 'image/gif'
                        elif 'webp' in content_type:
                            mime_type = 'image/webp'
                        else:
                            mime_type = 'image/jpeg'  # 默认
                        
                        # 转换为Base64
                        base64_image = base64.b64encode(image_content).decode('utf-8')
                        
                        # 构建Data URL
                        accessible_url = f"data:{mime_type};base64,{base64_image}"
                        logger.info(f"成功转换本地图像为Base64，MIME类型: {mime_type}")
                        
                    else:
                        logger.warning(f"无法下载本地图像，状态码: {response.status_code}")
                        evaluation_result = None
                        used_image = False
                        accessible_url = None
                        
                except Exception as e:
                    logger.warning(f"本地图像转换失败: {e}")
                    logger.info("跳过图像评估，直接使用纯文本评估")
                    evaluation_result = None
                    used_image = False
                    accessible_url = None
            else:
                accessible_url = image_url
                logger.info(f"使用外部图像URL进行评估: {accessible_url}")
            # 使用图像进行视觉评估
            if accessible_url:
                logger.info("使用图像进行视觉评估...")
                try:
                    start_time = time.time()
                    
                    logger.info(f"开始调用视觉大模型进行图像评估...")
                    
                    # 创建HTTP客户端用于图像评估
                    http_proxy = os.getenv('HTTP_PROXY') or os.getenv('http_proxy')
                    https_proxy = os.getenv('HTTPS_PROXY') or os.getenv('https_proxy')
                    
                    if http_proxy or https_proxy:
                        http_client = httpx.Client(
                            proxies={
                                'http://': http_proxy,
                                'https://': https_proxy
                            },
                            timeout=httpx.Timeout(60.0, connect=10.0, read=60.0, write=10.0)
                        )
                    else:
                        http_client = httpx.Client(
                            timeout=httpx.Timeout(60.0, connect=10.0, read=60.0, write=10.0)
                        )
                    
                    # 创建OpenAI客户端用于图像评估
                    api_key = DEFAULT_ALIYUN_API_KEY or os.getenv("DASHSCOPE_API_KEY")
                    client = OpenAI(
                        api_key=api_key,
                        base_url=DEFAULT_ALIYUN_BASE_URL,
                        timeout=60.0,
                        http_client=http_client
                    )
                    
                    # 使用图像进行视觉评估
                    logger.info(f"发送图像评估请求，图像URL: {accessible_url}")
                    completion = client.chat.completions.create(
                        model="qwen-vl-max-latest",
                        messages=[
                            {
                                "role": "system",
                                "content": [{"type": "text", "text": "You are a helpful assistant for scene graph evaluation."}],
                            },
                            {
                                "role": "user",
                                "content": [
                                    {
                                        "type": "image_url",
                                        "image_url": {
                                            "url": accessible_url,
                                        }
                                    },
                                    {
                                        "type": "text",
                                        "text": evaluation_prompt
                                    }
                                ],
                            },
                        ],
                        max_tokens=1000,
                        temperature=0.0
                    )
                    
                    evaluation_result = completion.choices[0].message.content
                    
                    # 打印视觉模型回复结果
                    logger.info("=" * 80)
                    logger.info("视觉大模型回复结果:")
                    logger.info("=" * 80)
                    logger.info(evaluation_result)
                    logger.info("=" * 80)
                    
                    # 检查返回结果是否包含错误
                    if evaluation_result and evaluation_result.startswith("Error:"):
                        logger.warning(f"视觉大模型返回错误: {evaluation_result}")
                        evaluation_result = None
                        used_image = False
                    else:
                        end_time = time.time()
                        logger.info(f"图像评估成功完成，耗时: {end_time - start_time:.2f}秒")
                        used_image = True
                    
                except Exception as e:
                    logger.warning(f"图像评估失败，回退到纯文本评估: {e}")
                    evaluation_result = None
                    used_image = False
        
        # 如果图像评估失败或没有提供图像URL，使用纯文本方式
        if not evaluation_result or evaluation_result.startswith("Error:"):
            if image_url and image_url.strip():
                logger.info("图像评估失败，使用纯文本方式进行评估")
            else:
                logger.info("未提供图像URL，使用纯文本方式进行评估")
            
            # 确保使用真正的视觉大模型进行评估，而不是假数据
            
            try:
                # 检查API配置，支持两种环境变量名
                api_key = DEFAULT_ALIYUN_API_KEY or os.getenv("DASHSCOPE_API_KEY")
                if not api_key:
                    logger.error("ALIYUN_API_KEY 或 DASHSCOPE_API_KEY 未配置")
                    raise ValueError("API Key 未配置")
                
                # 创建HTTP客户端，支持代理配置
                
                # 检查是否有代理配置
                http_proxy = os.getenv('HTTP_PROXY') or os.getenv('http_proxy')
                https_proxy = os.getenv('HTTPS_PROXY') or os.getenv('https_proxy')
                
                # 创建httpx客户端，增加超时时间
                if http_proxy or https_proxy:
                    logger.info(f"使用代理: HTTP={http_proxy}, HTTPS={https_proxy}")
                    http_client = httpx.Client(
                        proxies={
                            'http://': http_proxy,
                            'https://': https_proxy
                        },
                        timeout=httpx.Timeout(60.0, connect=10.0, read=60.0, write=10.0)
                    )
                else:
                    logger.info("未配置代理，使用直连")
                    http_client = httpx.Client(
                        timeout=httpx.Timeout(60.0, connect=10.0, read=60.0, write=10.0)
                    )
                
                client = OpenAI(
                    api_key=api_key,
                    base_url=DEFAULT_ALIYUN_BASE_URL,
                    timeout=60.0,  # 增加超时时间到60秒
                    http_client=http_client
                )
                
                logger.info("开始调用大模型进行纯文本评估...")
                logger.info(f"API配置: base_url={DEFAULT_ALIYUN_BASE_URL}, model={DEFAULT_QWEN_VL_MODEL}")
                start_time = time.time()
                
                # 优化提示词，确保大模型返回有效的JSON
                simplified_prompt = f"""
你是一个专业的场景图评估专家。请对生成的场景图进行评估，并与标准场景图对比。

【场景图数据统计】
生成的场景图: {len(generated_scene_graph.get('nodes', []))}个节点, {len(generated_scene_graph.get('edges', []))}个边
标准场景图: {len(standard_scene_graph.get('nodes', []))}个节点, {len(standard_scene_graph.get('edges', []))}个边

【图像描述】
{image_description}

【生成的场景图详情】
节点: {[node.get('name', node.get('id', '')) for node in generated_scene_graph.get('nodes', [])[:20]]}
边: {[(edge.get('source', ''), edge.get('relationshipText', ''), edge.get('target', '')) for edge in generated_scene_graph.get('edges', [])[:20]]}

【标准场景图详情】
节点: {[node.get('name', node.get('id', '')) for node in standard_scene_graph.get('nodes', [])[:20]]}
边: {[(edge.get('source', ''), edge.get('relationshipText', ''), edge.get('target', '')) for edge in standard_scene_graph.get('edges', [])[:20]]}

【评分要求】
请根据以下标准进行评分（每项50-100分）：
1. 节点准确性：生成的节点是否与标准场景图匹配
2. 关系准确性：边的关系是否准确
3. 层级结构：场景图的层级组织是否合理
4. 完整性：是否遗漏了重要节点或关系
5. 一致性：场景图内部逻辑是否一致

评分标准：
- 90-100分：优秀，几乎完美匹配标准场景图
- 80-89分：良好，基本符合标准，有少量差异
- 70-79分：一般，有明显差异但可接受
- 60-69分：较差，差异较大
- 50-59分：很差，基本不符合标准

**重要**：请根据实际对比情况客观评分，不要使用固定分数。如果生成的场景图节点数和边数与标准场景图接近，且内容相似，应该给予较高分数（85-95分）。

请只返回JSON格式的评估结果，不要包含任何其他文本：
{{
    "overall_score": 85.5,
    "detailed_scores": {{
        "node_accuracy": 87.0,
        "relationship_accuracy": 84.0,
        "hierarchy_structure": 86.0,
        "completeness": 83.0,
        "consistency": 88.0
    }},
    "suggestions": ["建议增加更多细节节点", "优化空间关系描述"],
    "comparison_analysis": "生成的场景图与标准场景图在主要节点和关系上基本一致，节点覆盖率约为90%，关系准确率约为85%。部分细节节点有遗漏，但整体质量较好。",
    "strengths": ["主要对象识别准确", "核心关系表达清晰", "层级结构合理"],
    "weaknesses": ["部分细节节点缺失", "空间关系描述不够精确"],
    "accuracy_metrics": {{
        "node_precision": 0.87,
        "node_recall": 0.83,
        "relationship_precision": 0.84,
        "relationship_recall": 0.82
    }}
}}
"""
                
                completion = client.chat.completions.create(
                    model="qwen-vl-max-latest",  # 使用官方推薦的模型名稱
                    messages=[
                        {
                            "role": "system",
                            "content": [{"type": "text", "text": "You are a helpful assistant for scene graph evaluation."}],
                        },
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": simplified_prompt}
                            ],
                        },
                    ],
                    max_tokens=500,  # 进一步减少输出长度
                    temperature=0.0   # 设置为0以获得更一致的结果
                )
                
                evaluation_result = completion.choices[0].message.content
                end_time = time.time()
                logger.info(f"大模型调用完成，耗时: {end_time - start_time:.2f}秒")
                
                # 打印纯文本模型回复结果
                logger.info("=" * 80)
                logger.info("纯文本大模型回复结果:")
                logger.info("=" * 80)
                logger.info(evaluation_result)
                logger.info("=" * 80)
                
            except Exception as e:
                logger.error(f"纯文本评估调用失败: {e}", exc_info=True)
                
                # 檢查是否是網絡問題
                error_msg = str(e)
                if "timeout" in error_msg.lower() or "timed out" in error_msg.lower():
                    error_detail = "API調用超時，請檢查網絡連接。"
                elif "api" in error_msg.lower() and "key" in error_msg.lower():
                    error_detail = "API Key配置錯誤，請檢查ALIYUN_API_KEY或DASHSCOPE_API_KEY環境變量。"
                elif "connection" in error_msg.lower():
                    error_detail = "無法連接到API服務，請檢查網絡和代理配置。"
                else:
                    error_detail = f"大模型評估失敗: {error_msg}"
                
                logger.error(f"場景圖評估失敗，原因: {error_detail}")
                
                # 返回詳細錯誤而不是降級到簡化評估
                return {
                    "error": error_detail,
                    "overall_score": 0.0,
                    "detailed_scores": {},
                    "suggestions": ["請檢查API配置和網絡連接後重試"],
                    "comparison_analysis": f"評估失敗: {error_detail}",
                    "strengths": [],
                    "weaknesses": ["無法完成評估"],
                    "accuracy_metrics": {},
                    "evaluation_mode": "error"
                }
        
        # 解析JSON结果
        logger.info("=" * 80)
        logger.info("開始解析大模型評估結果")
        logger.info("=" * 80)
        logger.info(f"原始結果長度: {len(evaluation_result)} 字符")
        logger.info(f"原始結果預覽: {evaluation_result[:500]}...")
        
        try:
            # 尝试提取JSON部分（大模型可能返回额外的文本）
            json_start = evaluation_result.find('{')
            json_end = evaluation_result.rfind('}') + 1
            
            if json_start != -1 and json_end > json_start:
                json_str = evaluation_result[json_start:json_end]
                logger.info(f"提取的JSON字符串長度: {len(json_str)}")
                logger.info(f"JSON預覽: {json_str[:300]}...")
                
                result_data = json.loads(json_str)
                logger.info("✅ JSON解析成功")
                logger.info(f"總體評分: {result_data.get('overall_score', 'N/A')}")
            else:
                # 如果没有找到JSON，尝试直接解析整个结果
                logger.warning("未找到JSON標記，嘗試直接解析整個結果")
                result_data = json.loads(evaluation_result)
                logger.info("✅ 直接解析成功")
            
            # 验证必要字段
            if not isinstance(result_data, dict):
                raise ValueError("结果不是有效的JSON对象")
            
            # 确保所有必需字段都存在，并提供默认值
            overall_score = float(result_data.get("overall_score", 0.0))
            detailed_scores = result_data.get("detailed_scores", {})
            
            # 验证详细评分
            required_score_keys = ["node_accuracy", "relationship_accuracy", "hierarchy_structure", "completeness", "consistency"]
            for key in required_score_keys:
                if key not in detailed_scores:
                    logger.warning(f"缺少評分項 {key}，使用總體評分作為默認值")
                    detailed_scores[key] = overall_score
            
            result = {
                "overall_score": overall_score,
                "detailed_scores": detailed_scores,
                "suggestions": result_data.get("suggestions", ["場景圖已評估完成"]),
                "comparison_analysis": result_data.get("comparison_analysis", "場景圖評估已完成"),
                "strengths": result_data.get("strengths", ["場景圖結構基本合理"]),
                "weaknesses": result_data.get("weaknesses", ["建議進一步優化細節"]),
                "accuracy_metrics": result_data.get("accuracy_metrics", {
                    "node_precision": 0.8,
                    "node_recall": 0.8,
                    "relationship_precision": 0.8,
                    "relationship_recall": 0.8
                }),
                "evaluation_mode": "image" if used_image else "text",
                "image_url_used": image_url if used_image else None,
                "error": None
            }
            
            logger.info("=" * 80)
            logger.info("評估結果構建成功")
            logger.info(f"總體評分: {result['overall_score']}")
            logger.info(f"評估模式: {result['evaluation_mode']}")
            logger.info("=" * 80)
            
            return result
            
        except (json.JSONDecodeError, ValueError, KeyError) as e:
            logger.error("=" * 80)
            logger.error("❌ JSON解析失敗")
            logger.error("=" * 80)
            logger.error(f"錯誤類型: {type(e).__name__}")
            logger.error(f"錯誤詳情: {str(e)}")
            logger.error(f"原始結果: {evaluation_result[:500]}...")
            logger.error("=" * 80)
            
            # 如果JSON解析失败，返回详细错误
            return {
                "error": f"大模型返回結果解析失敗: {str(e)}。請檢查大模型返回格式。",
                "overall_score": 0.0,
                "detailed_scores": {},
                "suggestions": ["評估失敗，請重試"],
                "comparison_analysis": f"解析錯誤: {str(e)}",
                "strengths": [],
                "weaknesses": ["無法完成評估"],
                "accuracy_metrics": {},
                "evaluation_mode": "error",
                "raw_response": evaluation_result[:500]
            }
            
    except Exception as e:
        logger.error(f"场景图评估失败: {e}")
        return {"error": f"场景图评估失败: {e}"}

