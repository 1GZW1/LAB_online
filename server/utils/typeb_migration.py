# server/utils/typeb_migration.py

"""
Type B 实验数据库迁移工具
用于创建和更新 Type B 实验相关的数据库表
"""

import os
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

# 添加项目根目录到路径
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from src import config
from server.models import Base
from server.models.experiment_typeb_model import (
    TypeBExperimentSession, TypeBStep3Data, TypeBStep4Data, 
    TypeBStep5Data, TypeBExperimentFile
)
from src.utils.logging_config import logger


def create_typeb_tables():
    """创建 Type B 实验表"""
    try:
        # 获取数据库路径
        db_path = os.path.join(config.save_dir, "data", "server.db")
        
        # 确保数据库目录存在
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # 创建数据库引擎
        engine = create_engine(f"sqlite:///{db_path}")
        
        # 创建所有表
        Base.metadata.create_all(engine)
        
        logger.info("Type B 实验表创建成功")
        print("✅ Type B 实验表创建成功")
        
        return True
        
    except Exception as e:
        logger.error(f"创建 Type B 实验表失败: {e}")
        print(f"❌ 创建 Type B 实验表失败: {e}")
        return False


def check_typeb_tables():
    """检查 Type B 实验表是否存在"""
    try:
        # 获取数据库路径
        db_path = os.path.join(config.save_dir, "data", "server.db")
        
        if not os.path.exists(db_path):
            print("❌ 数据库文件不存在")
            return False
        
        # 创建数据库引擎
        engine = create_engine(f"sqlite:///{db_path}")
        
        # 检查表是否存在
        table_names = [
            'typeb_experiment_sessions',
            'typeb_step3_data',
            'typeb_step4_data',
            'typeb_step5_data',
            'typeb_experiment_files'
        ]
        
        with engine.connect() as conn:
            existing_tables = []
            missing_tables = []
            
            for table_name in table_names:
                result = conn.execute(text(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name=:table_name"
                ), {"table_name": table_name})
                
                if result.fetchone():
                    existing_tables.append(table_name)
                else:
                    missing_tables.append(table_name)
            
            print(f"✅ 已存在的表: {existing_tables}")
            if missing_tables:
                print(f"❌ 缺失的表: {missing_tables}")
                return False
            else:
                print("✅ 所有 Type B 实验表都已存在")
                return True
                
    except Exception as e:
        logger.error(f"检查 Type B 实验表失败: {e}")
        print(f"❌ 检查 Type B 实验表失败: {e}")
        return False


def migrate_typeb_data():
    """迁移现有数据到 Type B 实验表（如果需要）"""
    try:
        # 这里可以添加数据迁移逻辑
        # 例如：从旧的实验记录表迁移 Type B 的数据
        logger.info("Type B 数据迁移完成（当前无需迁移）")
        print("✅ Type B 数据迁移完成")
        return True
        
    except Exception as e:
        logger.error(f"Type B 数据迁移失败: {e}")
        print(f"❌ Type B 数据迁移失败: {e}")
        return False


def show_table_schema():
    """显示 Type B 实验表结构"""
    try:
        # 获取数据库路径
        db_path = os.path.join(config.save_dir, "data", "server.db")
        
        if not os.path.exists(db_path):
            print("❌ 数据库文件不存在")
            return False
        
        # 创建数据库引擎
        engine = create_engine(f"sqlite:///{db_path}")
        
        table_names = [
            'typeb_experiment_sessions',
            'typeb_step3_data',
            'typeb_step4_data',
            'typeb_step5_data',
            'typeb_experiment_files'
        ]
        
        with engine.connect() as conn:
            for table_name in table_names:
                print(f"\n📋 表结构: {table_name}")
                print("-" * 50)
                
                # 获取表结构
                result = conn.execute(text(f"PRAGMA table_info({table_name})"))
                columns = result.fetchall()
                
                if columns:
                    for col in columns:
                        col_info = f"  {col[1]} ({col[2]})"
                        if col[3]:  # NOT NULL
                            col_info += " NOT NULL"
                        if col[5]:  # PRIMARY KEY
                            col_info += " PRIMARY KEY"
                        print(col_info)
                else:
                    print(f"  表 {table_name} 不存在或无列信息")
        
        return True
        
    except Exception as e:
        logger.error(f"显示表结构失败: {e}")
        print(f"❌ 显示表结构失败: {e}")
        return False


def cleanup_typeb_data():
    """清理 Type B 实验数据（谨慎使用）"""
    try:
        # 获取数据库路径
        db_path = os.path.join(config.save_dir, "data", "server.db")
        
        if not os.path.exists(db_path):
            print("❌ 数据库文件不存在")
            return False
        
        # 确认操作
        confirm = input("⚠️  确定要清理所有 Type B 实验数据吗？(输入 'YES' 确认): ")
        if confirm != 'YES':
            print("❌ 操作已取消")
            return False
        
        # 创建数据库引擎
        engine = create_engine(f"sqlite:///{db_path}")
        
        table_names = [
            'typeb_experiment_files',    # 先删除子表
            'typeb_step5_data',
            'typeb_step4_data', 
            'typeb_step3_data',
            'typeb_experiment_sessions'  # 最后删除主表
        ]
        
        with engine.connect() as conn:
            for table_name in table_names:
                try:
                    conn.execute(text(f"DELETE FROM {table_name}"))
                    conn.commit()
                    print(f"✅ 清理表 {table_name} 成功")
                except SQLAlchemyError as e:
                    print(f"⚠️  清理表 {table_name} 失败或表不存在: {e}")
        
        logger.info("Type B 实验数据清理完成")
        print("✅ Type B 实验数据清理完成")
        return True
        
    except Exception as e:
        logger.error(f"Type B 数据清理失败: {e}")
        print(f"❌ Type B 数据清理失败: {e}")
        return False


def main():
    """主函数，提供命令行界面"""
    if len(sys.argv) < 2:
        print("Type B 实验数据库迁移工具")
        print("用法:")
        print("  python typeb_migration.py create    - 创建 Type B 实验表")
        print("  python typeb_migration.py check     - 检查 Type B 实验表")
        print("  python typeb_migration.py migrate   - 迁移数据")
        print("  python typeb_migration.py schema    - 显示表结构")
        print("  python typeb_migration.py cleanup   - 清理数据（谨慎使用）")
        return
    
    command = sys.argv[1].lower()
    
    if command == 'create':
        create_typeb_tables()
    elif command == 'check':
        check_typeb_tables()
    elif command == 'migrate':
        migrate_typeb_data()
    elif command == 'schema':
        show_table_schema()
    elif command == 'cleanup':
        cleanup_typeb_data()
    else:
        print(f"❌ 未知命令: {command}")


if __name__ == '__main__':
    main()

