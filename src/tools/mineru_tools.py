"""
MinerU工具封装
提供PDF解析、图片提取等功能
"""
import os
from typing import Dict, Any, List, Optional
from pathlib import Path

from .base import BaseTool, ToolResult

# 尝试导入MinerU相关模块
# 核心功能（基础PDF处理）
MINERU_AVAILABLE = False
HYBRID_ANALYZE_AVAILABLE = False

try:
    from mineru.utils.pdf_image_tools import load_images_from_pdf
    from mineru.utils.pdf_classify import classify
    from mineru.utils.enum_class import ImageType
    from mineru.utils.pdf_text_tool import get_page
    from mineru.utils.pdf_image_tools import cut_image, get_crop_img
    from mineru.data.data_reader_writer import FileBasedDataWriter
    import pypdfium2 as pdfium
    MINERU_AVAILABLE = True
except ImportError as e:
    # 定义一个默认的ImageType枚举，避免NameError
    class ImageType:
        PIL = "PIL"
    print("⚠️ 警告: MinerU核心模块未安装，相关功能将不可用")
    print(f"   导入错误: {e}")

# 可选功能（需要torch等额外依赖）
if MINERU_AVAILABLE:
    try:
        from mineru.backend.hybrid.hybrid_analyze import doc_analyze as hybrid_doc_analyze
        HYBRID_ANALYZE_AVAILABLE = True
    except ImportError:
        # hybrid_analyze需要torch等依赖，如果未安装不影响基础功能
        HYBRID_ANALYZE_AVAILABLE = False
        hybrid_doc_analyze = None


class MinerUParseTool(BaseTool):
    """
    MinerU PDF解析工具
    解析PDF页面，提取布局和内容信息
    """
    
    def __init__(self):
        super().__init__(
            name="MinerUParse",
            description="使用MinerU解析PDF页面，提取布局、文本、图片、表格等信息。输入: PDF路径和页码（从0开始）"
        )
    
    def validate_input(self, pdf_path: str, page_num: int = 0, *args, **kwargs) -> tuple[bool, Optional[str]]:
        """验证输入参数"""
        if not MINERU_AVAILABLE:
            return False, "MinerU未安装"
        
        if not os.path.exists(pdf_path):
            return False, f"PDF文件不存在: {pdf_path}"
        
        if page_num < 0:
            return False, "页码必须大于等于0"
        
        return True, None
    
    def execute(self, pdf_path: str, page_num: int = 0, *args, **kwargs) -> ToolResult:
        """
        解析PDF页面
        
        Args:
            pdf_path: PDF文件路径
            page_num: 页码（从0开始）
        
        Returns:
            ToolResult: 包含解析结果的ToolResult
        """
        is_valid, error = self.validate_input(pdf_path, page_num)
        if not is_valid:
            return ToolResult(success=False, error=error)
        
        try:
            # 检查hybrid_analyze是否可用
            if not HYBRID_ANALYZE_AVAILABLE:
                return ToolResult(
                    success=False,
                    error="MinerU高级解析功能不可用（需要安装torch等依赖）。请运行: pip install 'mineru[all]' 或 pip install torch"
                )
            
            # 读取PDF
            with open(pdf_path, 'rb') as f:
                pdf_bytes = f.read()
            
            # 使用MinerU解析
            pdf_bytes_list = [pdf_bytes]
            lang_list = ['ch']  # 默认中文
            
            results = hybrid_doc_analyze(
                pdf_bytes_list,
                lang_list,
                parse_method='auto',
                formula_enable=True,
                table_enable=True
            )
            
            if results and len(results) > 0:
                page_result = results[0][page_num] if page_num < len(results[0]) else None
                if page_result:
                    return ToolResult(
                        success=True,
                        data=page_result,
                        metadata={
                            'pdf_path': pdf_path,
                            'page_num': page_num
                        }
                    )
                else:
                    return ToolResult(
                        success=False,
                        error=f"页码 {page_num} 超出范围"
                    )
            else:
                return ToolResult(
                    success=False,
                    error="MinerU解析失败，未返回结果"
                )
        
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"MinerU解析出错: {str(e)}"
            )


