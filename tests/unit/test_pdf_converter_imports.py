"""
PDF转换器导入和依赖检查测试
测试导入失败和依赖检查的错误处理
"""
import pytest
from unittest.mock import patch, MagicMock


class TestPDFConverterImports:
    """PDFConverter导入和依赖测试类"""
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', False)
    @patch('src.pdf.converter.PDFIUM_AVAILABLE', False)
    @patch('src.pdf.converter.PDF2IMAGE_AVAILABLE', False)
    def test_init_no_dependencies(self):
        """测试没有依赖时抛出错误"""
        from src.pdf.converter import PDFConverter
        
        with pytest.raises(RuntimeError, match="PDF转图片库未安装"):
            PDFConverter()
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', True)
    def test_init_with_mineru(self):
        """测试只有MinerU可用"""
        from src.pdf.converter import PDFConverter
        
        converter = PDFConverter()
        assert converter is not None
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', False)
    @patch('src.pdf.converter.PDFIUM_AVAILABLE', True)
    def test_init_with_pdfium(self):
        """测试只有PDFium可用"""
        from src.pdf.converter import PDFConverter
        
        converter = PDFConverter()
        assert converter is not None
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', False)
    @patch('src.pdf.converter.PDFIUM_AVAILABLE', False)
    @patch('src.pdf.converter.PDF2IMAGE_AVAILABLE', True)
    def test_init_with_pdf2image(self):
        """测试只有pdf2image可用"""
        from src.pdf.converter import PDFConverter
        
        converter = PDFConverter()
        assert converter is not None
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', False)
    @patch('src.pdf.converter.PDFIUM_AVAILABLE', False)
    @patch('src.pdf.converter.PDF2IMAGE_AVAILABLE', False)
    def test_check_dependencies_error_message(self):
        """测试依赖检查错误消息"""
        from src.pdf.converter import PDFConverter
        
        with pytest.raises(RuntimeError) as exc_info:
            PDFConverter()
        
        error_msg = str(exc_info.value)
        assert "PDF转图片库未安装" in error_msg
        assert "mineru" in error_msg or "pypdfium2" in error_msg or "pdf2image" in error_msg

