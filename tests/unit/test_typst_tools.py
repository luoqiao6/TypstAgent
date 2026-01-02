"""
Typst工具单元测试
"""
import pytest
from unittest.mock import Mock, patch
from src.tools.typst_tools import TypstTools, TypstValidateTool, TypstCompileTool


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
    
    @patch('subprocess.run')
    def test_typst_validate_file_not_found(self, mock_run):
        """测试Typst未安装的情况"""
        mock_run.side_effect = FileNotFoundError("typst: command not found")
        
        tool = TypstValidateTool()
        result = tool.execute("#set page(paper: 'a4')")
        
        assert result.success is False
        assert "未找到" in result.error or "command not found" in result.error
    
    @patch('subprocess.run')
    def test_typst_compile_success(self, mock_run):
        """测试Typst编译成功"""
        mock_run.return_value = Mock(returncode=0, stderr="", stdout="")
        
        tool = TypstCompileTool()
        result = tool.execute("#set page(paper: 'a4')", "output.pdf")
        
        assert result.success is True
        assert 'pdf_path' in result.data
    
    @patch('subprocess.run')
    def test_typst_compile_error(self, mock_run):
        """测试Typst编译错误"""
        mock_run.return_value = Mock(
            returncode=1,
            stderr="Error: syntax error",
            stdout=""
        )
        
        tool = TypstCompileTool()
        result = tool.execute("invalid code", "output.pdf")
        
        assert result.success is False
        assert "错误" in result.error.lower() or "error" in result.error.lower()

