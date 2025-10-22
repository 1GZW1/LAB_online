"""
用户实验数据隔离工具模块
为每个用户创建独立的实验数据存储空间
"""

import os
import shutil
from pathlib import Path
from typing import Optional
from datetime import datetime


class UserExperimentStorage:
    """用户实验数据存储管理器"""
    
    def __init__(self, base_output_dir: str):
        """
        初始化用户实验存储管理器
        
        Args:
            base_output_dir: 基础输出目录路径
        """
        self.base_output_dir = Path(base_output_dir)
        self.base_output_dir.mkdir(parents=True, exist_ok=True)
    
    def get_user_dir(self, user_id: int | str) -> Path:
        """
        获取用户专属的实验数据目录
        
        Args:
            user_id: 用户ID
            
        Returns:
            用户数据目录路径
        """
        user_dir = self.base_output_dir / f"user_{user_id}"
        user_dir.mkdir(parents=True, exist_ok=True)
        return user_dir
    
    def get_session_dir(self, user_id: int | str, session_id: str) -> Path:
        """
        获取用户特定会话的数据目录
        
        Args:
            user_id: 用户ID
            session_id: 会话ID
            
        Returns:
            会话数据目录路径
        """
        user_dir = self.get_user_dir(user_id)
        session_dir = user_dir / session_id
        session_dir.mkdir(parents=True, exist_ok=True)
        return session_dir
    
    def get_user_file_path(self, user_id: int | str, filename: str) -> Path:
        """
        获取用户文件的完整路径
        
        Args:
            user_id: 用户ID
            filename: 文件名
            
        Returns:
            文件完整路径
        """
        user_dir = self.get_user_dir(user_id)
        return user_dir / filename
    
    def get_session_file_path(self, user_id: int | str, session_id: str, filename: str) -> Path:
        """
        获取会话文件的完整路径
        
        Args:
            user_id: 用户ID
            session_id: 会话ID
            filename: 文件名
            
        Returns:
            文件完整路径
        """
        session_dir = self.get_session_dir(user_id, session_id)
        return session_dir / filename
    
    def list_user_sessions(self, user_id: int | str) -> list[str]:
        """
        列出用户的所有会话
        
        Args:
            user_id: 用户ID
            
        Returns:
            会话ID列表
        """
        user_dir = self.get_user_dir(user_id)
        if not user_dir.exists():
            return []
        
        sessions = []
        for item in user_dir.iterdir():
            if item.is_dir():
                sessions.append(item.name)
        
        return sorted(sessions, reverse=True)  # 最新的会话在前
    
    def cleanup_old_sessions(self, user_id: int | str, keep_recent: int = 10):
        """
        清理用户的旧会话数据，只保留最近的N个会话
        
        Args:
            user_id: 用户ID
            keep_recent: 保留最近的会话数量
        """
        sessions = self.list_user_sessions(user_id)
        if len(sessions) <= keep_recent:
            return
        
        user_dir = self.get_user_dir(user_id)
        sessions_to_delete = sessions[keep_recent:]
        
        for session_id in sessions_to_delete:
            session_dir = user_dir / session_id
            if session_dir.exists():
                shutil.rmtree(session_dir)
                print(f"[UserStorage] 已清理用户 {user_id} 的旧会话: {session_id}")
    
    def get_user_storage_size(self, user_id: int | str) -> int:
        """
        计算用户数据占用的存储空间（字节）
        
        Args:
            user_id: 用户ID
            
        Returns:
            存储空间大小（字节）
        """
        user_dir = self.get_user_dir(user_id)
        if not user_dir.exists():
            return 0
        
        total_size = 0
        for dirpath, dirnames, filenames in os.walk(user_dir):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                total_size += os.path.getsize(filepath)
        
        return total_size
    
    def delete_user_data(self, user_id: int | str):
        """
        删除用户的所有实验数据
        
        Args:
            user_id: 用户ID
        """
        user_dir = self.get_user_dir(user_id)
        if user_dir.exists():
            shutil.rmtree(user_dir)
            print(f"[UserStorage] 已删除用户 {user_id} 的所有数据")


