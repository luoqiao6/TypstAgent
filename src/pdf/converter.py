"""
PDF转换器
将PDF页面转换为图片
使用MinerU工具或直接使用PDF库
"""
import os
from typing import List, Dict, Optional, Any
from pathlib import Path

# 尝试导入MinerU
try:
    from mineru.utils.pdf_image_tools import load_images_from_pdf
    from mineru.utils.enum_class import ImageType
    MINERU_AVAILABLE = True
except ImportError:
    MINERU_AVAILABLE = False
    # 定义一个默认的ImageType枚举，避免NameError
    class ImageType:
        PIL = "PIL"

# 尝试导入PDF处理库
try:
    import pypdfium2 as pdfium
    PDFIUM_AVAILABLE = True
except ImportError:
    PDFIUM_AVAILABLE = False

# 尝试导入pdf2image
try:
    from pdf2image import convert_from_path
    PDF2IMAGE_AVAILABLE = True
except ImportError:
    PDF2IMAGE_AVAILABLE = False


class PDFConverter:
    """
    PDF转换器
    将PDF页面转换为图片
    """
    
    def __init__(
        self,
        output_dir: Optional[str] = None,
        dpi: int = 300,
        prefer_mineru: bool = True
    ):
        """
        初始化PDF转换器
        
        Args:
            output_dir: 输出目录，如果为None则使用临时目录
            dpi: 图片DPI，默认300
            prefer_mineru: 是否优先使用MinerU（如果可用）
        """
        self.output_dir = output_dir
        self.dpi = dpi
        self.prefer_mineru = prefer_mineru
        self._check_dependencies()
    
    def _check_dependencies(self):
        """检查依赖是否可用"""
        if not MINERU_AVAILABLE and not PDFIUM_AVAILABLE and not PDF2IMAGE_AVAILABLE:
            raise RuntimeError(
                "PDF转图片库未安装。请安装以下之一: "
                "mineru, pypdfium2, 或 pdf2image"
            )
    
    def convert_to_images(
        self,
        pdf_path: str,
        output_dir: Optional[str] = None,
        page_num: Optional[int] = None,
        dpi: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        将PDF转换为图片
        
        Args:
            pdf_path: PDF文件路径
            output_dir: 输出目录，如果为None则使用self.output_dir
            page_num: 页码（从0开始），如果为None则转换所有页面
            dpi: DPI设置，如果为None则使用self.dpi
        
        Returns:
            图片信息列表，每个元素包含:
            {
                'page_num': int,      # 页码（从0开始）
                'image_path': str,     # 图片文件路径
                'page_index': int      # 页面索引（从1开始）
            }
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF文件不存在: {pdf_path}")
        
        # 确定输出目录
        if output_dir is None:
            output_dir = self.output_dir or os.path.join(
                os.path.dirname(pdf_path),
                "images"
            )
        
        os.makedirs(output_dir, exist_ok=True)
        
        # 确定DPI
        if dpi is None:
            dpi = self.dpi
        
        # 选择转换方法
        if self.prefer_mineru and MINERU_AVAILABLE:
            return self._convert_with_mineru(pdf_path, output_dir, page_num, dpi)
        elif PDFIUM_AVAILABLE:
            return self._convert_with_pdfium(pdf_path, output_dir, page_num, dpi)
        elif PDF2IMAGE_AVAILABLE:
            return self._convert_with_pdf2image(pdf_path, output_dir, page_num, dpi)
        else:
            raise RuntimeError("PDF转图片库不可用")
    
    def _convert_with_mineru(
        self,
        pdf_path: str,
        output_dir: str,
        page_num: Optional[int],
        dpi: int
    ) -> List[Dict[str, Any]]:
        """使用MinerU转换PDF为图片"""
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
        
        pdf_name = Path(pdf_path).stem
        results = []
        
        # 保存图片
        for i, img_dict in enumerate(images_list):
            pil_img = img_dict.get('img_pil')
            if pil_img:
                current_page_num = page_num if page_num is not None else i
                image_path = os.path.join(
                    output_dir,
                    f"{pdf_name}_page_{current_page_num + 1}.png"
                )
                pil_img.save(image_path, 'PNG')
                
                results.append({
                    'page_num': current_page_num,
                    'image_path': image_path,
                    'page_index': current_page_num + 1
                })
                
                print(f"  ✅ 已转换第 {current_page_num + 1} 页 -> {image_path}")
        
        pdf_doc.close()
        return results
    
    def _convert_with_pdfium(
        self,
        pdf_path: str,
        output_dir: str,
        page_num: Optional[int],
        dpi: int
    ) -> List[Dict[str, Any]]:
        """使用pypdfium2转换PDF为图片"""
        from PIL import Image
        
        pdf_doc = pdfium.PdfDocument(pdf_path)
        pdf_name = Path(pdf_path).stem
        results = []
        
        try:
            total_pages = len(pdf_doc)
            
            if page_num is not None:
                page_range = [page_num]
            else:
                page_range = range(total_pages)
            
            for page_num in page_range:
                page = pdf_doc[page_num]
                
                # 渲染页面为图片
                scale = dpi / 72.0
                bitmap = page.render(scale=scale)
                pil_image = bitmap.to_pil()
                bitmap.close()
                
                # 保存图片
                image_path = os.path.join(
                    output_dir,
                    f"{pdf_name}_page_{page_num + 1}.png"
                )
                pil_image.save(image_path, 'PNG')
                
                results.append({
                    'page_num': page_num,
                    'image_path': image_path,
                    'page_index': page_num + 1
                })
                
                print(f"  ✅ 已转换第 {page_num + 1} 页 -> {image_path}")
        
        finally:
            pdf_doc.close()
        
        return results
    
    def _convert_with_pdf2image(
        self,
        pdf_path: str,
        output_dir: str,
        page_num: Optional[int],
        dpi: int
    ) -> List[Dict[str, Any]]:
        """使用pdf2image转换PDF为图片"""
        pdf_name = Path(pdf_path).stem
        results = []
        
        if page_num is not None:
            # 转换单页
            first_page = page_num + 1
            last_page = page_num + 1
        else:
            first_page = None
            last_page = None
        
        images = convert_from_path(
            pdf_path,
            dpi=dpi,
            first_page=first_page,
            last_page=last_page
        )
        
        for i, image in enumerate(images):
            current_page_num = page_num if page_num is not None else i
            image_path = os.path.join(
                output_dir,
                f"{pdf_name}_page_{current_page_num + 1}.png"
            )
            image.save(image_path, 'PNG')
            
            results.append({
                'page_num': current_page_num,
                'image_path': image_path,
                'page_index': current_page_num + 1
            })
            
            print(f"  ✅ 已转换第 {current_page_num + 1} 页 -> {image_path}")
        
        return results

