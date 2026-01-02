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
        
        # TODO: 实现完整的转换流程
        # 1. 预处理PDF（拆分、转图片）
        # 2. 规划
        # 3. 逐页ReAct处理
        # 4. Reflection优化
        # 5. 整合
        
        # 临时占位实现
        print(f"📄 处理PDF文件: {pdf_path}")
        
        # 1. 规划
        plan = self.planner.plan(pdf_path)
        
        # 2. 逐页处理（占位）
        typst_pages = []
        # TODO: 实际处理每页
        
        # 3. 整合
        final_typst = self.integrator.integrate_pages(typst_pages)
        
        # 4. 验证
        validation_result = self.integrator.validate_document(final_typst, output_path)
        
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(final_typst)
            print(f"✅ Typst代码已保存到: {output_path}")
        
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

