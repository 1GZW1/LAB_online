# server/models/experiment_typeb_model.py

import enum
import json
from sqlalchemy import (Column, Integer, String, Float, ForeignKey, DateTime, 
                        Enum, Text, JSON, Boolean)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from server.models import Base

# --- 枚举定义 ---
class TypeBSessionStatus(enum.Enum):
    """Type B实验会话状态"""
    ACTIVE = "active"          # 活跃中
    PAUSED = "paused"          # 暂停
    COMPLETED = "completed"    # 已完成
    ABANDONED = "abandoned"    # 已放弃


class TypeBStepStatus(enum.Enum):
    """Type B实验步骤状态"""
    NOT_STARTED = "not_started"    # 未开始
    IN_PROGRESS = "in_progress"    # 进行中
    COMPLETED = "completed"        # 已完成
    SKIPPED = "skipped"           # 已跳过


# --- Type B 实验会话表 ---
class TypeBExperimentSession(Base):
    """
    Type B实验会话模型
    每个用户的每次实验执行都会创建一个独立的会话
    """
    __tablename__ = 'typeb_experiment_sessions'

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(64), nullable=False, unique=True, index=True)  # UUID格式会话ID
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    experiment_id = Column(Integer, ForeignKey('experiments.id'), nullable=False)
    
    # 会话状态和时间信息
    status = Column(Enum(TypeBSessionStatus), nullable=False, default=TypeBSessionStatus.ACTIVE)
    current_step = Column(Integer, default=3)  # 当前步骤 (3, 4, 5)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    completed_at = Column(DateTime, nullable=True)
    
    # 会话级别的配置和元数据
    session_config = Column(JSON, nullable=True)  # 会话配置信息
    
    # 关联关系
    user = relationship("User")
    experiment = relationship("Experiment")
    step3_data = relationship("TypeBStep3Data", back_populates="session", uselist=False, cascade="all, delete-orphan")
    step4_data = relationship("TypeBStep4Data", back_populates="session", uselist=False, cascade="all, delete-orphan")
    step5_data = relationship("TypeBStep5Data", back_populates="session", uselist=False, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "session_id": self.session_id,
            "user_id": self.user_id,
            "experiment_id": self.experiment_id,
            "status": self.status.value,
            "current_step": self.current_step,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "session_config": self.session_config
        }


# --- Step 3: 图像描述数据表 ---
class TypeBStep3Data(Base):
    """
    Type B实验 Step 3 数据模型
    存储图像选择和多阶段描述输入
    """
    __tablename__ = 'typeb_step3_data'

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(64), ForeignKey('typeb_experiment_sessions.session_id'), nullable=False, unique=True)
    
    # 步骤状态
    step_status = Column(Enum(TypeBStepStatus), nullable=False, default=TypeBStepStatus.NOT_STARTED)
    
    # 选中的图像信息
    selected_image_path = Column(String(500), nullable=True)
    selected_image_description = Column(Text, nullable=True)
    selected_image_category = Column(String(100), nullable=True)
    is_uploaded_image = Column(Boolean, default=False)  # 是否为用户上传的图片
    
    # 多阶段描述数据
    stage_descriptions = Column(JSON, nullable=True)  # 存储多个阶段的描述数据
    prompt_inputs = Column(JSON, nullable=True)       # 存储提示输入数据
    
    # 生成的图像描述结果
    generated_image_description = Column(Text, nullable=True)
    
    # 时间戳
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    completed_at = Column(DateTime, nullable=True)
    
    # 关联关系
    session = relationship("TypeBExperimentSession", back_populates="step3_data")

    def to_dict(self):
        return {
            "id": self.id,
            "session_id": self.session_id,
            "step_status": self.step_status.value,
            "selected_image_path": self.selected_image_path,
            "selected_image_description": self.selected_image_description,
            "selected_image_category": self.selected_image_category,
            "is_uploaded_image": self.is_uploaded_image,
            "stage_descriptions": self.stage_descriptions,
            "prompt_inputs": self.prompt_inputs,
            "generated_image_description": self.generated_image_description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None
        }