class MinerUClassifyTool(BaseTool):
    """
    MinerU PDF分类工具
    判断PDF类型（文本PDF或扫描PDF）
    """
    
    def __init__(self):
        super().__init__(
            name="MinerUClassify",
            description="判断PDF类型（文本PDF或扫描PDF）。输入: PDF路径"
        )
    
    def validate_input(self, pdf_path: str, *args, **kwargs) -> tuple[bool, Optional[str]]:
        """验证输入参数"""
        if not MINERU_AVAILABLE:
            return False, "MinerU未安装"
        
        if not os.path.exists(pdf_path):
            return False, f"PDF文件不存在: {pdf_path}"
        
        return True, None
    
    def execute(self, pdf_path: str, *args, **kwargs) -> ToolResult:
        """
        分类PDF
        
        Args:
            pdf_path: PDF文件路径
        
        Returns:
            ToolResult: 包含PDF类型的ToolResult
        """
        is_valid, error = self.validate_input(pdf_path)
        if not is_valid:
            return ToolResult(success=False, error=error)
        
        try:
            with open(pdf_path, 'rb') as f:
                pdf_bytes = f.read()
            
            pdf_type = classify(pdf_bytes)
            
            return ToolResult(
                success=True,
                data={
                    'type': pdf_type,
                    'needs_ocr': pdf_type == 'ocr',
                    'can_extract_text': pdf_type == 'txt'
                },
                metadata={'pdf_path': pdf_path}
            )
        
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"PDF分类出错: {str(e)}"
            )


class MinerUConvertToImageTool(BaseTool):
    """
    MinerU PDF转图片工具
    将PDF页面转换为图片
    """
    
    def __init__(self):
        super().__init__(
            name="MinerUConvertToImage",
            description="将PDF页面转换为图片。输入: PDF路径、页码（可选）、DPI（可选，默认300）"
        )
    
    def validate_input(self, pdf_path: str, page_num: Optional[int] = None, dpi: int = 300, *args, **kwargs) -> tuple[bool, Optional[str]]:
        """验证输入参数"""
        if not MINERU_AVAILABLE:
            return False, "MinerU未安装"
        
        if not os.path.exists(pdf_path):
            return False, f"PDF文件不存在: {pdf_path}"
        
        if dpi <= 0:
            return False, "DPI必须大于0"
        
        return True, None
    
    def execute(self, pdf_path: str, page_num: Optional[int] = None, dpi: int = 300, *args, **kwargs) -> ToolResult:
        """
        转换PDF为图片
        
        Args:
            pdf_path: PDF文件路径
            page_num: 页码（可选，如果为None则转换所有页面）
            dpi: DPI设置，默认300
        
        Returns:
            ToolResult: 包含图片路径列表的ToolResult
        """
        is_valid, error = self.validate_input(pdf_path, page_num, dpi)
        if not is_valid:
            return ToolResult(success=False, error=error)
        
        try:
            with open(pdf_path, 'rb') as f:
                pdf_bytes = f.read()
            
            # 转换PDF为图片
            images_list, pdf_doc = load_images_from_pdf(
                pdf_bytes,
                dpi=dpi,
                start_page_id=page_num if page_num is not None else 0,
                end_page_id=page_num if page_num is not None else None,
                image_type=ImageType.PIL,
                threads=4
            )
            
            # 保存图片
            output_dir = Path(pdf_path).parent / "images"
            output_dir.mkdir(exist_ok=True)
            
            image_paths = []
            for i, img_dict in enumerate(images_list):
                pil_img = img_dict.get('img_pil')
                if pil_img:
                    page_idx = page_num if page_num is not None else i
                    image_path = output_dir / f"page_{page_idx}.png"
                    pil_img.save(image_path)
                    image_paths.append(str(image_path))
            
            pdf_doc.close()
            
            return ToolResult(
                success=True,
                data={
                    'image_paths': image_paths,
                    'count': len(image_paths)
                },
                metadata={
                    'pdf_path': pdf_path,
                    'page_num': page_num,
                    'dpi': dpi
                }
            )
        
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"PDF转图片出错: {str(e)}"
            )


class MinerUTools:
    """
    MinerU工具集合
    提供统一的工具访问接口
    """
    
    def __init__(self):
        """初始化MinerU工具集合"""
        self.parse_tool = MinerUParseTool()
        self.classify_tool = MinerUClassifyTool()
        self.convert_to_image_tool = MinerUConvertToImageTool()
    
    def get_all_tools(self) -> List[BaseTool]:
        """
        获取所有工具
        
        Returns:
            工具列表
        """
        return [
            self.parse_tool,
            self.classify_tool,
            self.convert_to_image_tool,
        ]
    
    @staticmethod
    def is_available() -> bool:
        """
        检查MinerU是否可用
        
        Returns:
            是否可用
        """
        return MINERU_AVAILABLE

