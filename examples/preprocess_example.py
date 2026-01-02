"""
PDF预处理模块使用示例
"""
import os
from pathlib import Path

# 添加项目根目录到路径
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.pdf import PDFPreprocessor, PDFSplitter, PDFConverter


def example_preprocessor():
    """示例1: 使用PDFPreprocessor进行完整预处理"""
    print("=" * 60)
    print("示例1: 使用PDFPreprocessor进行完整预处理")
    print("=" * 60)
    
    pdf_path = "input.pdf"  # 替换为实际的PDF路径
    
    if not os.path.exists(pdf_path):
        print(f"⚠️ PDF文件不存在: {pdf_path}")
        print("请将示例中的路径替换为实际的PDF文件路径")
        return
    
    # 使用上下文管理器（自动清理临时文件）
    with PDFPreprocessor(dpi=300) as preprocessor:
        # 执行预处理
        result = preprocessor.preprocess(
            pdf_path,
            output_dir="./output/preprocess"
        )
        
        # 查看结果
        print(f"\n预处理结果:")
        print(f"  总页数: {result['total_pages']}")
        print(f"  工作目录: {result['work_dir']}")
        print(f"  单页PDF数量: {len(result['split_pdfs'])}")
        print(f"  页面图片数量: {len(result['page_images'])}")
        
        # 获取第一页信息
        page_info = preprocessor.get_page_info(result, page_num=0)
        if page_info:
            print(f"\n第1页信息:")
            print(f"  PDF路径: {page_info['pdf_path']}")
            print(f"  图片路径: {page_info['image_path']}")


def example_splitter():
    """示例2: 单独使用PDFSplitter"""
    print("\n" + "=" * 60)
    print("示例2: 单独使用PDFSplitter")
    print("=" * 60)
    
    pdf_path = "input.pdf"  # 替换为实际的PDF路径
    
    if not os.path.exists(pdf_path):
        print(f"⚠️ PDF文件不存在: {pdf_path}")
        return
    
    splitter = PDFSplitter()
    
    # 获取PDF信息
    info = splitter.get_pdf_info(pdf_path)
    print(f"PDF信息:")
    print(f"  总页数: {info['total_pages']}")
    print(f"  文件大小: {info['file_size'] / 1024 / 1024:.2f} MB")
    
    # 拆分PDF
    split_pdfs = splitter.split(
        pdf_path,
        output_dir="./output/split",
        start_page=0,
        end_page=2  # 只拆分前3页作为示例
    )
    
    print(f"\n拆分结果:")
    for pdf_info in split_pdfs:
        print(f"  第 {pdf_info['page_index']} 页: {pdf_info['pdf_path']}")


def example_converter():
    """示例3: 单独使用PDFConverter"""
    print("\n" + "=" * 60)
    print("示例3: 单独使用PDFConverter")
    print("=" * 60)
    
    pdf_path = "input.pdf"  # 替换为实际的PDF路径
    
    if not os.path.exists(pdf_path):
        print(f"⚠️ PDF文件不存在: {pdf_path}")
        return
    
    converter = PDFConverter(dpi=300, prefer_mineru=True)
    
    # 转换所有页面
    images = converter.convert_to_images(
        pdf_path,
        output_dir="./output/images"
    )
    
    print(f"\n转换结果:")
    for img_info in images:
        print(f"  第 {img_info['page_index']} 页: {img_info['image_path']}")


if __name__ == "__main__":
    # 运行示例
    print("PDF预处理模块使用示例\n")
    
    # 示例1: 完整预处理
    example_preprocessor()
    
    # 示例2: 单独使用拆分器
    # example_splitter()
    
    # 示例3: 单独使用转换器
    # example_converter()
    
    print("\n✅ 示例运行完成！")

