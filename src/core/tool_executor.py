"""
工具执行器
负责管理和执行智能体的工具
"""
from typing import Dict, Any, Callable, Optional


class ToolExecutor:
    """
    工具执行器，负责管理和执行工具
    """
    
    def __init__(self):
        """初始化工具执行器"""
        self.tools: Dict[str, Dict[str, Any]] = {}
    
    def register_tool(
        self, 
        name: str, 
        description: str, 
        func: Callable
    ):
        """
        向工具箱中注册一个新工具
        
        Args:
            name: 工具名称
            description: 工具描述
            func: 工具执行函数
        """
        if name in self.tools:
            print(f"警告: 工具 '{name}' 已存在，将被覆盖。")
        
        self.tools[name] = {
            "description": description,
            "func": func
        }
        print(f"✅ 工具 '{name}' 已注册。")
    
    def get_tool(self, name: str) -> Optional[Callable]:
        """
        根据名称获取一个工具的执行函数
        
        Args:
            name: 工具名称
        
        Returns:
            工具函数，如果不存在则返回None
        """
        return self.tools.get(name, {}).get("func")
    
    def get_available_tools(self) -> str:
        """
        获取所有可用工具的格式化描述字符串
        
        Returns:
            工具描述字符串
        """
        return "\n".join([
            f"- {name}: {info['description']}" 
            for name, info in self.tools.items()
        ])
    
    def execute_tool(self, name: str, *args, **kwargs) -> Any:
        """
        执行指定的工具
        
        Args:
            name: 工具名称
            *args: 位置参数
            **kwargs: 关键字参数
        
        Returns:
            工具执行结果
        """
        tool_func = self.get_tool(name)
        if not tool_func:
            return f"错误: 未找到名为 '{name}' 的工具。"
        
        try:
            return tool_func(*args, **kwargs)
        except Exception as e:
            return f"工具执行错误: {str(e)}"

