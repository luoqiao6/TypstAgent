"""
LLMClient单元测试
"""
import os
import pytest
from unittest.mock import Mock, patch, MagicMock
from src.core.llm_client import LLMClient


class TestLLMClient:
    """LLMClient测试类"""
    
    def test_init_with_env_vars(self):
        """测试从环境变量初始化"""
        with patch.dict(os.environ, {
            'LLM_MODEL_ID': 'test-model',
            'LLM_API_KEY': 'test-key',
            'LLM_BASE_URL': 'http://test-url'
        }):
            with patch('src.core.llm_client.OpenAI') as mock_openai:
                client = LLMClient()
                assert client.model == 'test-model'
                mock_openai.assert_called_once()
    
    def test_init_with_params(self):
        """测试使用参数初始化"""
        with patch('src.core.llm_client.OpenAI') as mock_openai:
            client = LLMClient(
                model='custom-model',
                api_key='custom-key',
                base_url='http://custom-url'
            )
            assert client.model == 'custom-model'
            mock_openai.assert_called_once_with(
                api_key='custom-key',
                base_url='http://custom-url',
                timeout=60
            )
    
    def test_init_missing_config(self):
        """测试缺少配置时抛出错误"""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="模型ID、API密钥和服务地址"):
                LLMClient()
    
    @patch('src.core.llm_client.OpenAI')
    def test_think_stream(self, mock_openai_class):
        """测试流式响应"""
        # 模拟流式响应
        mock_chunk1 = Mock()
        mock_chunk1.choices = [Mock()]
        mock_chunk1.choices[0].delta = Mock()
        mock_chunk1.choices[0].delta.content = "Hello"
        
        mock_chunk2 = Mock()
        mock_chunk2.choices = [Mock()]
        mock_chunk2.choices[0].delta = Mock()
        mock_chunk2.choices[0].delta.content = " World"
        
        mock_client_instance = Mock()
        mock_client_instance.chat.completions.create.return_value = [
            mock_chunk1, mock_chunk2
        ]
        mock_openai_class.return_value = mock_client_instance
        
        client = LLMClient(
            model='test',
            api_key='test',
            base_url='http://test'
        )
        
        messages = [{"role": "user", "content": "Hello"}]
        response = client.think(messages, stream=True)
        
        assert response == "Hello World"
        mock_client_instance.chat.completions.create.assert_called_once()
    
    @patch('src.core.llm_client.OpenAI')
    def test_think_non_stream(self, mock_openai_class):
        """测试非流式响应"""
        mock_client_instance = Mock()
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message = Mock()
        mock_response.choices[0].message.content = "Test response"
        mock_client_instance.chat.completions.create.return_value = mock_response
        mock_openai_class.return_value = mock_client_instance
        
        client = LLMClient(
            model='test',
            api_key='test',
            base_url='http://test'
        )
        
        messages = [{"role": "user", "content": "Test"}]
        response = client.think(messages, stream=False)
        
        assert response == "Test response"
    
    @patch('src.core.llm_client.OpenAI')
    def test_think_error_handling(self, mock_openai_class):
        """测试错误处理"""
        mock_client_instance = Mock()
        mock_client_instance.chat.completions.create.side_effect = Exception("API错误")
        mock_openai_class.return_value = mock_client_instance
        
        client = LLMClient(
            model='test',
            api_key='test',
            base_url='http://test'
        )
        
        messages = [{"role": "user", "content": "Test"}]
        response = client.think(messages)
        
        assert response is None

