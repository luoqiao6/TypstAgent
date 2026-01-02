"""
LLM客户端封装
用于与大语言模型交互
"""
import os
from typing import List, Dict, Optional
from openai import OpenAI
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class LLMClient:
    """
    为TypstAgent定制的LLM客户端
    支持调用任何兼容OpenAI接口的服务
    """
    
    def __init__(
        self, 
        model: Optional[str] = None, 
        api_key: Optional[str] = None, 
        base_url: Optional[str] = None, 
        timeout: int = 60
    ):
        """
        初始化LLM客户端
        
        Args:
            model: 模型ID，如果未提供则从环境变量读取
            api_key: API密钥，如果未提供则从环境变量读取
            base_url: 服务地址，如果未提供则从环境变量读取
            timeout: 超时时间（秒）
        """
        self.model = model or os.getenv("LLM_MODEL_ID")
        api_key = api_key or os.getenv("LLM_API_KEY")
        base_url = base_url or os.getenv("LLM_BASE_URL")
        timeout = timeout or int(os.getenv("LLM_TIMEOUT", "60"))
        
        if not all([self.model, api_key, base_url]):
            raise ValueError(
                "模型ID、API密钥和服务地址必须被提供或在.env文件中定义。"
            )
        
        self.client = OpenAI(api_key=api_key, base_url=base_url, timeout=timeout)
    
    def think(
        self, 
        messages: List[Dict[str, str]], 
        temperature: float = 0,
        stream: bool = True
    ) -> str:
        """
        调用大语言模型进行思考，并返回其响应
        
        Args:
            messages: 消息列表
            temperature: 温度参数
            stream: 是否使用流式响应
        
        Returns:
            模型响应文本
        """
        print(f"🧠 正在调用 {self.model} 模型...")
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                stream=stream,
            )
            
            if stream:
                # 处理流式响应
                print("✅ 大语言模型响应成功:")
                collected_content = []
                for chunk in response:
                    content = chunk.choices[0].delta.content or ""
                    print(content, end="", flush=True)
                    collected_content.append(content)
                print()  # 在流式输出结束后换行
                return "".join(collected_content)
            else:
                # 非流式响应
                content = response.choices[0].message.content
                print(f"✅ 大语言模型响应成功: {content[:100]}...")
                return content

        except Exception as e:
            print(f"❌ 调用LLM API时发生错误: {e}")
            return None

