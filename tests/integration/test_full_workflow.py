"""
完整转换流程集成测试
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import tempfile
import os

from src.agent import TypstAgent
from src.core.llm_client import LLMClient
from src.core.tool_executor import ToolExecutor


class TestFullWorkflow:
    """完整工作流测试类"""
    
    @pytest.fixture
    def mock_llm_client(self):
        """创建模拟LLM客户端"""
        mock_client = Mock(spec=LLMClient)
        mock_client.model = "test-model"
        
        # 模拟规划响应
        mock_client.think.side_effect = [
            """```python
["步骤1: 预处理", "步骤2: 解析", "步骤3: 生成"]
```""",
            # ReAct响应
            "Thought: 需要解析PDF\nAction: MinerUParse[test.pdf, 0]",
            "工具执行结果: 解析完成",
            "Thought: 生成Typst代码\nAction: Finish[#set page(paper: 'a4')\n内容]",
            # Reflection响应
            "代码质量良好，无需改进"
        ]
        
        return mock_client
    
    @pytest.fixture
    def tool_executor(self):
        """创建工具执行器并注册Mock工具"""
        from src.core.tool_executor import ToolExecutor
        from src.tools.base import BaseTool, ToolResult
        
        class MockMinerUTool(BaseTool):
            def __init__(self):
                super().__init__(
                    name="MockMinerUTool",
                    description="Mock MinerU tool for testing"
                )
            
            def execute(self, *args, **kwargs):
                return ToolResult(
                    success=True,
                    data={'layout': {}, 'text_blocks': []}
                )
        
        class MockTypstTool(BaseTool):
            def __init__(self):
                super().__init__(
                    name="MockTypstTool",
                    description="Mock Typst tool for testing"
                )
            
            def execute(self, *args, **kwargs):
                return ToolResult(
                    success=True,
                    data={'valid': True, 'errors': []}
                )
        
        executor = ToolExecutor()
        executor.register_tool(tool=MockMinerUTool())
        executor.register_tool(tool=MockTypstTool())
        
        return executor
    
    @pytest.fixture
    def agent(self, mock_llm_client, tool_executor):
        """创建TypstAgent实例"""
        agent = TypstAgent(llm_client=mock_llm_client, tool_executor=tool_executor)
        return agent
    
    @pytest.fixture
    def temp_pdf_file(self, tmp_path):
        """创建临时PDF文件（占位）"""
        # 注意：实际测试需要真实的PDF文件
        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_bytes(b"fake pdf content")
        return str(pdf_path)
    
    @patch('src.pdf.preprocessor.PDFPreprocessor.preprocess')
    def test_convert_pdf_to_typst_workflow(
        self,
        mock_preprocess,
        agent,
        temp_pdf_file,
        tmp_path
    ):
        """测试完整转换流程"""
        # Mock预处理结果
        mock_preprocess.return_value = {
            'total_pages': 1,
            'split_pdfs': [{'page_num': 0, 'pdf_path': str(tmp_path / 'page_1.pdf')}],
            'page_images': [{'page_num': 0, 'image_path': str(tmp_path / 'page_1.png')}],
            'work_dir': str(tmp_path),
            'pdf_info': {'total_pages': 1}
        }
        
        # Mock页面信息获取
        with patch.object(agent.preprocessor, 'get_page_info') as mock_get_info:
            mock_get_info.return_value = {
                'page_num': 0,
                'page_index': 1,
                'pdf_path': str(tmp_path / 'page_1.pdf'),
                'image_path': str(tmp_path / 'page_1.png')
            }
            
            # Mock页面处理
            with patch.object(agent.page_processor, 'process_page') as mock_process:
                mock_process.return_value = {
                    'page_num': 0,
                    'page_index': 1,
                    'typst_code': '#set page(paper: "a4")\n\n= 标题\n\n内容',
                    'success': True
                }
                
                # 执行转换
                output_path = str(tmp_path / "output.typ")
                result = agent.convert_pdf_to_typst(temp_pdf_file, output_path)
                
                # 验证
                assert result is not None
                assert isinstance(result, str)
                assert "#set page" in result
                mock_preprocess.assert_called_once()
                mock_process.assert_called()
    
    def test_register_tools(self, agent):
        """测试工具注册"""
        # 这个测试会尝试注册真实工具，如果不可用会打印警告
        agent.register_tools()
        
        # 验证工具执行器中有工具
        tools_desc = agent.tool_executor.get_available_tools()
        # 至少应该有工具描述（即使工具不可用）
        assert isinstance(tools_desc, str)


class TestToolIntegration:
    """工具集成测试"""
    
    def test_tool_executor_with_base_tools(self):
        """测试ToolExecutor与BaseTool集成"""
        from src.core.tool_executor import ToolExecutor
        from src.tools.base import BaseTool, ToolResult
        
        class TestTool(BaseTool):
            def execute(self, x):
                return ToolResult(success=True, data=x * 2)
        
        executor = ToolExecutor()
        tool = TestTool("TestTool", "Test")
        executor.register_tool(tool=tool)
        
        result = executor.execute_tool("TestTool", 5)
        assert result == 10
    
    def test_tool_chain(self):
        """测试工具链调用"""
        from src.core.tool_executor import ToolExecutor
        from src.tools.base import BaseTool, ToolResult
        
        class ToolA(BaseTool):
            def execute(self, x):
                return ToolResult(success=True, data=x + 1)
        
        class ToolB(BaseTool):
            def execute(self, x):
                return ToolResult(success=True, data=x * 2)
        
        executor = ToolExecutor()
        executor.register_tool(tool=ToolA("ToolA", "Add 1"))
        executor.register_tool(tool=ToolB("ToolB", "Multiply 2"))
        
        # 链式调用
        result1 = executor.execute_tool("ToolA", 5)
        result2 = executor.execute_tool("ToolB", result1)
        
        assert result1 == 6
        assert result2 == 12

