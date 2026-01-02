"""
PDF拆分器
将多页PDF拆分为单页PDF文件
"""
import os
from typing import List, Dict, Optional, Any
from pathlib import Path

# 尝试导入PDF处理库
try:
    import pypdfium2 as pdfium
    PDFIUM_AVAILABLE = True
except ImportError:
    PDFIUM_AVAILABLE = False
    try:
        from pypdf import PdfReader, PdfWriter
        PYPDF_AVAILABLE = True
    except ImportError:
        PYPDF_AVAILABLE = False
        print("⚠️ 警告: 未找到PDF处理库（pypdfium2或pypdf），PDF拆分功能将不可用")


class PDFSplitter:
    """
    PDF拆分器
    将多页PDF拆分为单页PDF文件
    """
    
    def __init__(self, output_dir: Optional[str] = None):
        """
        初始化PDF拆分器
        
        Args:
            output_dir: 输出目录，如果为None则使用临时目录
        """
        self.output_dir = output_dir
        self._check_dependencies()
    
    def _check_dependencies(self):
        """检查依赖是否可用"""
        if not PDFIUM_AVAILABLE and not PYPDF_AVAILABLE:
            raise RuntimeError(
                "PDF处理库未安装。请安装 pypdfium2 或 pypdf: "
                "pip install pypdfium2 或 pip install pypdf"
            )
    
    def get_page_count(self, pdf_path: str) -> int:
        """
        获取PDF总页数
        
        Args:
            pdf_path: PDF文件路径
        
        Returns:
            总页数
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF文件不存在: {pdf_path}")
        
        if PDFIUM_AVAILABLE:
            return self._get_page_count_pdfium(pdf_path)
        elif PYPDF_AVAILABLE:
            return self._get_page_count_pypdf(pdf_path)
        else:
            raise RuntimeError("PDF处理库不可用")
    
    def _get_page_count_pdfium(self, pdf_path: str) -> int:
        """使用pypdfium2获取页数"""
        pdf_doc = pdfium.PdfDocument(pdf_path)
        try:
            return len(pdf_doc)
        finally:
            pdf_doc.close()
    
    def _get_page_count_pypdf(self, pdf_path: str) -> int:
        """使用pypdf获取页数"""
        reader = PdfReader(pdf_path)
        return len(reader.pages)
    
    def split(
        self,
        pdf_path: str,
        output_dir: Optional[str] = None,
        start_page: int = 0,
        end_page: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        拆分PDF为单页PDF文件
        
        Args:
            pdf_path: 输入PDF文件路径
            output_dir: 输出目录，如果为None则使用self.output_dir
            start_page: 起始页码（从0开始）
            end_page: 结束页码（从0开始，包含），如果为None则处理到最后一页
        
        Returns:
            单页PDF文件信息列表，每个元素包含:
            {
                'page_num': int,  # 页码（从0开始）
                'pdf_path': str,   # 单页PDF文件路径
                'page_index': int  # 页面索引（从1开始，用于显示）
            }
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF文件不存在: {pdf_path}")
        
        # 确定输出目录
        if output_dir is None:
            output_dir = self.output_dir or os.path.join(
                os.path.dirname(pdf_path),
                f"{Path(pdf_path).stem}_pages"
            )
        
        os.makedirs(output_dir, exist_ok=True)
        
        # 获取总页数
        total_pages = self.get_page_count(pdf_path)
        
        # 确定结束页码
        if end_page is None:
            end_page = total_pages - 1
        else:
            end_page = min(end_page, total_pages - 1)
        
        if start_page < 0 or start_page >= total_pages:
            raise ValueError(f"起始页码 {start_page} 超出范围 [0, {total_pages-1}]")
        
        if end_page < start_page:
            raise ValueError(f"结束页码 {end_page} 小于起始页码 {start_page}")
        
        # 拆分PDF
        if PDFIUM_AVAILABLE:
            return self._split_pdfium(pdf_path, output_dir, start_page, end_page)
        elif PYPDF_AVAILABLE:
            return self._split_pypdf(pdf_path, output_dir, start_page, end_page)
        else:
            raise RuntimeError("PDF处理库不可用")
    
    def _split_pdfium(
        self,
        pdf_path: str,
        output_dir: str,
        start_page: int,
        end_page: int
    ) -> List[Dict[str, Any]]:
        """使用pypdfium2拆分PDF"""
        pdf_doc = pdfium.PdfDocument(pdf_path)
        pdf_name = Path(pdf_path).stem
        results = []
        
        try:
            for page_num in range(start_page, end_page + 1):
                # 创建新的单页PDF
                single_page_pdf = pdfium.PdfDocument.new()
                single_page_pdf.import_pages(pdf_doc, pages=[page_num])
                
                # 保存单页PDF
                output_path = os.path.join(
                    output_dir,
                    f"{pdf_name}_page_{page_num + 1}.pdf"
                )
                single_page_pdf.save(output_path)
                single_page_pdf.close()
                
                results.append({
                    'page_num': page_num,
                    'pdf_path': output_path,
                    'page_index': page_num + 1
                })
                
                print(f"  ✅ 已拆分第 {page_num + 1} 页 -> {output_path}")
        
        finally:
            pdf_doc.close()
        
        return results
    
    def _split_pypdf(
        self,
        pdf_path: str,
        output_dir: str,
        start_page: int,
        end_page: int
    ) -> List[Dict[str, Any]]:
        """使用pypdf拆分PDF"""
        reader = PdfReader(pdf_path)
        pdf_name = Path(pdf_path).stem
        results = []
        
        for page_num in range(start_page, end_page + 1):
            # 创建新的单页PDF
            writer = PdfWriter()
            writer.add_page(reader.pages[page_num])
            
            # 保存单页PDF
            output_path = os.path.join(
                output_dir,
                f"{pdf_name}_page_{page_num + 1}.pdf"
            )
            
            with open(output_path, 'wb') as f:
                writer.write(f)
            
            results.append({
                'page_num': page_num,
                'pdf_path': output_path,
                'page_index': page_num + 1
            })
            
            print(f"  ✅ 已拆分第 {page_num + 1} 页 -> {output_path}")
        
        return results
    
    def get_pdf_info(self, pdf_path: str) -> Dict[str, Any]:
        """
        获取PDF文件信息
        
        Args:
            pdf_path: PDF文件路径
        
        Returns:
            PDF信息字典，包含:
            {
                'total_pages': int,
                'file_size': int,  # 字节
                'file_path': str
            }
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF文件不存在: {pdf_path}")
        
        total_pages = self.get_page_count(pdf_path)
        file_size = os.path.getsize(pdf_path)
        
        return {
            'total_pages': total_pages,
            'file_size': file_size,
            'file_path': pdf_path
        }

