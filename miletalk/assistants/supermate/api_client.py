# miletalk/assistants/supermate/api_client.py
"""
SuperMate API 客户端

负责与 SuperMate 评估 API 服务器的 HTTP 通信。
"""
from __future__ import annotations
from typing import Dict, Any, Optional
from datetime import datetime
import requests
import logging

logger = logging.getLogger(__name__)


class SuperMateAPIClient:
    """
    SuperMate API 客户端
    
    负责与 SuperMate 评估 API 服务器的 HTTP 通信。
    
    API 端点:
    - POST /chat: 发送消息并获取响应
    - POST /reset: 重置用户数据（记忆、向量、对话历史等）
    - GET /health: 健康检查
    """
    
    def __init__(
        self,
        api_endpoint: str = "http://localhost:8080",
        timeout: float = 60.0,
    ):
        """
        初始化 API 客户端
        
        Args:
            api_endpoint: SuperMate API 端点
            timeout: 请求超时时间（秒）
        """
        self.api_endpoint = api_endpoint.rstrip("/")
        self.timeout = timeout
        
        # HTTP Session（复用连接）
        self._session = requests.Session()
        self._session.headers.update({"Content-Type": "application/json"})
    
    def health_check(self) -> bool:
        """
        检查服务是否可用
        
        Returns:
            服务是否可用
        """
        try:
            resp = self._session.get(
                f"{self.api_endpoint}/health",
                timeout=5
            )
            return resp.status_code == 200 and resp.json().get("status") == "ok"
        except Exception as e:
            logger.warning(f"Health check failed: {e}")
            return False
    
    def chat(
        self,
        message: str,
        face_id: str = "eval_user",
        seat: str = "driver",
        current_time: Optional[datetime] = None,
        timeout: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        发送消息并获取响应
        
        Args:
            message: 用户消息
            face_id: 用户标识
            seat: 座位位置 (driver/copilot/backleft/backright)
            current_time: 模拟的当前时间（用于评估场景）
            timeout: 请求超时时间（覆盖默认值）
        
        Returns:
            API 响应字典
            {
                "success": true,
                "response": "好的，已将空调温度调高2度",
                "tts_responses": ["好的，已将空调温度调高2度"],
                "function_calls": [...],
                "function_calls_summary": [...],
                "event_id": "xxx",
                "processing_time_ms": 1234.56
            }
        """
        try:
            # 构建请求体
            payload = {
                "message": message,
                "face_id": face_id,
                "seat": seat,
            }
            
            # 添加模拟时间（如果提供）
            if current_time:
                payload["current_time"] = current_time.isoformat()
                logger.info(f"⏰ [API Client] Using injected time: {current_time.isoformat()}")
            
            resp = self._session.post(
                f"{self.api_endpoint}/chat",
                json=payload,
                timeout=timeout or self.timeout
            )
            
            return resp.json()
            
        except requests.Timeout:
            logger.error(f"Request timeout after {timeout or self.timeout}s")
            return {"success": False, "error": "请求超时"}
        except requests.RequestException as e:
            logger.error(f"Request failed: {e}")
            return {"success": False, "error": str(e)}
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return {"success": False, "error": str(e)}
    
    def send_face_id(self, face_id: str, seat: str = "driver") -> bool:
        """
        发送 face_id（模拟用户上车/注册）
        
        Args:
            face_id: 用户标识
            seat: 座位位置
        """
        try:
            self._session.post(
                f"{self.api_endpoint}/face_id",
                json={
                    "face_id": face_id,
                    "seat": seat,
                },
                timeout=5
            )
            return True
        except Exception as e:
            logger.error(f"Failed to send face_id: {e}")
            return False
    
    def send_empty_face_id(self, seat: str = "driver") -> bool:
        """
        发送空 face_id（模拟用户下车）
        
        用于重置会话，清空对话历史。
        
        Args:
            seat: 座位位置
            
        Returns:
            是否成功
        """
        return self.send_face_id("", seat)
    
    def reset_user_data(self, target: str = "all") -> Dict[str, Any]:
        """
        重置用户数据（清理记忆、向量、对话历史等）
        
        在每次评估前调用，确保干净的测试环境。
        
        Args:
            target: 清理目标
                - "all": 清理所有数据（记忆 + 数据库 + 对话历史，随后重新导入默认偏好）
                - "all_fresh": 清理所有数据（记忆 + 数据库 + 对话历史，不重新导入偏好）
                - "qdrant": 仅清理 Qdrant 向量记忆
                - "sqlite": 仅清理 SQLite 数据库（用户档案等）
                - "conversation": 仅清理对话历史
        
        Returns:
            API 响应字典
            {
                "success": true,
                "message": "已发送重置命令: clear:all",
                "target": "all"
            }
        """
        try:
            resp = self._session.post(
                f"{self.api_endpoint}/reset",
                json={"target": target},
                timeout=30  # 重置可能需要较长时间
            )
            result = resp.json()
            
            if result.get("success"):
                logger.info(f"🧹 [API Client] Reset successful: {target}")
            else:
                logger.warning(f"⚠️ [API Client] Reset failed: {result.get('error')}")
            
            return result
            
        except requests.Timeout:
            logger.error("Reset request timeout")
            return {"success": False, "error": "重置请求超时"}
        except requests.RequestException as e:
            logger.error(f"Reset request failed: {e}")
            return {"success": False, "error": str(e)}
        except Exception as e:
            logger.error(f"Unexpected error during reset: {e}")
            return {"success": False, "error": str(e)}
    
    def close(self) -> None:
        """关闭连接"""
        self._session.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
