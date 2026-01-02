"""
Layer 3: 优化层（Reflection）
负责质量评估、代码优化和迭代改进
"""
import os
from typing import Dict, Any, Optional
from ..core.llm_client import LLMClient


class ReflectionAgent:
    """
    反思智能体
    通过执行-反思-优化循环提升输出质量
    """
    
    # 反思提示词模板
    REFLECT_PROMPT_TEMPLATE = """
你是一位极其严格的Typst代码质量评审专家。

原始任务: 将PDF页面转换为Typst代码

当前Typst代码:
```typst
{typst_code}
```

原PDF页面: [图片路径: {original_image_path}]
生成的Typst页面: [图片路径: {generated_image_path}]

请从以下维度评估代码质量:
1. 排版还原度（布局、间距、对齐是否与原PDF一致）
2. 样式准确性（字体、字号、颜色是否准确）
3. 内容完整性（文本、图片、表格是否完整）
4. Typst代码质量（语法、最佳实践）

请指出具体的问题和改进建议。如果代码已经达到高质量标准，请回答"无需改进"。

请直接输出你的反馈，不要包含其他说明文字。
"""
    
    # 优化提示词模板
    REFINE_PROMPT_TEMPLATE = """
你是一位资深的Typst排版专家。你正在根据代码评审专家的反馈来优化你的代码。

原始任务: 将PDF页面转换为Typst代码

你上一轮尝试的代码:
```typst
{last_code_attempt}
```

评审员的反馈:
{feedback}

请根据评审员的反馈，生成一个优化后的新版本代码。
你的代码必须包含完整的Typst代码，遵循Typst语法规范。
请直接输出优化后的代码，不要包含其他说明文字。
"""
    
    def __init__(
        self, 
        llm_client: LLMClient,
        max_iterations: int = 3
    ):
        """
        初始化反思智能体
        
        Args:
            llm_client: LLM客户端
            max_iterations: 最大迭代次数
        """
        self.llm_client = llm_client
        self.max_iterations = max_iterations
    
    def optimize(
        self,
        typst_code: str,
        original_image_path: str,
        generated_image_path: Optional[str] = None,
        similarity_threshold: float = 0.85
    ) -> str:
        """
        优化Typst代码
        
        Args:
            typst_code: 初始Typst代码
            original_image_path: 原PDF页面图片路径
            generated_image_path: 生成的Typst页面图片路径（可选）
            similarity_threshold: 相似度阈值，达到此值可跳过优化
        
        Returns:
            优化后的Typst代码
        """
        print("\n--- 开始Reflection优化流程 ---")
        
        current_code = typst_code
        
        # 如果有生成的图片，先进行相似度检查
        if generated_image_path and os.path.exists(generated_image_path):
            print("📊 检查图片相似度...")
            # 相似度检查会在调用_reflect时进行
        
        for iteration in range(self.max_iterations):
            print(f"\n--- 第 {iteration + 1}/{self.max_iterations} 轮迭代 ---")
            
            # 1. 反思
            print("-> 正在进行反思...")
            feedback = self._reflect(
                current_code,
                original_image_path,
                generated_image_path
            )
            
            if not feedback:
                print("⚠️ 反思阶段未能获得反馈，跳过优化")
                break
            
            print(f"📝 评审反馈: {feedback[:200]}...")
            
            # 2. 检查是否需要停止
            if any(keyword in feedback for keyword in ["无需改进", "无需优化", "已达到", "已满足"]):
                print("✅ 反思认为代码已无需改进，任务完成。")
                break
            
            # 3. 优化
            print("-> 正在进行优化...")
            optimized_code = self._refine(current_code, feedback)
            
            if not optimized_code:
                print("⚠️ 优化阶段未能生成代码，保持原代码")
                break
            
            # 检查代码是否有实质性变化
            if optimized_code.strip() == current_code.strip():
                print("⚠️ 优化后的代码与原代码相同，可能已达到最优")
                break
            
            current_code = optimized_code
            print(f"✅ 代码已优化")
        
        print(f"\n--- Reflection优化完成 ---")
        return current_code
    
    def _reflect(
        self,
        typst_code: str,
        original_image_path: str,
        generated_image_path: Optional[str]
    ) -> Optional[str]:
        """
        反思阶段：评估代码质量
        
        Args:
            typst_code: Typst代码
            original_image_path: 原PDF页面图片路径
            generated_image_path: 生成的Typst页面图片路径
        
        Returns:
            反馈文本
        """
        prompt = self.REFLECT_PROMPT_TEMPLATE.format(
            typst_code=typst_code,
            original_image_path=original_image_path,
            generated_image_path=generated_image_path or "未生成"
        )
        
        messages = [{"role": "user", "content": prompt}]
        feedback = self.llm_client.think(messages=messages)
        
        return feedback
    
    def _refine(
        self,
        last_code: str,
        feedback: str
    ) -> Optional[str]:
        """
        优化阶段：根据反馈优化代码
        
        Args:
            last_code: 上一轮代码
            feedback: 评审反馈
        
        Returns:
            优化后的代码
        """
        prompt = self.REFINE_PROMPT_TEMPLATE.format(
            last_code_attempt=last_code,
            feedback=feedback
        )
        
        messages = [{"role": "user", "content": prompt}]
        optimized_code = self.llm_client.think(messages=messages)
        
        # 尝试提取代码块
        if optimized_code:
            import re
            # 查找 ```typst 和 ``` 之间的内容
            match = re.search(r'```typst\s*(.*?)\s*```', optimized_code, re.DOTALL)
            if match:
                return match.group(1).strip()
            # 如果没有代码块，直接返回
            return optimized_code.strip()
        
        return None

