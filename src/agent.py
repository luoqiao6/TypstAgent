"""
TypstAgent主类
整合所有层次，提供统一的接口
"""
from typing import Optional, Dict, Any
from .core.llm_client import LLMClient
from .core.tool_executor import ToolExecutor
from .layers.planner import Planner
from .layers.react_agent import ReActAgent
from .layers.reflection_agent import ReflectionAgent
from .layers.integrator import Integrator
from .layers.page_processor import PageProcessor
from .pdf.preprocessor import PDFPreprocessor


class TypstAgent:
    """
    TypstAgent主类
    整合规划层、执行层、优化层和整合层
    """
    
    def __init__(
        self,
        llm_client: Optional[LLMClient] = None,
        tool_executor: Optional[ToolExecutor] = None
    ):
        """
        初始化TypstAgent
        
        Args:
            llm_client: LLM客户端，如果未提供则自动创建
            tool_executor: 工具执行器，如果未提供则自动创建
        """
        # 初始化核心组件
        if llm_client is None:
            llm_client = LLMClient()
        if tool_executor is None:
            tool_executor = ToolExecutor()
        
        self.llm_client = llm_client
        self.tool_executor = tool_executor
        
        # 初始化各层
        self.planner = Planner(self.llm_client)
        self.react_agent = ReActAgent(self.llm_client, self.tool_executor)
        self.reflection_agent = ReflectionAgent(self.llm_client)
        self.integrator = Integrator()
        
        # 初始化页面处理器（整合ReAct和Reflection）
        self.page_processor = PageProcessor(
            self.react_agent,
            self.reflection_agent,
            self.tool_executor
        )
        
        # 初始化PDF预处理器
        self.preprocessor = PDFPreprocessor()
    
    def convert_pdf_to_typst(
        self,
        pdf_path: str,
        output_path: Optional[str] = None
    ) -> str:
        """
        将PDF转换为Typst代码
        
        Args:
            pdf_path: PDF文件路径
            output_path: 输出Typst文件路径（可选）
        
        Returns:
            生成的Typst代码
        """
        print("=" * 60)
        print("开始PDF转Typst转换")
        print("=" * 60)
        
        # 1. 预处理PDF（拆分、转图片）
        print("\n📋 阶段1: PDF预处理")
        preprocess_result = self.preprocessor.preprocess(pdf_path)
        total_pages = preprocess_result['total_pages']
        
        # 2. 规划
        print("\n📋 阶段2: 生成处理计划")
        pdf_type = "unknown"  # TODO: 可以从MinerU分类工具获取
        plan = self.planner.plan(
            pdf_path,
            total_pages=total_pages,
            pdf_type=pdf_type
        )
        
        # 3. 逐页处理（使用PageProcessor整合ReAct和Reflection）
        print(f"\n📋 阶段3: 逐页处理（共 {total_pages} 页）")
        typst_pages = []
        failed_pages = []
        
        work_dir = preprocess_result.get('work_dir', './output')
        
        for page_num in range(total_pages):
            print(f"\n{'='*60}")
            print(f"处理第 {page_num + 1}/{total_pages} 页")
            print(f"{'='*60}")
            
            # 获取页面信息
            page_info = self.preprocessor.get_page_info(preprocess_result, page_num)
            if not page_info:
                print(f"⚠️ 警告: 无法获取第 {page_num + 1} 页信息，跳过")
                failed_pages.append(page_num)
                continue
            
            # 使用PageProcessor处理页面（包含ReAct生成、语法修复、编译、Reflection优化）
            result = self.page_processor.process_page(page_info, work_dir)
            
            if not result or not result.get('success'):
                error_msg = result.get('error', '未知错误') if result else '处理失败'
                print(f"❌ 第 {page_num + 1} 页处理失败: {error_msg}")
                failed_pages.append(page_num)
                continue
            
            typst_pages.append({
                'page_num': page_num,
                'page_index': page_num + 1,
                'typst_code': result.get('typst_code', ''),
                'generated_image_path': result.get('generated_image_path')
            })
            
            print(f"✅ 第 {page_num + 1} 页处理完成")
        
        # 显示处理结果统计
        print(f"\n📊 处理结果统计:")
        print(f"  成功: {len(typst_pages)}/{total_pages} 页")
        if failed_pages:
            print(f"  失败: {len(failed_pages)} 页 (页码: {[p+1 for p in failed_pages]})")
        
        # 4. 整合
        print(f"\n📋 阶段4: 文档整合")
        final_typst = self.integrator.integrate_pages(typst_pages)
        
        # 5. 验证
        print(f"\n📋 阶段5: 最终验证")
        validation_result = self.integrator.validate_document(final_typst, output_path)
        
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(final_typst)
            print(f"✅ Typst代码已保存到: {output_path}")
        
        # 清理临时文件
        if not self.preprocessor.keep_temp_files:
            self.preprocessor.cleanup()
        
        print("\n" + "=" * 60)
        print("PDF转Typst转换完成！")
        print("=" * 60)
        
        return final_typst
    
    def register_tools(self):
        """
        注册所有工具
        这个方法应该在初始化后调用，注册MinerU等工具
        """
        from .tools import MinerUTools, TypstTools, QualityTools
        
        # 注册MinerU工具
        if MinerUTools.is_available():
            mineru_tools = MinerUTools()
            self.tool_executor.register_tools(mineru_tools.get_all_tools())
            print("✅ MinerU工具已注册")
        else:
            print("⚠️ MinerU未安装，相关工具不可用")
        
        # 注册Typst工具
        if TypstTools.is_available():
            typst_tools = TypstTools()
            self.tool_executor.register_tools(typst_tools.get_all_tools())
            print("✅ Typst工具已注册")
        else:
            print("⚠️ Typst未安装，相关工具不可用")
        
        # 注册质量评估工具
        if QualityTools.is_available():
            quality_tools = QualityTools()
            self.tool_executor.register_tools(quality_tools.get_all_tools())
            print("✅ 质量评估工具已注册")
        else:
            print("⚠️ 图像处理库未安装，质量评估工具不可用")

