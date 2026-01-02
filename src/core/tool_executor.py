"""
工具执行器
负责管理和执行智能体的工具
"""
from typing import Dict, Any, Callable, Optional, Union

from ..tools.base import BaseTool


class ToolExecutor:
    """
    工具执行器，负责管理和执行工具
    支持两种注册方式：
    1. 直接注册函数（兼容旧接口）
    2. 注册BaseTool实例（推荐方式）
    """
    
    def __init__(self):
        """初始化工具执行器"""
        self.tools: Dict[str, Dict[str, Any]] = {}
    
    def register_tool(
        self, 
        name: Optional[str] = None,
        description: Optional[str] = None, 
        func: Optional[Callable] = None,
        tool: Optional[BaseTool] = None
    ):
        """
        向工具箱中注册一个新工具
        
        支持两种方式：
        1. 注册BaseTool实例（推荐）: register_tool(tool=my_tool)
        2. 注册函数（兼容旧接口）: register_tool(name="Tool", description="...", func=my_func)
        
        Args:
            name: 工具名称（仅用于函数注册方式）
            description: 工具描述（仅用于函数注册方式）
            func: 工具执行函数（仅用于函数注册方式）
            tool: BaseTool实例（推荐方式）
        """
        if tool is not None:
            # 方式1: 注册BaseTool实例
            tool_name = tool.name
            tool_description = tool.description
            
            if tool_name in self.tools:
                print(f"⚠️ 警告: 工具 '{tool_name}' 已存在，将被覆盖。")
            
            self.tools[tool_name] = {
                "description": tool_description,
                "func": tool,  # BaseTool是可调用的
                "tool": tool  # 保存工具实例引用
            }
            print(f"✅ 工具 '{tool_name}' 已注册。")
        
        elif name and description and func:
            # 方式2: 注册函数（兼容旧接口）
            if name in self.tools:
                print(f"⚠️ 警告: 工具 '{name}' 已存在，将被覆盖。")
            
            self.tools[name] = {
                "description": description,
                "func": func
            }
            print(f"✅ 工具 '{name}' 已注册。")
        
        else:
            raise ValueError("必须提供tool参数，或同时提供name、description和func参数")
    
    def register_tools(self, tools: list[BaseTool]):
        """
        批量注册工具
        
        Args:
            tools: BaseTool实例列表
        """
        for tool in tools:
            self.register_tool(tool=tool)
    
    def get_tool(self, name: str) -> Optional[Union[Callable, BaseTool]]:
        """
        根据名称获取一个工具
        
        Args:
            name: 工具名称
        
        Returns:
            工具函数或BaseTool实例，如果不存在则返回None
        """
        tool_info = self.tools.get(name)
        if tool_info:
            return tool_info.get("tool") or tool_info.get("func")
        return None
    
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
        tool = self.get_tool(name)
        if not tool:
            return f"错误: 未找到名为 '{name}' 的工具。"
        
        try:
            # 如果是BaseTool实例，调用execute方法
            if isinstance(tool, BaseTool):
                result = tool.execute(*args, **kwargs)
                # 为了兼容，返回数据部分
                if result.success:
                    return result.data
                else:
                    return f"错误: {result.error}"
            else:
                # 如果是函数，直接调用
                return tool(*args, **kwargs)
        except Exception as e:
            return f"工具执行错误: {str(e)}"

