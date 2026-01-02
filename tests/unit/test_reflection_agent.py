"""
ReflectionAgent单元测试
"""
import pytest
from unittest.mock import Mock
from src.layers.reflection_agent import ReflectionAgent


class TestReflectionAgent:
    """ReflectionAgent测试类"""
    
    @pytest.fixture
    def mock_llm_client(self):
        """创建模拟LLM客户端"""
        mock_client = Mock()
        return mock_client
    
    @pytest.fixture
    def reflection_agent(self, mock_llm_client):
        """创建ReflectionAgent实例"""
        return ReflectionAgent(mock_llm_client, max_iterations=3)
    
    def test_init(self, mock_llm_client):
        """测试初始化"""
        agent = ReflectionAgent(mock_llm_client, max_iterations=5)
        assert agent.llm_client == mock_llm_client
        assert agent.max_iterations == 5
    
    def test_reflect(self, reflection_agent, mock_llm_client):
        """测试反思阶段"""
        mock_llm_client.think.return_value = "代码质量良好，但字体大小需要调整"
        
        feedback = reflection_agent._reflect(
            typst_code="#set text(size: 10pt)",
            original_image_path="/path/to/original.png",
            generated_image_path="/path/to/generated.png"
        )
        
        assert feedback is not None
        assert "字体大小" in feedback
        mock_llm_client.think.assert_called_once()
    
    def test_refine(self, reflection_agent, mock_llm_client):
        """测试优化阶段"""
        mock_llm_client.think.return_value = """```typst
#set text(size: 12pt)
优化后的代码
```"""
        
        optimized = reflection_agent._refine(
            last_code="#set text(size: 10pt)",
            feedback="字体大小需要调整为12pt"
        )
        
        assert optimized is not None
        assert "12pt" in optimized
        assert "优化后的代码" in optimized
    
    def test_refine_no_code_block(self, reflection_agent, mock_llm_client):
        """测试优化阶段（无代码块）"""
        mock_llm_client.think.return_value = "#set text(size: 12pt)\n直接返回的代码"
        
        optimized = reflection_agent._refine(
            last_code="原代码",
            feedback="反馈"
        )
        
        assert optimized is not None
        assert "12pt" in optimized
    
    def test_optimize_no_improvement_needed(self, reflection_agent, mock_llm_client):
        """测试无需改进的情况"""
        mock_llm_client.think.return_value = "代码已经达到高质量标准，无需改进"
        
        original_code = "#set page(paper: 'a4')"
        optimized = reflection_agent.optimize(
            original_code,
            "/path/to/original.png",
            "/path/to/generated.png"
        )
        
        # 应该提前终止，返回原代码或优化后的代码
        assert optimized is not None
        # 由于反馈包含"无需改进"，应该只迭代一次
    
    def test_optimize_iteration_loop(self, reflection_agent, mock_llm_client):
        """测试迭代优化循环"""
        # 模拟多轮迭代
        mock_llm_client.think.side_effect = [
            "第一轮反馈：需要改进字体",
            "```typst\n改进后的代码1\n```",
            "第二轮反馈：需要改进颜色",
            "```typst\n改进后的代码2\n```",
            "代码已经达到高质量标准，无需改进"
        ]
        
        original_code = "原代码"
        optimized = reflection_agent.optimize(
            original_code,
            "/path/to/original.png",
            "/path/to/generated.png"
        )
        
        assert optimized is not None
        # 应该进行了多轮迭代
        assert mock_llm_client.think.call_count >= 3
    
    def test_optimize_max_iterations(self, reflection_agent, mock_llm_client):
        """测试达到最大迭代次数"""
        reflection_agent.max_iterations = 2
        mock_llm_client.think.return_value = "需要继续改进"
        
        original_code = "原代码"
        optimized = reflection_agent.optimize(
            original_code,
            "/path/to/original.png"
        )
        
        assert optimized is not None
        # 应该达到最大迭代次数