# --- Step 4: 场景图生成数据表 ---
class TypeBStep4Data(Base):
    """
    Type B实验 Step 4 数据模型
    存储场景图生成和3D可视化数据
    """
    __tablename__ = 'typeb_step4_data'

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(64), ForeignKey('typeb_experiment_sessions.session_id'), nullable=False, unique=True)
    
    # 步骤状态
    step_status = Column(Enum(TypeBStepStatus), nullable=False, default=TypeBStepStatus.NOT_STARTED)
    
    # 生成结果数据
    generation_results = Column(JSON, nullable=True)     # 生成结果列表
    scene_graph_data = Column(JSON, nullable=True)       # 2D场景图数据
    scene_json_url = Column(String(500), nullable=True)  # 场景图JSON文件URL
    
    # 3D场景图数据
    final_3d_scene_graph = Column(JSON, nullable=True)   # 最终的3D场景图数据
    view_mode = Column(String(20), default='2d')         # 视图模式: '2d' 或 '3d'
    
    # 会话和缓存信息
    cached_session_id = Column(String(100), nullable=True)  # 外部API会话ID
    
    # AI生成相关元数据
    generation_metadata = Column(JSON, nullable=True)    # 生成过程的元数据
    
    # 时间戳
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    completed_at = Column(DateTime, nullable=True)
    
    # 关联关系
    session = relationship("TypeBExperimentSession", back_populates="step4_data")

    def to_dict(self):
        return {
            "id": self.id,
            "session_id": self.session_id,
            "step_status": self.step_status.value,
            "generation_results": self.generation_results,
            "scene_graph_data": self.scene_graph_data,
            "scene_json_url": self.scene_json_url,
            "final_3d_scene_graph": self.final_3d_scene_graph,
            "view_mode": self.view_mode,
            "cached_session_id": self.cached_session_id,
            "generation_metadata": self.generation_metadata,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None
        }


# --- Step 5: 执行评估数据表 ---
class TypeBStep5Data(Base):
    """
    Type B实验 Step 5 数据模型
    存储执行计划和评估结果
    """
    __tablename__ = 'typeb_step5_data'

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(64), ForeignKey('typeb_experiment_sessions.session_id'), nullable=False, unique=True)
    
    # 步骤状态
    step_status = Column(Enum(TypeBStepStatus), nullable=False, default=TypeBStepStatus.NOT_STARTED)
    
    # 执行计划数据
    plan_list = Column(JSON, nullable=True)              # 计划列表
    execution_steps = Column(JSON, nullable=True)        # 执行步骤详情
    
    # 评估结果数据
    evaluation_result = Column(JSON, nullable=True)      # 评估结果
    generated_scene_graph = Column(JSON, nullable=True)  # 生成的场景图（用于评估）
    standard_scene_graph = Column(JSON, nullable=True)   # 标准场景图（参考答案）
    
    # 评估分数和指标
    similarity_score = Column(Float, nullable=True)      # 相似度分数
    coverage_score = Column(Float, nullable=True)        # 覆盖度分数
    accuracy_score = Column(Float, nullable=True)        # 准确度分数
    final_score = Column(Float, nullable=True)           # 最终综合分数
    
    # 详细评估指标
    evaluation_metrics = Column(JSON, nullable=True)     # 详细评估指标数据
    
    # 时间戳
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    completed_at = Column(DateTime, nullable=True)
    
    # 关联关系
    session = relationship("TypeBExperimentSession", back_populates="step5_data")

    def to_dict(self):
        return {
            "id": self.id,
            "session_id": self.session_id,
            "step_status": self.step_status.value,
            "plan_list": self.plan_list,
            "execution_steps": self.execution_steps,
            "evaluation_result": self.evaluation_result,
            "generated_scene_graph": self.generated_scene_graph,
            "standard_scene_graph": self.standard_scene_graph,
            "similarity_score": self.similarity_score,
            "coverage_score": self.coverage_score,
            "accuracy_score": self.accuracy_score,
            "final_score": self.final_score,
            "evaluation_metrics": self.evaluation_metrics,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None
        }


# --- 实验文件存储表 ---
class TypeBExperimentFile(Base):
    """
    Type B实验文件存储模型
    存储实验过程中生成或上传的文件信息
    """
    __tablename__ = 'typeb_experiment_files'

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(64), ForeignKey('typeb_experiment_sessions.session_id'), nullable=False)
    
    # 文件信息
    file_type = Column(String(50), nullable=False)       # 文件类型: 'image', 'json', 'graph', 'result'
    file_name = Column(String(255), nullable=False)      # 文件名
    file_path = Column(String(500), nullable=False)      # 文件存储路径
    file_size = Column(Integer, nullable=True)           # 文件大小（字节）
    file_format = Column(String(20), nullable=True)      # 文件格式
    
    # 文件用途和关联信息
    step_number = Column(Integer, nullable=True)         # 关联的步骤号
    file_purpose = Column(String(100), nullable=True)    # 文件用途描述
    
    # 文件元数据
    file_metadata = Column(JSON, nullable=True)          # 文件元数据
    
    # 时间戳
    created_at = Column(DateTime, default=func.now())
    
    # 关联关系
    session = relationship("TypeBExperimentSession")

    def to_dict(self):
        return {
            "id": self.id,
            "session_id": self.session_id,
            "file_type": self.file_type,
            "file_name": self.file_name,
            "file_path": self.file_path,
            "file_size": self.file_size,
            "file_format": self.file_format,
            "step_number": self.step_number,
            "file_purpose": self.file_purpose,
            "file_metadata": self.file_metadata,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }

