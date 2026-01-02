"""
pytest配置文件
提供测试用的fixtures和配置
"""
import os
import pytest
from unittest.mock import Mock, MagicMock
from typing import Optional

# 设置测试环境变量
os.environ.setdefault('LLM_MODEL_ID', 'test-model')
os.environ.setdefault('LLM_API_KEY', 'test-key')
os.environ.setdefault('LLM_BASE_URL', 'http://test-url')


@pytest.fixture
def mock_llm_client():
    """创建模拟的LLM客户端"""
    from src.core.llm_client import LLMClient
    
    # 创建Mock客户端
    mock_client = Mock(spec=LLMClient)
    mock_client.model = "test-model"
    mock_client.think = Mock(return_value="测试响应")
    
    return mock_client


@pytest.fixture
def tool_executor():
    """创建工具执行器实例"""
    from src.core.tool_executor import ToolExecutor
    return ToolExecutor()


@pytest.fixture
def sample_pdf_path(tmp_path):
    """创建示例PDF文件路径（占位）"""
    pdf_path = tmp_path / "test.pdf"
    # 注意：实际测试需要真实的PDF文件
    return str(pdf_path)


@pytest.fixture
def sample_page_info():
    """创建示例页面信息"""
    return {
        'page_num': 0,
        'page_index': 1,
        'pdf_path': '/tmp/test_page_1.pdf',
        'image_path': '/tmp/test_page_1.png'
    }


@pytest.fixture
def sample_typst_code():
    """创建示例Typst代码"""
    return """#set page(paper: "a4")
#set text(font: "Times New Roman", size: 12pt)

= 标题

这是正文内容。

* 列表项1
* 列表项2
"""


@pytest.fixture
def sample_typst_pages():
    """创建示例Typst页面列表"""
    return [
        {
            'page_num': 0,
            'page_index': 1,
            'typst_code': '#set page(paper: "a4")\n\n= 第1页标题\n\n第1页内容'
        },
        {
            'page_num': 1,
            'page_index': 2,
            'typst_code': '= 第2页标题\n\n第2页内容'
        }
    ]


@pytest.fixture
def mock_openai_client():
    """创建模拟的OpenAI客户端"""
    mock_client = Mock()
    mock_response = Mock()
    mock_response.choices = [Mock()]
    mock_response.choices[0].delta = Mock()
    mock_response.choices[0].delta.content = "测试内容"
    mock_client.chat.completions.create = Mock(return_value=[mock_response])
    return mock_client

