"""
用户档案管理模块

提供 UserProfile 的文件持久化功能，支持保存、加载和运行时文件管理。

使用方式：
    from miletalk.core.user_profile_manager import UserProfileFileManager
    
    manager = UserProfileFileManager()
    
    # 保存档案
    manager.save(user_profile)
    
    # 加载档案
    profile = manager.load()
    
    # 检查是否存在
    if manager.exists():
        profile = manager.load()
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Optional

from miletalk.core.models import UserProfile


logger = logging.getLogger(__name__)


class UserProfileFileManager:
    """
    用户档案文件管理器
    
    负责 UserProfile 的持久化存储，支持自定义路径或使用默认运行时路径。
    
    Attributes:
        runtime_dir: 运行时数据目录
        default_filename: 默认文件名
    """
    
    DEFAULT_RUNTIME_DIR = "data/runtime"
    DEFAULT_FILENAME = "user_profile.json"
    
    def __init__(self, base_path: Optional[Path] = None):
        """
        初始化文件管理器
        
        Args:
            base_path: 基础路径，默认为项目根目录
        """
        if base_path is None:
            # 默认使用项目根目录（miletalk 的父目录的父目录）
            base_path = Path(__file__).parent.parent.parent
        
        self.base_path = base_path
        self.runtime_dir = base_path / self.DEFAULT_RUNTIME_DIR
        self._ensure_runtime_dir()
    
    def _ensure_runtime_dir(self) -> None:
        """确保运行时目录存在"""
        self.runtime_dir.mkdir(parents=True, exist_ok=True)
    
    def get_default_path(self) -> Path:
        """
        获取默认运行时文件路径
        
        Returns:
            默认的 user_profile.json 文件路径
        """
        return self.runtime_dir / self.DEFAULT_FILENAME
    
    def save(
        self, 
        profile: UserProfile, 
        path: Optional[Path] = None,
        indent: int = 2,
    ) -> Path:
        """
        保存用户档案到 JSON 文件
        
        Args:
            profile: UserProfile 实例
            path: 保存路径，默认使用运行时路径
            indent: JSON 缩进空格数
            
        Returns:
            保存的文件路径
        """
        if path is None:
            path = self.get_default_path()
        
        # 确保目录存在
        path.parent.mkdir(parents=True, exist_ok=True)
        
        # 序列化并保存
        profile_data = profile.model_dump(mode="json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(profile_data, f, ensure_ascii=False, indent=indent)
        
        logger.info(f"用户档案已保存: {path}")
        return path
    
    def load(self, path: Optional[Path] = None) -> Optional[UserProfile]:
        """
        从 JSON 文件加载用户档案
        
        Args:
            path: 文件路径，默认使用运行时路径
            
        Returns:
            UserProfile 实例，如果文件不存在或解析失败则返回 None
        """
        if path is None:
            path = self.get_default_path()
        
        if not path.exists():
            logger.warning(f"用户档案文件不存在: {path}")
            return None
        
        try:
            with open(path, "r", encoding="utf-8") as f:
                profile_data = json.load(f)
            
            profile = UserProfile.model_validate(profile_data)
            logger.info(f"用户档案已加载: {path}")
            return profile
            
        except json.JSONDecodeError as e:
            logger.error(f"用户档案 JSON 解析失败: {e}")
            return None
        except Exception as e:
            logger.error(f"用户档案加载失败: {e}")
            return None
    
    def exists(self, path: Optional[Path] = None) -> bool:
        """
        检查用户档案文件是否存在
        
        Args:
            path: 文件路径，默认使用运行时路径
            
        Returns:
            文件是否存在
        """
        if path is None:
            path = self.get_default_path()
        return path.exists()
    
    def delete(self, path: Optional[Path] = None) -> bool:
        """
        删除用户档案文件
        
        Args:
            path: 文件路径，默认使用运行时路径
            
        Returns:
            是否成功删除
        """
        if path is None:
            path = self.get_default_path()
        
        if path.exists():
            path.unlink()
            logger.info(f"用户档案已删除: {path}")
            return True
        return False


# 全局单例
_profile_manager: Optional[UserProfileFileManager] = None


def get_profile_manager() -> UserProfileFileManager:
    """
    获取用户档案管理器单例
    
    Returns:
        UserProfileFileManager 实例
    """
    global _profile_manager
    if _profile_manager is None:
        _profile_manager = UserProfileFileManager()
    return _profile_manager
