"""
Layer 1: 规划层（Plan）
负责生成整体处理计划和确定处理策略
"""
from typing import List, Dict, Any
from ..core.llm_client import LLMClient


class Planner:
    """
    规划器
    根据PDF文件生成整体处理计划
    """
    
    # 规划提示词模板
    PLANNER_PROMPT_TEMPLATE = """
你是一个顶级的PDF转Typst转换规划专家。你的任务是根据PDF文件信息，生成一个清晰、分步骤的处理计划。

PDF文件信息:
- 文件路径: {pdf_path}
- 总页数: {total_pages}
- PDF类型: {pdf_type}

请生成一个详细的处理计划，包括以下步骤：
1. PDF预处理（拆分、转图片）
2. 逐页解析和内容提取
3. Typst代码生成
4. 语法检查和验证
5. 质量评估和优化
6. 文档整合

请严格按照以下格式输出你的计划，使用Python列表格式:
```python
[
    "步骤1: 描述",
    "步骤2: 描述",
    ...
]
```

请直接输出计划列表，不要包含其他说明文字。
"""
    
    def __init__(self, llm_client: LLMClient):
        """
        初始化规划器
        
        Args:
            llm_client: LLM客户端实例
        """
        self.llm_client = llm_client
    
    def plan(
        self, 
        pdf_path: str, 
        total_pages: int = 0,
        pdf_type: str = "unknown"
    ) -> List[str]:
        """
        生成处理计划
        
        Args:
            pdf_path: PDF文件路径
            total_pages: 总页数
            pdf_type: PDF类型（txt/ocr）
        
        Returns:
            处理计划列表
        """
        print("\n--- 正在生成处理计划 ---")
        
        # 构建提示词
        prompt = self.PLANNER_PROMPT_TEMPLATE.format(
            pdf_path=pdf_path,
            total_pages=total_pages,
            pdf_type=pdf_type
        )
        
        messages = [{"role": "user", "content": prompt}]
        response_text = self.llm_client.think(messages=messages) or ""
        
        # 解析计划
        plan = self._parse_plan(response_text)
        
        print(f"✅ 计划已生成，共 {len(plan)} 个步骤")
        for i, step in enumerate(plan, 1):
            print(f"  {i}. {step}")
        
        return plan
    
    def _parse_plan(self, response_text: str) -> List[str]:
        """
        解析LLM返回的计划
        
        Args:
            response_text: LLM响应文本
        
        Returns:
            计划步骤列表
        """
        import ast
        import re
        
        try:
            # 尝试提取Python列表
            # 查找 ```python 和 ``` 之间的内容
            match = re.search(r'```python\s*(.*?)\s*```', response_text, re.DOTALL)
            if match:
                plan_str = match.group(1).strip()
                plan = ast.literal_eval(plan_str)
                if isinstance(plan, list):
                    return plan
            
            # 如果没找到代码块，尝试直接解析
            plan = ast.literal_eval(response_text.strip())
            if isinstance(plan, list):
                return plan
        except (ValueError, SyntaxError) as e:
            print(f"❌ 解析计划时出错: {e}")
            print(f"原始响应: {response_text[:200]}...")
        
        # 如果解析失败，返回默认计划
        return self._get_default_plan()
    
    def _get_default_plan(self) -> List[str]:
        """
        获取默认处理计划
        
        Returns:
            默认计划列表
        """
        return [
            "步骤1: 预处理PDF文件，拆分为单页并转换为图片",
            "步骤2: 对每页调用MinerU解析布局和内容",
            "步骤3: 根据解析结果生成Typst代码",
            "步骤4: 编译Typst代码验证语法正确性",
            "步骤5: 渲染Typst为PDF并对比原页面",
            "步骤6: 如果质量不达标，优化Typst代码",
            "步骤7: 合并所有页面的Typst代码",
            "步骤8: 最终验证和输出"
        ]

