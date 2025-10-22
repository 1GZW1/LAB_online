# server/routers/experiment_typeb_router.py

import uuid
from datetime import datetime
from typing import Optional, Dict, List, Any

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from server.utils.auth_middleware import get_required_user, get_db
from server.models.user_model import User
from server.models.experiment_typeb_model import (
    TypeBExperimentSession, TypeBStep3Data, TypeBStep4Data, TypeBStep5Data,
    TypeBExperimentFile, TypeBSessionStatus, TypeBStepStatus
)
from src.utils.logging_config import logger

# --- 创建Type B实验路由器 ---
typeb_router = APIRouter(prefix="/experiments/typeb", tags=["Type B Experiments"])


# --- Pydantic模型定义 ---

class SessionCreate(BaseModel):
    """创建实验会话的请求模型"""
    experiment_id: int
    session_config: Optional[Dict[str, Any]] = None


class SessionResponse(BaseModel):
    """会话响应模型"""
    session_id: str
    status: str
    current_step: int
    created_at: str


class Step3DataUpdate(BaseModel):
    """Step 3数据更新模型"""
    selected_image_path: Optional[str] = None
    selected_image_description: Optional[str] = None
    selected_image_category: Optional[str] = None
    is_uploaded_image: Optional[bool] = False
    stage_descriptions: Optional[List[Dict[str, Any]]] = None
    prompt_inputs: Optional[List[Dict[str, Any]]] = None
    generated_image_description: Optional[str] = None
    step_status: Optional[str] = None


class Step4DataUpdate(BaseModel):
    """Step 4数据更新模型"""
    generation_results: Optional[List[Dict[str, Any]]] = None
    scene_graph_data: Optional[Dict[str, Any]] = None
    scene_json_url: Optional[str] = None
    final_3d_scene_graph: Optional[Dict[str, Any]] = None
    view_mode: Optional[str] = "2d"
    cached_session_id: Optional[str] = None
    generation_metadata: Optional[Dict[str, Any]] = None
    step_status: Optional[str] = None


class Step5DataUpdate(BaseModel):
    """Step 5数据更新模型"""
    plan_list: Optional[List[Dict[str, Any]]] = None
    execution_steps: Optional[List[Dict[str, Any]]] = None
    evaluation_result: Optional[Dict[str, Any]] = None
    generated_scene_graph: Optional[Dict[str, Any]] = None
    standard_scene_graph: Optional[Dict[str, Any]] = None
    similarity_score: Optional[float] = None
    coverage_score: Optional[float] = None
    accuracy_score: Optional[float] = None
    final_score: Optional[float] = None
    evaluation_metrics: Optional[Dict[str, Any]] = None
    step_status: Optional[str] = None


# --- 会话管理API ---