class ExperimentSessionManager:
    """实验会话管理器"""
    
    def __init__(self, storage: UserExperimentStorage):
        """
        初始化会话管理器
        
        Args:
            storage: 用户实验存储管理器
        """
        self.storage = storage
    
    def extract_user_id_from_session(self, session_id: str) -> Optional[str]:
        """
        从会话ID中提取用户ID
        
        会话ID格式: {user_id}_{timestamp}_{random}
        
        Args:
            session_id: 会话ID
            
        Returns:
            用户ID，如果格式不正确则返回None
        """
        try:
            parts = session_id.split('_')
            if len(parts) >= 3:
                return parts[0]
            return None
        except Exception:
            return None
    
    def validate_session_id(self, session_id: str, user_id: int | str) -> bool:
        """
        验证会话ID是否属于指定用户
        
        Args:
            session_id: 会话ID
            user_id: 用户ID
            
        Returns:
            是否有效
        """
        extracted_user_id = self.extract_user_id_from_session(session_id)
        return extracted_user_id == str(user_id)
    
    def create_session_metadata(self, user_id: int | str, session_id: str) -> dict:
        """
        创建会话元数据
        
        Args:
            user_id: 用户ID
            session_id: 会话ID
            
        Returns:
            会话元数据字典
        """
        return {
            "user_id": str(user_id),
            "session_id": session_id,
            "created_at": datetime.utcnow().isoformat(),
            "status": "active"
        }
    
    def get_session_info(self, user_id: int | str, session_id: str) -> Optional[dict]:
        """
        获取会话信息
        
        Args:
            user_id: 用户ID
            session_id: 会话ID
            
        Returns:
            会话信息字典
        """
        session_dir = self.storage.get_session_dir(user_id, session_id)
        if not session_dir.exists():
            return None
        
        # 统计会话文件
        files = list(session_dir.glob("*"))
        
        return {
            "user_id": str(user_id),
            "session_id": session_id,
            "session_dir": str(session_dir),
            "file_count": len(files),
            "created_at": datetime.fromtimestamp(session_dir.stat().st_ctime).isoformat()
        }


# 创建全局实例（可以在应用启动时配置）
_global_storage: Optional[UserExperimentStorage] = None
_global_session_manager: Optional[ExperimentSessionManager] = None


def init_user_experiment_storage(base_output_dir: str):
    """
    初始化全局用户实验存储管理器
    
    Args:
        base_output_dir: 基础输出目录
    """
    global _global_storage, _global_session_manager
    _global_storage = UserExperimentStorage(base_output_dir)
    _global_session_manager = ExperimentSessionManager(_global_storage)
    print(f"[UserExperimentUtils] 用户实验存储已初始化: {base_output_dir}")


def get_user_storage() -> UserExperimentStorage:
    """获取全局用户存储管理器"""
    if _global_storage is None:
        raise RuntimeError("用户实验存储未初始化，请先调用 init_user_experiment_storage()")
    return _global_storage


def get_session_manager() -> ExperimentSessionManager:
    """获取全局会话管理器"""
    if _global_session_manager is None:
        raise RuntimeError("会话管理器未初始化，请先调用 init_user_experiment_storage()")
    return _global_session_manager


# 便捷函数
def get_user_file_path(user_id: int | str, filename: str) -> Path:
    """获取用户文件路径的便捷函数"""
    return get_user_storage().get_user_file_path(user_id, filename)


def get_session_file_path(user_id: int | str, session_id: str, filename: str) -> Path:
    """获取会话文件路径的便捷函数"""
    return get_user_storage().get_session_file_path(user_id, session_id, filename)


def validate_user_session(session_id: str, user_id: int | str) -> bool:
    """验证会话ID是否属于用户的便捷函数"""
    return get_session_manager().validate_session_id(session_id, user_id)

