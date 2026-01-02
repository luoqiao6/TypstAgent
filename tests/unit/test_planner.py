"""
Planner单元测试
"""
import pytest
from unittest.mock import Mock, patch
from src.layers.planner import Planner


class TestPlanner:
    """Planner测试类"""
    
    @pytest.fixture
    def mock_llm_client(self):
        """创建模拟LLM客户端"""
        mock_client = Mock()
        mock_client.think = Mock(return_value="""```python
["步骤1: 预处理PDF", "步骤2: 解析页面", "步骤3: 生成Typst代码"]
```""")
        return mock_client
    
    def test_init(self, mock_llm_client):
        """测试初始化"""
        planner = Planner(mock_llm_client)
        assert planner.llm_client == mock_llm_client
    
    def test_plan_success(self, mock_llm_client):
        """测试成功生成计划"""
        planner = Planner(mock_llm_client)
        
        plan = planner.plan("test.pdf", total_pages=10, pdf_type="txt")
        
        assert isinstance(plan, list)
        assert len(plan) > 0
        assert all(isinstance(step, str) for step in plan)
        mock_llm_client.think.assert_called_once()
    
    def test_plan_parse_error(self, mock_llm_client):
        """测试计划解析错误时使用默认计划"""
        mock_llm_client.think.return_value = "无效的响应格式"
        planner = Planner(mock_llm_client)
        
        plan = planner.plan("test.pdf")
        
        # 应该返回默认计划
        assert isinstance(plan, list)
        assert len(plan) > 0
    
    def test_plan_empty_response(self, mock_llm_client):
        """测试空响应时使用默认计划"""
        mock_llm_client.think.return_value = ""
        planner = Planner(mock_llm_client)
        
        plan = planner.plan("test.pdf")
        
        assert isinstance(plan, list)
        assert len(plan) > 0
    
    def test_plan_with_python_list(self, mock_llm_client):
        """测试解析Python列表格式"""
        mock_llm_client.think.return_value = """```python
["步骤1", "步骤2", "步骤3"]
```"""
        planner = Planner(mock_llm_client)
        
        plan = planner.plan("test.pdf")
        
        assert len(plan) == 3
        assert plan[0] == "步骤1"
    
    def test_get_default_plan(self, mock_llm_client):
        """测试获取默认计划"""
        planner = Planner(mock_llm_client)
        default_plan = planner._get_default_plan()
        
        assert isinstance(default_plan, list)
        assert len(default_plan) > 0
        assert all(isinstance(step, str) for step in default_plan)

