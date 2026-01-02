"""
工具抽象基类
定义所有工具的统一接口
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from dataclasses import dataclass


@dataclass
class ToolResult:
    """
    工具执行结果
    """
    success: bool
    data: Any = None
    error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    
    def __str__(self) -> str:
        if self.success:
            return f"成功: {str(self.data)[:100]}"
        else:
            return f"失败: {self.error}"


class BaseTool(ABC):
    """
    工具抽象基类
    所有工具都应该继承此类并实现抽象方法
    """
    
    def __init__(self, name: str, description: str):
        """
        初始化工具
        
        Args:
            name: 工具名称
            description: 工具描述
        """
        self.name = name
        self.description = description
    
    @abstractmethod
    def execute(self, *args, **kwargs) -> ToolResult:
        """
        执行工具
        
        Args:
            *args: 位置参数
            **kwargs: 关键字参数
        
        Returns:
            ToolResult: 工具执行结果
        """
        pass
    
    def validate_input(self, *args, **kwargs) -> tuple[bool, Optional[str]]:
        """
        验证输入参数
        
        Args:
            *args: 位置参数
            **kwargs: 关键字参数
        
        Returns:
            (is_valid, error_message) 元组
        """
        return True, None
    
    def get_info(self) -> Dict[str, str]:
        """
        获取工具信息
        
        Returns:
            包含工具名称和描述的字典
        """
        return {
            "name": self.name,
            "description": self.description
        }
    
    def __call__(self, *args, **kwargs) -> Any:
        """
        使工具可调用
        
        Args:
            *args: 位置参数
            **kwargs: 关键字参数
        
        Returns:
            工具执行结果的数据部分（为了兼容ToolExecutor）
        """
        result = self.execute(*args, **kwargs)
        if result.success:
            return result.data
        else:
            return f"错误: {result.error}"

