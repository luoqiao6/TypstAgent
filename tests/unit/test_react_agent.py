"""
ReActAgent单元测试
"""
import pytest
from unittest.mock import Mock, MagicMock
from src.layers.react_agent import ReActAgent
from src.core.tool_executor import ToolExecutor
from src.tools.base import BaseTool, ToolResult


class TestReActAgent:
    """ReActAgent测试类"""
    
    @pytest.fixture
    def mock_llm_client(self):
        """创建模拟LLM客户端"""
        mock_client = Mock()
        return mock_client
    
    @pytest.fixture
    def tool_executor(self):
        """创建工具执行器"""
        executor = ToolExecutor()
        return executor
    
    @pytest.fixture
    def react_agent(self, mock_llm_client, tool_executor):
        """创建ReActAgent实例"""
        return ReActAgent(mock_llm_client, tool_executor, max_steps=5)
    
    def test_init(self, mock_llm_client, tool_executor):
        """测试初始化"""
        agent = ReActAgent(mock_llm_client, tool_executor)
        assert agent.llm_client == mock_llm_client
        assert agent.tool_executor == tool_executor
        assert agent.max_steps == 10  # 默认值
        assert agent.history == []
    
    def test_parse_output(self, react_agent):
        """测试解析输出"""
        text = "Thought: 我需要解析PDF\nAction: MinerUParse[test.pdf, 0]"
        thought, action = react_agent._parse_output(text)
        
        assert thought == "我需要解析PDF"
        assert action == "MinerUParse[test.pdf, 0]"
    
    def test_parse_output_no_thought(self, react_agent):
        """测试没有Thought的输出"""
        text = "Action: Finish[结果]"
        thought, action = react_agent._parse_output(text)
        
        assert thought is None
        assert action == "Finish[结果]"
    
    def test_parse_action(self, react_agent):
        """测试解析Action"""
        action_text = "MinerUParse[test.pdf, 0]"
        tool_name, tool_input = react_agent._parse_action(action_text)
        
        assert tool_name == "MinerUParse"
        assert tool_input == "test.pdf, 0"
    
    def test_parse_action_invalid(self, react_agent):
        """测试解析无效Action"""
        action_text = "InvalidAction"
        tool_name, tool_input = react_agent._parse_action(action_text)
        
        assert tool_name is None
        assert tool_input is None
    
    def test_extract_finish_answer(self, react_agent):
        """测试提取Finish答案"""
        action = "Finish[这是最终答案]"
        answer = react_agent._extract_finish_answer(action)
        
        assert answer == "这是最终答案"
    
    def test_process_page_finish_immediately(self, react_agent, mock_llm_client, sample_page_info):
        """测试立即完成的情况"""
        expected_answer = "#set page(paper: \"a4\")\n这是Typst代码"
        mock_llm_client.think.return_value = f"""
Thought: 我已经有答案了
Action: Finish[{expected_answer}]
"""
        
        result = react_agent.process_page(sample_page_info)
        
        assert result is not None
        assert "Typst代码" in result or expected_answer in result
        mock_llm_client.think.assert_called()
    
    def test_process_page_tool_call(self, react_agent, mock_llm_client, tool_executor, sample_page_info):
        """测试工具调用流程"""
        # 注册一个Mock工具
        mock_tool = Mock(spec=BaseTool)
        mock_tool.name = "TestTool"
        mock_tool.description = "Test tool description"
        mock_tool.execute = Mock(return_value=ToolResult(success=True, data="工具结果"))
        tool_executor.register_tool(tool=mock_tool)
        
        # 模拟LLM响应序列
        mock_llm_client.think.side_effect = [
            "Thought: 需要调用工具\nAction: TestTool[input]",
            "Thought: 工具调用成功\nAction: Finish[最终答案]"
        ]
        
        result = react_agent.process_page(sample_page_info)
        
        assert result == "最终答案"
        assert len(react_agent.history) > 0
    
    def test_process_page_max_steps(self, react_agent, mock_llm_client, sample_page_info):
        """测试达到最大步数"""
        react_agent.max_steps = 2
        mock_llm_client.think.return_value = "Thought: 继续\nAction: TestTool[input]"
        
        result = react_agent.process_page(sample_page_info)
        
        assert result is None  # 达到最大步数，返回None
    
    def test_process_page_no_action(self, react_agent, mock_llm_client, sample_page_info):
        """测试没有Action的情况"""
        mock_llm_client.think.return_value = "Thought: 只有思考，没有行动"
        
        result = react_agent.process_page(sample_page_info)
        
        assert result is None