@typeb_router.post("/sessions", response_model=SessionResponse)
async def create_session(
    session_data: SessionCreate,
    current_user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """创建新的Type B实验会话"""
    try:
        # 生成唯一的会话ID
        session_id = str(uuid.uuid4())
        
        # 检查实验是否存在且为Type B类型
        from server.models.experiment_model import Experiment
        experiment = db.query(Experiment).filter(
            Experiment.id == session_data.experiment_id,
            Experiment.type == 'B'
        ).first()
        
        if not experiment:
            raise HTTPException(
                status_code=404,
                detail="Type B实验不存在"
            )
        
        # 检查用户是否已有该实验的活跃会话
        existing_session = db.query(TypeBExperimentSession).filter(
            TypeBExperimentSession.user_id == current_user.id,
            TypeBExperimentSession.experiment_id == session_data.experiment_id,
            TypeBExperimentSession.status == TypeBSessionStatus.ACTIVE
        ).first()
        
        if existing_session:
            logger.info(f"用户 {current_user.username} 已有活跃的实验会话: {existing_session.session_id}")
            return SessionResponse(
                session_id=existing_session.session_id,
                status=existing_session.status.value,
                current_step=existing_session.current_step,
                created_at=existing_session.created_at.isoformat()
            )
        
        # 创建新会话
        new_session = TypeBExperimentSession(
            session_id=session_id,
            user_id=current_user.id,
            experiment_id=session_data.experiment_id,
            session_config=session_data.session_config
        )
        
        db.add(new_session)
        db.commit()
        db.refresh(new_session)
        
        logger.info(f"为用户 {current_user.username} 创建了新的Type B实验会话: {session_id}")
        
        return SessionResponse(
            session_id=new_session.session_id,
            status=new_session.status.value,
            current_step=new_session.current_step,
            created_at=new_session.created_at.isoformat()
        )
        
    except Exception as e:
        logger.error(f"创建Type B实验会话失败: {e}")
        raise HTTPException(status_code=500, detail=f"创建会话失败: {str(e)}")


@typeb_router.get("/sessions/{session_id}")
async def get_session(
    session_id: str,
    current_user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """获取会话信息"""
    session = db.query(TypeBExperimentSession).filter(
        TypeBExperimentSession.session_id == session_id,
        TypeBExperimentSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    return session.to_dict()


@typeb_router.put("/sessions/{session_id}/step")
async def update_session_step(
    session_id: str,
    step: int = Query(..., ge=3, le=5, description="步骤号，范围3-5"),
    current_user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """更新会话当前步骤"""
    session = db.query(TypeBExperimentSession).filter(
        TypeBExperimentSession.session_id == session_id,
        TypeBExperimentSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    session.current_step = step
    session.updated_at = datetime.now()
    
    db.commit()
    db.refresh(session)
    
    return {"message": "步骤更新成功", "current_step": session.current_step}


@typeb_router.put("/sessions/{session_id}/complete")
async def complete_session(
    session_id: str,
    current_user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """完成实验会话"""
    session = db.query(TypeBExperimentSession).filter(
        TypeBExperimentSession.session_id == session_id,
        TypeBExperimentSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    session.status = TypeBSessionStatus.COMPLETED
    session.completed_at = datetime.now()
    session.updated_at = datetime.now()
    
    db.commit()
    db.refresh(session)
    
    return {"message": "实验会话已完成", "session": session.to_dict()}


# --- Step 3 数据管理API ---

@typeb_router.post("/sessions/{session_id}/step3")
async def create_or_update_step3_data(
    session_id: str,
    step3_data: Step3DataUpdate,
    current_user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """创建或更新Step 3数据"""
    # 验证会话权限
    session = db.query(TypeBExperimentSession).filter(
        TypeBExperimentSession.session_id == session_id,
        TypeBExperimentSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    # 查找或创建Step 3数据
    step3_record = db.query(TypeBStep3Data).filter(
        TypeBStep3Data.session_id == session_id
    ).first()
    
    if not step3_record:
        step3_record = TypeBStep3Data(session_id=session_id)
        db.add(step3_record)
    
    # 更新数据
    update_data = step3_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        if field == "step_status" and value:
            setattr(step3_record, field, TypeBStepStatus(value))
        else:
            setattr(step3_record, field, value)
    
    step3_record.updated_at = datetime.now()
    
    # 如果步骤完成，设置完成时间
    if step3_data.step_status == "completed":
        step3_record.completed_at = datetime.now()
    
    db.commit()
    db.refresh(step3_record)
    
    logger.info(f"用户 {current_user.username} 更新了Step 3数据，会话: {session_id}")
    
    return step3_record.to_dict()


@typeb_router.get("/sessions/{session_id}/step3")
async def get_step3_data(
    session_id: str,
    current_user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """获取Step 3数据"""
    # 验证会话权限
    session = db.query(TypeBExperimentSession).filter(
        TypeBExperimentSession.session_id == session_id,
        TypeBExperimentSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    step3_data = db.query(TypeBStep3Data).filter(
        TypeBStep3Data.session_id == session_id
    ).first()
    
    if not step3_data:
        return {"message": "Step 3数据不存在", "data": None}
    
    return step3_data.to_dict()


# --- Step 4 数据管理API ---

@typeb_router.post("/sessions/{session_id}/step4")
async def create_or_update_step4_data(
    session_id: str,
    step4_data: Step4DataUpdate,
    current_user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """创建或更新Step 4数据"""
    # 验证会话权限
    session = db.query(TypeBExperimentSession).filter(
        TypeBExperimentSession.session_id == session_id,
        TypeBExperimentSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    # 查找或创建Step 4数据
    step4_record = db.query(TypeBStep4Data).filter(
        TypeBStep4Data.session_id == session_id
    ).first()
    
    if not step4_record:
        step4_record = TypeBStep4Data(session_id=session_id)
        db.add(step4_record)
    
    # 更新数据
    update_data = step4_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        if field == "step_status" and value:
            setattr(step4_record, field, TypeBStepStatus(value))
        else:
            setattr(step4_record, field, value)
    
    step4_record.updated_at = datetime.now()
    
    # 如果步骤完成，设置完成时间
    if step4_data.step_status == "completed":
        step4_record.completed_at = datetime.now()
    
    db.commit()
    db.refresh(step4_record)
    
    logger.info(f"用户 {current_user.username} 更新了Step 4数据，会话: {session_id}")
    
    return step4_record.to_dict()


@typeb_router.get("/sessions/{session_id}/step4")
async def get_step4_data(
    session_id: str,
    current_user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """获取Step 4数据"""
    # 验证会话权限
    session = db.query(TypeBExperimentSession).filter(
        TypeBExperimentSession.session_id == session_id,
        TypeBExperimentSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    step4_data = db.query(TypeBStep4Data).filter(
        TypeBStep4Data.session_id == session_id
    ).first()
    
    if not step4_data:
        return {"message": "Step 4数据不存在", "data": None}
    
    return step4_data.to_dict()


# --- Step 5 数据管理API ---

@typeb_router.post("/sessions/{session_id}/step5")
async def create_or_update_step5_data(
    session_id: str,
    step5_data: Step5DataUpdate,
    current_user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """创建或更新Step 5数据"""
    # 验证会话权限
    session = db.query(TypeBExperimentSession).filter(
        TypeBExperimentSession.session_id == session_id,
        TypeBExperimentSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    # 查找或创建Step 5数据
    step5_record = db.query(TypeBStep5Data).filter(
        TypeBStep5Data.session_id == session_id
    ).first()
    
    if not step5_record:
        step5_record = TypeBStep5Data(session_id=session_id)
        db.add(step5_record)
    
    # 更新数据
    update_data = step5_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        if field == "step_status" and value:
            setattr(step5_record, field, TypeBStepStatus(value))
        else:
            setattr(step5_record, field, value)
    
    step5_record.updated_at = datetime.now()
    
    # 如果步骤完成，设置完成时间
    if step5_data.step_status == "completed":
        step5_record.completed_at = datetime.now()
    
    db.commit()
    db.refresh(step5_record)
    
    logger.info(f"用户 {current_user.username} 更新了Step 5数据，会话: {session_id}")
    
    return step5_record.to_dict()


@typeb_router.get("/sessions/{session_id}/step5")
async def get_step5_data(
    session_id: str,
    current_user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """获取Step 5数据"""
    # 验证会话权限
    session = db.query(TypeBExperimentSession).filter(
        TypeBExperimentSession.session_id == session_id,
        TypeBExperimentSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    step5_data = db.query(TypeBStep5Data).filter(
        TypeBStep5Data.session_id == session_id
    ).first()
    
    if not step5_data:
        return {"message": "Step 5数据不存在", "data": None}
    
    return step5_data.to_dict()


# --- 文件管理API ---

@typeb_router.post("/sessions/{session_id}/upload")
async def upload_file(
    session_id: str,
    file: UploadFile = File(...),
    file_type: str = "image",
    step_number: Optional[int] = None,
    file_purpose: Optional[str] = None,
    current_user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """上传文件"""
    import os
    from pathlib import Path
    
    # 验证会话权限
    session = db.query(TypeBExperimentSession).filter(
        TypeBExperimentSession.session_id == session_id,
        TypeBExperimentSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    # 创建上传目录
    upload_dir = Path("uploads") / "typeb_experiments" / session_id
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    # 保存文件
    file_path = upload_dir / file.filename
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    # 记录文件信息
    file_record = TypeBExperimentFile(
        session_id=session_id,
        file_type=file_type,
        file_name=file.filename,
        file_path=str(file_path),
        file_size=len(content),
        file_format=file.filename.split('.')[-1] if '.' in file.filename else None,
        step_number=step_number,
        file_purpose=file_purpose
    )
    
    db.add(file_record)
    db.commit()
    db.refresh(file_record)
    
    logger.info(f"用户 {current_user.username} 上传了文件: {file.filename}, 会话: {session_id}")
    
    return file_record.to_dict()


@typeb_router.get("/sessions/{session_id}/files")
async def get_session_files(
    session_id: str,
    file_type: Optional[str] = None,
    current_user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """获取会话的文件列表"""
    # 验证会话权限
    session = db.query(TypeBExperimentSession).filter(
        TypeBExperimentSession.session_id == session_id,
        TypeBExperimentSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    query = db.query(TypeBExperimentFile).filter(
        TypeBExperimentFile.session_id == session_id
    )
    
    if file_type:
        query = query.filter(TypeBExperimentFile.file_type == file_type)
    
    files = query.all()
    
    return [file_record.to_dict() for file_record in files]


# --- 完整会话数据获取API ---

@typeb_router.get("/sessions/{session_id}/complete")
async def get_complete_session_data(
    session_id: str,
    current_user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """获取完整的会话数据（包括所有步骤）"""
    # 验证会话权限
    session = db.query(TypeBExperimentSession).filter(
        TypeBExperimentSession.session_id == session_id,
        TypeBExperimentSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    # 获取所有步骤数据
    step3_data = db.query(TypeBStep3Data).filter(TypeBStep3Data.session_id == session_id).first()
    step4_data = db.query(TypeBStep4Data).filter(TypeBStep4Data.session_id == session_id).first()
    step5_data = db.query(TypeBStep5Data).filter(TypeBStep5Data.session_id == session_id).first()
    
    # 获取文件列表
    files = db.query(TypeBExperimentFile).filter(TypeBExperimentFile.session_id == session_id).all()
    
    return {
        "session": session.to_dict(),
        "step3_data": step3_data.to_dict() if step3_data else None,
        "step4_data": step4_data.to_dict() if step4_data else None,
        "step5_data": step5_data.to_dict() if step5_data else None,
        "files": [file_record.to_dict() for file_record in files]
    }


# --- 用户会话列表API ---

@typeb_router.get("/my-sessions")
async def get_my_sessions(
    experiment_id: Optional[int] = None,
    status: Optional[str] = None,
    current_user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """获取当前用户的所有Type B实验会话"""
    query = db.query(TypeBExperimentSession).filter(
        TypeBExperimentSession.user_id == current_user.id
    )
    
    if experiment_id:
        query = query.filter(TypeBExperimentSession.experiment_id == experiment_id)
    
    if status:
        query = query.filter(TypeBExperimentSession.status == TypeBSessionStatus(status))
    
    sessions = query.order_by(TypeBExperimentSession.created_at.desc()).all()
    
    return [session.to_dict() for session in sessions]
