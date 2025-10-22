"""视觉模型相关的知识图谱API"""
import os
from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

# 四阶段视觉描述提示词（从原项目复制）
VISION_PROMPTS = {
    "system": """你是一名擅长多模态图像理解的视觉大模型助手。你的目标是对用户提供的图片给出准确、简洁、可验证的中文描述。
重要要求：
- 禁止过度推断，不能编造图片中不存在的信息；对不确定内容标注"无法确定/看不清/可能是…"
- 描述要客观中立、不包含个人隐私与身份识别（不要臆测人物真实身份/年龄/姓名等）
- 用简洁中文输出，避免重复；可使用逗号分隔的短句
- 若图片缺失或无法读取，直接返回"无法识别图片内容"
""",
    0: """任务：请对这张图片给出一个简短的"场景或事件概述"，控制在 1 句话之内。
要求：
- 优先回答"这是一张……场景/正在发生……事件"的形式
- 如果能判断场景类型（如室内/室外/婚礼/教学/会议/体育/街景等），请直说
- 对不确定的内容用"无法确定/看不清"描述
仅输出一句中文概述。""",
    1: """任务：请描述图片中的"主要主体与其动作/互动关系"，控制在 1-2 句话。
要求：
- 主体指人/动物/主要物体（如：一位/两个人、一名小孩、一只狗、一辆车）
- 说明谁与谁在做什么（如" A 正在对 B 做……"，" A 与 B ……互动"）
- 不要推测人物真实身份；不确定的信息要保守描述
仅输出 1-2 句中文描述。""",
    2: """任务：请描述图片的"背景与环境信息"，控制在 1-2 句话。
要求：
- 地点线索（室内/室外、自然/城市、场所类型），可见的环境元素（如：墙面、窗户、桌椅、街道、树木、建筑）
- 若有明显的时间线索（白天/夜晚/灯光氛围）或风格（婚礼/派对/会议/课堂等），简要指出
- 不确定就写"无法确定"
仅输出 1-2 句中文描述。""",
    3: """任务：请补充"关键细节"，控制在 1-3 句短句（或逗号分隔片段）。
要求：
- 小物件（如：花束、酒杯、电脑、标牌、路牌、屏幕内容的大致类型）
- 若能看清文字/标识，描述其大致类别（不要杜撰具体品牌或难以辨识的内容）
- 颜色/布局（如：主体位于画面中间/左侧、主色调偏暖/偏冷）
仅输出 1-3 句中文短句。"""
}

class VisionStageRequest(BaseModel):
    stageIndex: int  # 0-3: 概述/主体/背景/细节
    image_base64: str

vision_kg_router = APIRouter(tags=["Vision Knowledge Graph"], prefix="/kg/vision")

@vision_kg_router.post("/describe-stage")
def describe_vision_stage(req: VisionStageRequest):
    """
    视觉模型分阶段描述API
    注意：这是一个简化版本，需要配置视觉模型才能使用
    """
    try:
        if req.stageIndex not in VISION_PROMPTS:
            raise HTTPException(status_code=400, detail=f"Invalid stageIndex: {req.stageIndex}")
        
        # 这里应该调用视觉模型，但由于没有配置，返回示例描述
        stage_examples = {
            0: "这是一个室内用餐场景",
            1: "有个穿红色衣服的小女孩，手里拿着一个汉堡",
            2: "背景是明亮的室内环境，有窗户和桌椅",
            3: "托盘上放着沙拉、奶昔和薯条，奶昔是粉红色的"
        }
        
        description = stage_examples.get(req.stageIndex, "无法生成描述")
        
        return {
            "status": "success",
            "stageIndex": req.stageIndex,
            "description": description,
            "note": "这是示例描述，需要配置视觉模型API才能实现真实的图像描述功能"
        }
        
    except Exception as e:
        print(f"/kg/vision/describe-stage error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Vision model call failed: {str(e)}")
