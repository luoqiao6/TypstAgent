"""
ToolExecutor单元测试
"""
import pytest
from src.core.tool_executor import ToolExecutor
from src.tools.base import BaseTool, ToolResult


class MockTool(BaseTool):
    """测试用的Mock工具"""
    
    def __init__(self, name="MockTool", should_succeed=True):
        super().__init__(name, f"Mock tool: {name}")
        self.should_succeed = should_succeed
        self.call_count = 0
    
    def execute(self, *args, **kwargs) -> ToolResult:
        self.call_count += 1
        if self.should_succeed:
            return ToolResult(
                success=True,
                data=f"Mock result for {self.name}",
                metadata={'args': args, 'kwargs': kwargs}
            )
        else:
            return ToolResult(
                success=False,
                error="Mock error"
            )


class TestToolExecutor:
    """ToolExecutor测试类"""
    
    def test_init(self):
        """测试初始化"""
        executor = ToolExecutor()
        assert executor.tools == {}
    
    def test_register_tool_with_base_tool(self):
        """测试注册BaseTool实例"""
        executor = ToolExecutor()
        tool = MockTool("TestTool")
        
        executor.register_tool(tool=tool)
        
        assert "TestTool" in executor.tools
        assert executor.tools["TestTool"]["description"] == "Mock tool: TestTool"
        assert executor.tools["TestTool"]["tool"] == tool
    
    def test_register_tool_with_function(self):
        """测试注册函数（兼容旧接口）"""
        executor = ToolExecutor()
        
        def test_func(x):
            return x * 2
        
        executor.register_tool(
            name="TestFunc",
            description="Test function",
            func=test_func
        )
        
        assert "TestFunc" in executor.tools
        assert executor.tools["TestFunc"]["func"] == test_func
    
    def test_register_tool_duplicate(self, capsys):
        """测试重复注册工具"""
        executor = ToolExecutor()
        tool1 = MockTool("TestTool")
        tool2 = MockTool("TestTool")
        
        executor.register_tool(tool=tool1)
        executor.register_tool(tool=tool2)
        
        # 应该覆盖原工具
        assert executor.tools["TestTool"]["tool"] == tool2
        captured = capsys.readouterr()
        assert "警告" in captured.out or "已存在" in captured.out
    
    def test_register_tools_batch(self):
        """测试批量注册工具"""
        executor = ToolExecutor()
        tools = [MockTool(f"Tool{i}") for i in range(3)]
        
        executor.register_tools(tools)
        
        assert len(executor.tools) == 3
        assert "Tool0" in executor.tools
        assert "Tool1" in executor.tools
        assert "Tool2" in executor.tools
    
    def test_get_tool(self):
        """测试获取工具"""
        executor = ToolExecutor()
        tool = MockTool("TestTool")
        executor.register_tool(tool=tool)
        
        retrieved_tool = executor.get_tool("TestTool")
        assert retrieved_tool == tool
    
    def test_get_tool_not_found(self):
        """测试获取不存在的工具"""
        executor = ToolExecutor()
        tool = executor.get_tool("NonExistent")
        assert tool is None
    
    def test_get_available_tools(self):
        """测试获取可用工具描述"""
        executor = ToolExecutor()
        executor.register_tool(tool=MockTool("Tool1"))
        executor.register_tool(tool=MockTool("Tool2"))
        
        tools_desc = executor.get_available_tools()
        
        assert "Tool1" in tools_desc
        assert "Tool2" in tools_desc
        assert "Mock tool: Tool1" in tools_desc
    
    def test_execute_tool_base_tool(self):
        """测试执行BaseTool"""
        executor = ToolExecutor()
        tool = MockTool("TestTool", should_succeed=True)
        executor.register_tool(tool=tool)
        
        result = executor.execute_tool("TestTool", "arg1", "arg2")
        
        assert result == "Mock result for TestTool"
        assert tool.call_count == 1
    
    def test_execute_tool_function(self):
        """测试执行函数"""
        executor = ToolExecutor()
        
        def test_func(x, y):
            return x + y
        
        executor.register_tool(
            name="Add",
            description="Add function",
            func=test_func
        )
        
        result = executor.execute_tool("Add", 2, 3)
        assert result == 5
    
    def test_execute_tool_not_found(self):
        """测试执行不存在的工具"""
        executor = ToolExecutor()
        result = executor.execute_tool("NonExistent", "arg")
        assert "错误" in result or "未找到" in result
    
    def test_execute_tool_error(self):
        """测试工具执行错误"""
        executor = ToolExecutor()
        
        def error_func():
            raise ValueError("Test error")
        
        executor.register_tool(
            name="ErrorFunc",
            description="Error function",
            func=error_func
        )
        
        result = executor.execute_tool("ErrorFunc")
        assert "错误" in result or "Test error" in result
    
    def test_execute_tool_base_tool_failure(self):
        """测试BaseTool执行失败"""
        executor = ToolExecutor()
        tool = MockTool("FailTool", should_succeed=False)
        executor.register_tool(tool=tool)
        
        result = executor.execute_tool("FailTool")
        assert "错误" in result or "Mock error" in result

