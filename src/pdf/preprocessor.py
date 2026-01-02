"""
PDF预处理器
整合PDF拆分和转换功能，提供统一的预处理接口
"""
import os
import shutil
from typing import List, Dict, Optional, Any
from pathlib import Path
import tempfile

from .splitter import PDFSplitter
from .converter import PDFConverter


class PDFPreprocessor:
    """
    PDF预处理器
    负责PDF的拆分、转图片等预处理工作
    """
    
    def __init__(
        self,
        work_dir: Optional[str] = None,
        dpi: int = 300,
        keep_temp_files: bool = False
    ):
        """
        初始化PDF预处理器
        
        Args:
            work_dir: 工作目录，如果为None则使用临时目录
            dpi: 图片DPI，默认300
            keep_temp_files: 是否保留临时文件
        """
        self.work_dir = work_dir
        self.dpi = dpi
        self.keep_temp_files = keep_temp_files
        self.temp_dir: Optional[str] = None
        
        # 初始化拆分器和转换器
        self.splitter = PDFSplitter()
        self.converter = PDFConverter(dpi=dpi)
    
    def preprocess(
        self,
        pdf_path: str,
        output_dir: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        预处理PDF文件
        
        执行以下操作：
        1. 获取PDF信息（页数等）
        2. 拆分PDF为单页PDF文件
        3. 将每页PDF转换为图片
        
        Args:
            pdf_path: 输入PDF文件路径
            output_dir: 输出目录，如果为None则使用工作目录
        
        Returns:
            预处理结果字典，包含:
            {
                'pdf_info': {...},           # PDF信息
                'split_pdfs': [...],          # 单页PDF列表
                'page_images': [...],        # 页面图片列表
                'work_dir': str,              # 工作目录
                'total_pages': int            # 总页数
            }
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF文件不存在: {pdf_path}")
        
        print(f"\n{'='*60}")
        print(f"开始预处理PDF: {pdf_path}")
        print(f"{'='*60}")
        
        # 确定工作目录
        if output_dir is None:
            if self.work_dir:
                work_dir = self.work_dir
            else:
                # 创建临时目录
                self.temp_dir = tempfile.mkdtemp(prefix="typst_agent_")
                work_dir = self.temp_dir
        else:
            work_dir = output_dir
        
        os.makedirs(work_dir, exist_ok=True)
        
        # 1. 获取PDF信息
        print("\n📄 步骤1: 获取PDF信息...")
        pdf_info = self.splitter.get_pdf_info(pdf_path)
        total_pages = pdf_info['total_pages']
        print(f"  ✅ PDF总页数: {total_pages}")
        print(f"  ✅ 文件大小: {pdf_info['file_size'] / 1024 / 1024:.2f} MB")
        
        # 2. 拆分PDF为单页
        print(f"\n📄 步骤2: 拆分PDF为单页...")
        split_dir = os.path.join(work_dir, "split_pdfs")
        split_pdfs = self.splitter.split(
            pdf_path,
            output_dir=split_dir,
            start_page=0,
            end_page=None
        )
        print(f"  ✅ 已拆分 {len(split_pdfs)} 页")
        
        # 3. 转换每页为图片
        print(f"\n📄 步骤3: 转换PDF页面为图片...")
        image_dir = os.path.join(work_dir, "images")
        page_images = []
        
        for split_info in split_pdfs:
            page_num = split_info['page_num']
            single_page_pdf = split_info['pdf_path']
            
            # 转换单页PDF为图片
            images = self.converter.convert_to_images(
                single_page_pdf,
                output_dir=image_dir,
                page_num=0,  # 单页PDF的第一页（索引0）
                dpi=self.dpi
            )
            
            if images:
                # 更新页码信息
                image_info = images[0]
                image_info['page_num'] = page_num
                image_info['page_index'] = page_num + 1
                page_images.append(image_info)
        
        print(f"  ✅ 已转换 {len(page_images)} 页为图片")
        
        # 构建结果
        result = {
            'pdf_info': pdf_info,
            'split_pdfs': split_pdfs,
            'page_images': page_images,
            'work_dir': work_dir,
            'total_pages': total_pages,
            'original_pdf_path': pdf_path
        }
        
        print(f"\n✅ PDF预处理完成！")
        print(f"  工作目录: {work_dir}")
        print(f"  单页PDF: {len(split_pdfs)} 个")
        print(f"  页面图片: {len(page_images)} 个")
        
        return result
    
    def get_page_info(
        self,
        preprocess_result: Dict[str, Any],
        page_num: int
    ) -> Optional[Dict[str, Any]]:
        """
        获取指定页面的信息
        
        Args:
            preprocess_result: 预处理结果
            page_num: 页码（从0开始）
        
        Returns:
            页面信息字典，包含:
            {
                'page_num': int,
                'page_index': int,
                'pdf_path': str,      # 单页PDF路径
                'image_path': str     # 页面图片路径
            }
        """
        if page_num < 0 or page_num >= preprocess_result['total_pages']:
            return None
        
        # 查找对应的拆分PDF和图片
        split_pdf = next(
            (pdf for pdf in preprocess_result['split_pdfs'] 
             if pdf['page_num'] == page_num),
            None
        )
        page_image = next(
            (img for img in preprocess_result['page_images'] 
             if img['page_num'] == page_num),
            None
        )
        
        if not split_pdf or not page_image:
            return None
        
        return {
            'page_num': page_num,
            'page_index': page_num + 1,
            'pdf_path': split_pdf['pdf_path'],
            'image_path': page_image['image_path']
        }
    
    def cleanup(self):
        """
        清理临时文件
        """
        if self.temp_dir and os.path.exists(self.temp_dir) and not self.keep_temp_files:
            try:
                shutil.rmtree(self.temp_dir)
                print(f"✅ 已清理临时目录: {self.temp_dir}")
            except Exception as e:
                print(f"⚠️ 清理临时目录失败: {e}")
    
    def __enter__(self):
        """上下文管理器入口"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口，自动清理"""
        if not self.keep_temp_files:
            self.cleanup()

