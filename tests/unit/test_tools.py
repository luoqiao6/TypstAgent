"""
工具单元测试
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from src.tools.base import BaseTool, ToolResult
from src.tools.mineru_tools import MinerUTools, MinerUParseTool
from src.tools.typst_tools import TypstTools, TypstValidateTool


class TestBaseTool:
    """BaseTool测试类"""
    
    def test_init(self):
        """测试初始化"""
        class ConcreteTool(BaseTool):
            def execute(self, *args, **kwargs):
                return ToolResult(success=True, data="result")
        
        tool = ConcreteTool("TestTool", "Test description")
        
        assert tool.name == "TestTool"
        assert tool.description == "Test description"
    
    def test_get_info(self):
        """测试获取工具信息"""
        class ConcreteTool(BaseTool):
            def execute(self, *args, **kwargs):
                return ToolResult(success=True, data="result")
        
        tool = ConcreteTool("TestTool", "Test description")
        info = tool.get_info()
        
        assert info['name'] == "TestTool"
        assert info['description'] == "Test description"
    
    def test_validate_input_default(self):
        """测试默认输入验证"""
        class ConcreteTool(BaseTool):
            def execute(self, *args, **kwargs):
                return ToolResult(success=True)
        
        tool = ConcreteTool("TestTool", "Test")
        is_valid, error = tool.validate_input("test")
        
        assert is_valid is True
        assert error is None
    
    def test_call_method(self):
        """测试工具可调用"""
        class ConcreteTool(BaseTool):
            def execute(self, *args, **kwargs):
                return ToolResult(success=True, data="result")
        
        tool = ConcreteTool("TestTool", "Test")
        result = tool("arg1", "arg2")
        
        assert result == "result"
    
    def test_call_method_error(self):
        """测试工具调用错误"""
        class ConcreteTool(BaseTool):
            def execute(self, *args, **kwargs):
                return ToolResult(success=False, error="Test error")
        
        tool = ConcreteTool("TestTool", "Test")
        result = tool("arg")
        
        assert "错误" in result or "Test error" in result


class TestMinerUTools:
    """MinerU工具测试类"""
    
    def test_is_available(self):
        """测试MinerU可用性检查"""
        # 这个测试取决于MinerU是否安装
        available = MinerUTools.is_available()
        assert isinstance(available, bool)
    
    def test_get_all_tools(self):
        """测试获取所有工具"""
        if MinerUTools.is_available():
            tools = MinerUTools()
            all_tools = tools.get_all_tools()
            
            assert isinstance(all_tools, list)
            assert len(all_tools) > 0
            assert all(isinstance(tool, BaseTool) for tool in all_tools)
    
    # 注意：更详细的MinerU工具测试在 test_mineru_tools.py 中


class TestTypstTools:
    """Typst工具测试类"""
    
    def test_is_available(self):
        """测试Typst可用性检查"""
        available = TypstTools.is_available()
        assert isinstance(available, bool)
    
    def test_get_all_tools(self):
        """测试获取所有工具"""
        tools = TypstTools()
        all_tools = tools.get_all_tools()
        
        assert isinstance(all_tools, list)
        assert len(all_tools) > 0
        assert all(hasattr(tool, 'name') for tool in all_tools)
    
    @patch('subprocess.run')
    def test_typst_validate_success(self, mock_run):
        """测试Typst验证成功"""
        mock_run.return_value = Mock(returncode=0, stderr="", stdout="")
        
        tool = TypstValidateTool()
        result = tool.execute("#set page(paper: 'a4')")
        
        assert result.success is True
        assert result.data['valid'] is True
        assert len(result.data['errors']) == 0
    
    @patch('subprocess.run')
    def test_typst_validate_error(self, mock_run):
        """测试Typst验证发现错误"""
        mock_run.return_value = Mock(
            returncode=1,
            stderr="Error: unknown symbol 'unknown'",
            stdout=""
        )
        
        tool = TypstValidateTool()
        result = tool.execute("invalid typst code")
        
        assert result.success is True  # 验证本身成功
        assert result.data['valid'] is False
        assert len(result.data['errors']) > 0

