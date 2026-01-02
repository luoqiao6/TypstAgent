"""
页面处理器
整合ReAct和Reflection，处理单个页面的完整流程
"""
import os
import tempfile
from typing import Dict, Any, Optional
from pathlib import Path

from .react_agent import ReActAgent
from .reflection_agent import ReflectionAgent
from ..core.tool_executor import ToolExecutor
from ..tools.typst_tools import TypstTools


class PageProcessor:
    """
    页面处理器
    负责单个页面的完整处理流程：
    1. ReAct生成Typst代码
    2. 语法检查和修复
    3. 编译Typst为PDF并转图片
    4. Reflection质量评估和优化
    """
    
    def __init__(
        self,
        react_agent: ReActAgent,
        reflection_agent: ReflectionAgent,
        tool_executor: ToolExecutor,
        max_syntax_retries: int = 3,
        max_reflection_iterations: int = 3
    ):
        """
        初始化页面处理器
        
        Args:
            react_agent: ReAct智能体
            reflection_agent: Reflection智能体
            tool_executor: 工具执行器
            max_syntax_retries: 最大语法修复重试次数
            max_reflection_iterations: 最大Reflection迭代次数
        """
        self.react_agent = react_agent
        self.reflection_agent = reflection_agent
        self.tool_executor = tool_executor
        self.max_syntax_retries = max_syntax_retries
        self.max_reflection_iterations = max_reflection_iterations
        
        # 检查Typst工具是否可用
        self.typst_available = TypstTools.is_available()
    
    def process_page(
        self,
        page_info: Dict[str, Any],
        work_dir: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        处理单个页面
        
        Args:
            page_info: 页面信息，包含:
                - page_num: 页码
                - pdf_path: 单页PDF路径
                - image_path: 页面图片路径
            work_dir: 工作目录，用于保存临时文件
        
        Returns:
            处理结果字典，包含:
                - page_num: 页码
                - typst_code: Typst代码
                - success: 是否成功
                - errors: 错误列表（如果有）
        """
        page_num = page_info.get('page_num', 0)
        page_index = page_info.get('page_index', page_num + 1)
        
        print(f"\n{'='*60}")
        print(f"开始处理第 {page_index} 页")
        print(f"{'='*60}")
        
        # 确定工作目录
        if work_dir is None:
            work_dir = os.path.dirname(page_info['image_path'])
        page_work_dir = os.path.join(work_dir, f"page_{page_index}")
        os.makedirs(page_work_dir, exist_ok=True)
        
        try:
            # 步骤1: 使用ReAct生成Typst代码
            print(f"\n📝 步骤1: 使用ReAct生成Typst代码")
            typst_code = self._generate_typst_code(page_info)
            
            if not typst_code:
                return {
                    'page_num': page_num,
                    'success': False,
                    'error': 'ReAct生成Typst代码失败'
                }
            
            # 步骤2: 语法检查和修复
            print(f"\n🔍 步骤2: Typst语法检查和修复")
            typst_code = self._fix_syntax_errors(typst_code, page_work_dir)
            
            if not typst_code:
                return {
                    'page_num': page_num,
                    'success': False,
                    'error': '语法修复失败'
                }
            
            # 步骤3: 编译Typst并生成图片
            print(f"\n🖼️ 步骤3: 编译Typst并生成页面图片")
            generated_image_path = self._compile_and_render(
                typst_code,
                page_work_dir,
                page_index
            )
            
            # 步骤4: Reflection质量评估和优化
            print(f"\n✨ 步骤4: Reflection质量评估和优化")
            optimized_code = self._optimize_with_reflection(
                typst_code,
                page_info['image_path'],
                generated_image_path
            )
            
            return {
                'page_num': page_num,
                'page_index': page_index,
                'typst_code': optimized_code,
                'success': True,
                'generated_image_path': generated_image_path
            }
        
        except Exception as e:
            print(f"❌ 处理第 {page_index} 页时出错: {e}")
            return {
                'page_num': page_num,
                'success': False,
                'error': str(e)
            }
    
    def _generate_typst_code(self, page_info: Dict[str, Any]) -> Optional[str]:
        """
        使用ReAct生成Typst代码
        
        Args:
            page_info: 页面信息
        
        Returns:
            Typst代码，如果失败则返回None
        """
        return self.react_agent.process_page(page_info)
    
    def _fix_syntax_errors(
        self,
        typst_code: str,
        work_dir: str
    ) -> Optional[str]:
        """
        修复Typst语法错误
        
        Args:
            typst_code: Typst代码
            work_dir: 工作目录
        
        Returns:
            修复后的Typst代码，如果失败则返回None
        """
        current_code = typst_code
        
        for attempt in range(self.max_syntax_retries):
            print(f"  尝试 {attempt + 1}/{self.max_syntax_retries}: 检查语法...")
            
            # 验证语法
            validate_tool = self.tool_executor.get_tool("TypstValidate")
            if not validate_tool:
                print("  ⚠️ TypstValidate工具不可用，跳过语法检查")
                return current_code
            
            # 调用验证工具（通过ToolExecutor）
            result = self.tool_executor.execute_tool("TypstValidate", current_code)
            
            # 处理结果（ToolExecutor会处理ToolResult，返回数据部分）
            if isinstance(result, dict):
                validation_data = result
            elif isinstance(result, str) and "错误" in result:
                print(f"  ❌ 验证工具执行失败: {result}")
                return current_code
            else:
                # 兼容其他格式
                validation_data = {'valid': bool(result), 'errors': []} if not isinstance(result, dict) else result
            
            # 检查验证结果
            if isinstance(validation_data, dict):
                is_valid = validation_data.get('valid', False)
                errors = validation_data.get('errors', [])
            else:
                # 兼容旧格式
                is_valid = validation_data if isinstance(validation_data, bool) else False
                errors = []
            
            if is_valid:
                print(f"  ✅ Typst代码语法正确")
                return current_code
            
            if not errors:
                print(f"  ⚠️ 语法检查失败，但未提供错误信息")
                return current_code
            
            print(f"  ❌ 发现 {len(errors)} 个语法错误:")
            for i, error in enumerate(errors[:5], 1):  # 只显示前5个错误
                print(f"    {i}. {error}")
            
            # 使用LLM修复错误
            print(f"  🔧 使用LLM修复语法错误...")
            fixed_code = self._fix_errors_with_llm(current_code, errors)
            
            if not fixed_code or fixed_code == current_code:
                print(f"  ⚠️ 未能修复语法错误")
                if attempt < self.max_syntax_retries - 1:
                    continue
                else:
                    return current_code  # 返回原代码，让后续流程处理
            
            current_code = fixed_code
        
        print(f"  ⚠️ 达到最大重试次数，返回当前代码")
        return current_code
    
    def _fix_errors_with_llm(
        self,
        typst_code: str,
        errors: list
    ) -> Optional[str]:
        """
        使用LLM修复Typst语法错误
        
        Args:
            typst_code: 有错误的Typst代码
            errors: 错误列表
        
        Returns:
            修复后的代码
        """
        error_fix_prompt = f"""
你生成的Typst代码存在以下语法错误：

{chr(10).join(f"- {error}" for error in errors[:10])}

请修复这些错误，重新生成正确的Typst代码。

原代码：
```typst
{typst_code}
```

请直接输出修复后的完整Typst代码，使用 ```typst 和 ``` 包裹。
"""
        
        messages = [{"role": "user", "content": error_fix_prompt}]
        response = self.react_agent.llm_client.think(messages=messages)
        
        if not response:
            return None
        
        # 提取代码
        import re
        match = re.search(r'```typst\s*(.*?)\s*```', response, re.DOTALL)
        if match:
            return match.group(1).strip()
        
        # 如果没有代码块，尝试直接返回
        return response.strip() if response.strip() else None
    
    def _compile_and_render(
        self,
        typst_code: str,
        work_dir: str,
        page_index: int
    ) -> Optional[str]:
        """
        编译Typst代码为PDF并转换为图片
        
        Args:
            typst_code: Typst代码
            work_dir: 工作目录
            page_index: 页面索引
        
        Returns:
            生成的图片路径，如果失败则返回None
        """
        if not self.typst_available:
            print("  ⚠️ Typst不可用，跳过编译")
            return None
        
        # 编译Typst为PDF（通过ToolExecutor）
        pdf_path = os.path.join(work_dir, f"generated_page_{page_index}.pdf")
        result = self.tool_executor.execute_tool("TypstCompile", typst_code, pdf_path)
        
        # 处理结果（ToolExecutor会处理ToolResult，返回数据部分）
        if isinstance(result, str) and ("错误" in result or "失败" in result):
            print(f"  ❌ Typst编译失败: {result}")
            return None
        
        if isinstance(result, dict) and 'pdf_path' in result:
            pdf_path = result['pdf_path']
        elif not os.path.exists(pdf_path):
            # 如果结果中没有路径，检查默认路径是否存在
            pass
        
        if not os.path.exists(pdf_path):
            print(f"  ❌ PDF文件未生成: {pdf_path}")
            return None
        
        print(f"  ✅ Typst编译成功: {pdf_path}")
        
        # 将PDF转换为图片
        try:
            from ..pdf.converter import PDFConverter
            converter = PDFConverter()
            images = converter.convert_to_images(
                pdf_path,
                output_dir=work_dir,
                page_num=0,
                dpi=300
            )
            
            if images and len(images) > 0:
                image_path = images[0]['image_path']
                print(f"  ✅ 已生成页面图片: {image_path}")
                return image_path
        
        except Exception as e:
            print(f"  ⚠️ PDF转图片失败: {e}")
        
        return None
    
    def _optimize_with_reflection(
        self,
        typst_code: str,
        original_image_path: str,
        generated_image_path: Optional[str]
    ) -> str:
        """
        使用Reflection优化Typst代码
        
        Args:
            typst_code: 当前Typst代码
            original_image_path: 原PDF页面图片路径
            generated_image_path: 生成的Typst页面图片路径
        
        Returns:
            优化后的Typst代码
        """
        # 如果生成了图片，进行对比
        if generated_image_path and os.path.exists(generated_image_path):
            # 使用质量评估工具对比图片（通过ToolExecutor）
            try:
                result = self.tool_executor.execute_tool(
                    "CompareImages",
                    original_image_path,
                    generated_image_path
                )
                
                if isinstance(result, dict):
                    similarity = result.get('similarity', 0)
                    print(f"  📊 图片相似度: {similarity:.2%}")
                    
                    if similarity >= 0.85:
                        print(f"  ✅ 相似度达标，可能无需优化")
                elif isinstance(result, str) and "错误" not in result:
                    print(f"  📊 对比结果: {result}")
            except Exception as e:
                print(f"  ⚠️ 图片对比失败: {e}")
        
        # 使用Reflection优化
        optimized_code = self.reflection_agent.optimize(
            typst_code,
            original_image_path,
            generated_image_path
        )
        
        return optimized_code

