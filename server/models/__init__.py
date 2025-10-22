from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

# 导入所有模型以确保它们被注册到Base.metadata
from .user_model import User, OperationLog
from .experiment_model import Course, Experiment, ExperimentStep, Review, ExperimentRecord
from .kb_models import KnowledgeDatabase, KnowledgeFile, KnowledgeNode
from .thread_model import Thread
from .experiment_typeb_model import (
    TypeBExperimentSession, TypeBStep3Data, TypeBStep4Data, 
    TypeBStep5Data, TypeBExperimentFile
)