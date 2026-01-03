"""
PDF转换器pdf2image相关测试
专门测试PDFConverter中使用pdf2image的功能
"""
import os
import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import tempfile

from src.pdf.converter import PDFConverter


class TestPDFConverterPdf2Image:
    """PDFConverter pdf2image功能测试类"""
    
    @pytest.fixture
    def temp_pdf_file(self, tmp_path):
        """创建临时PDF文件"""
        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_bytes(b"fake pdf content")
        return str(pdf_path)
    
    @pytest.fixture
    def temp_dir(self, tmp_path):
        """创建临时目录"""
        return str(tmp_path / "output")
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', False)
    @patch('src.pdf.converter.PDFIUM_AVAILABLE', False)
    @patch('src.pdf.converter.PDF2IMAGE_AVAILABLE', True)
    @patch('os.path.exists')
    @patch('os.makedirs')
    def test_convert_with_pdf2image_all_pages(
        self, mock_makedirs, mock_exists,
        temp_pdf_file, temp_dir
    ):
        """测试使用pdf2image转换所有页面"""
        mock_exists.return_value = True
        
        # Mock PIL图片
        mock_image1 = MagicMock()
        mock_image1.save = Mock()
        mock_image2 = MagicMock()
        mock_image2.save = Mock()
        
        # 直接mock converter模块中的函数
        import src.pdf.converter as converter_module
        mock_convert_from_path = MagicMock()
        mock_convert_from_path.return_value = [mock_image1, mock_image2]
        
        original_convert = getattr(converter_module, 'convert_from_path', None)
        converter_module.convert_from_path = mock_convert_from_path
        
        try:
            converter = PDFConverter(output_dir=temp_dir, prefer_mineru=False)
            results = converter.convert_to_images(temp_pdf_file, page_num=None, dpi=300)
            
            assert len(results) == 2
            assert all('image_path' in r for r in results)
            assert results[0]['page_num'] == 0
            assert results[0]['page_index'] == 1
            assert results[1]['page_num'] == 1
            assert results[1]['page_index'] == 2
            
            # 验证调用参数
            mock_convert_from_path.assert_called_once()
            call_kwargs = mock_convert_from_path.call_args[1]
            assert call_kwargs['dpi'] == 300
            assert call_kwargs['first_page'] is None
            assert call_kwargs['last_page'] is None
        finally:
            if original_convert is not None:
                converter_module.convert_from_path = original_convert
            elif hasattr(converter_module, 'convert_from_path'):
                delattr(converter_module, 'convert_from_path')
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', False)
    @patch('src.pdf.converter.PDFIUM_AVAILABLE', False)
    @patch('src.pdf.converter.PDF2IMAGE_AVAILABLE', True)
    @patch('os.path.exists')
    @patch('os.makedirs')
    def test_convert_with_pdf2image_single_page(
        self, mock_makedirs, mock_exists,
        temp_pdf_file, temp_dir
    ):
        """测试使用pdf2image转换单页"""
        mock_exists.return_value = True
        
        mock_image = MagicMock()
        mock_image.save = Mock()
        
        import src.pdf.converter as converter_module
        mock_convert_from_path = MagicMock()
        mock_convert_from_path.return_value = [mock_image]
        
        original_convert = getattr(converter_module, 'convert_from_path', None)
        converter_module.convert_from_path = mock_convert_from_path
        
        try:
            converter = PDFConverter(output_dir=temp_dir, prefer_mineru=False)
            results = converter.convert_to_images(temp_pdf_file, page_num=2, dpi=200)
            
            assert len(results) == 1
            assert results[0]['page_num'] == 2
            assert results[0]['page_index'] == 3
            
            # 验证单页转换参数（pdf2image使用1-based页码）
            call_kwargs = mock_convert_from_path.call_args[1]
            assert call_kwargs['first_page'] == 3  # page_num=2 -> first_page=3 (1-based)
            assert call_kwargs['last_page'] == 3
        finally:
            if original_convert is not None:
                converter_module.convert_from_path = original_convert
            elif hasattr(converter_module, 'convert_from_path'):
                delattr(converter_module, 'convert_from_path')
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', False)
    @patch('src.pdf.converter.PDFIUM_AVAILABLE', False)
    @patch('src.pdf.converter.PDF2IMAGE_AVAILABLE', True)
    @patch('os.path.exists')
    @patch('os.makedirs')
    def test_convert_with_pdf2image_no_images(
        self, mock_makedirs, mock_exists,
        temp_pdf_file, temp_dir
    ):
        """测试pdf2image返回空列表"""
        mock_exists.return_value = True
        
        import src.pdf.converter as converter_module
        mock_convert_from_path = MagicMock()
        mock_convert_from_path.return_value = []
        
        original_convert = getattr(converter_module, 'convert_from_path', None)
        converter_module.convert_from_path = mock_convert_from_path
        
        try:
            converter = PDFConverter(output_dir=temp_dir, prefer_mineru=False)
            results = converter.convert_to_images(temp_pdf_file)
            
            assert len(results) == 0
        finally:
            if original_convert is not None:
                converter_module.convert_from_path = original_convert
            elif hasattr(converter_module, 'convert_from_path'):
                delattr(converter_module, 'convert_from_path')
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', False)
    @patch('src.pdf.converter.PDFIUM_AVAILABLE', False)
    @patch('src.pdf.converter.PDF2IMAGE_AVAILABLE', True)
    @patch('os.path.exists')
    def test_convert_with_pdf2image_exception(
        self, mock_exists, temp_pdf_file, temp_dir
    ):
        """测试pdf2image转换时发生异常"""
        mock_exists.return_value = True
        
        import src.pdf.converter as converter_module
        mock_convert_from_path = MagicMock()
        mock_convert_from_path.side_effect = Exception("pdf2image转换错误")
        
        original_convert = getattr(converter_module, 'convert_from_path', None)
        converter_module.convert_from_path = mock_convert_from_path
        
        try:
            converter = PDFConverter(output_dir=temp_dir, prefer_mineru=False)
            
            with pytest.raises(Exception, match="pdf2image转换错误"):
                converter.convert_to_images(temp_pdf_file)
        finally:
            if original_convert is not None:
                converter_module.convert_from_path = original_convert
            elif hasattr(converter_module, 'convert_from_path'):
                delattr(converter_module, 'convert_from_path')
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', False)
    @patch('src.pdf.converter.PDFIUM_AVAILABLE', False)
    @patch('src.pdf.converter.PDF2IMAGE_AVAILABLE', True)
    @patch('os.path.exists')
    @patch('os.makedirs')
    def test_convert_with_pdf2image_custom_dpi(
        self, mock_makedirs, mock_exists,
        temp_pdf_file, temp_dir
    ):
        """测试使用自定义DPI"""
        mock_exists.return_value = True
        
        mock_image = MagicMock()
        mock_image.save = Mock()
        
        import src.pdf.converter as converter_module
        mock_convert_from_path = MagicMock()
        mock_convert_from_path.return_value = [mock_image]
        
        original_convert = getattr(converter_module, 'convert_from_path', None)
        converter_module.convert_from_path = mock_convert_from_path
        
        try:
            converter = PDFConverter(output_dir=temp_dir, prefer_mineru=False, dpi=150)
            results = converter.convert_to_images(temp_pdf_file, dpi=600)
            
            # 验证使用了自定义DPI
            call_kwargs = mock_convert_from_path.call_args[1]
            assert call_kwargs['dpi'] == 600
        finally:
            if original_convert is not None:
                converter_module.convert_from_path = original_convert
            elif hasattr(converter_module, 'convert_from_path'):
                delattr(converter_module, 'convert_from_path')
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', False)
    @patch('src.pdf.converter.PDFIUM_AVAILABLE', False)
    @patch('src.pdf.converter.PDF2IMAGE_AVAILABLE', True)
    @patch('os.path.exists')
    @patch('os.makedirs')
    def test_convert_with_pdf2image_default_output_dir(
        self, mock_makedirs, mock_exists,
        temp_pdf_file, temp_dir
    ):
        """测试使用默认输出目录"""
        mock_exists.return_value = True
        
        mock_image = MagicMock()
        mock_image.save = Mock()
        
        import src.pdf.converter as converter_module
        mock_convert_from_path = MagicMock()
        mock_convert_from_path.return_value = [mock_image]
        
        original_convert = getattr(converter_module, 'convert_from_path', None)
        converter_module.convert_from_path = mock_convert_from_path
        
        try:
            # 不指定output_dir，应该使用PDF文件所在目录的images子目录
            converter = PDFConverter(prefer_mineru=False)
            results = converter.convert_to_images(temp_pdf_file)
            
            assert len(results) == 1
            # 验证输出目录
            mock_makedirs.assert_called()
            # 验证图片保存路径包含images目录
            assert 'images' in results[0]['image_path']
        finally:
            if original_convert is not None:
                converter_module.convert_from_path = original_convert
            elif hasattr(converter_module, 'convert_from_path'):
                delattr(converter_module, 'convert_from_path')
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', False)
    @patch('src.pdf.converter.PDFIUM_AVAILABLE', False)
    @patch('src.pdf.converter.PDF2IMAGE_AVAILABLE', True)
    @patch('os.path.exists')
    @patch('os.makedirs')
    def test_convert_with_pdf2image_page_naming(
        self, mock_makedirs, mock_exists,
        temp_pdf_file, temp_dir
    ):
        """测试页面命名"""
        mock_exists.return_value = True
        
        mock_image1 = MagicMock()
        mock_image1.save = Mock()
        mock_image2 = MagicMock()
        mock_image2.save = Mock()
        
        import src.pdf.converter as converter_module
        mock_convert_from_path = MagicMock()
        mock_convert_from_path.return_value = [mock_image1, mock_image2]
        
        original_convert = getattr(converter_module, 'convert_from_path', None)
        converter_module.convert_from_path = mock_convert_from_path
        
        try:
            converter = PDFConverter(output_dir=temp_dir, prefer_mineru=False)
            results = converter.convert_to_images(temp_pdf_file)
            
            # 验证文件名格式
            assert 'test_page_1.png' in results[0]['image_path']
            assert 'test_page_2.png' in results[1]['image_path']
        finally:
            if original_convert is not None:
                converter_module.convert_from_path = original_convert
            elif hasattr(converter_module, 'convert_from_path'):
                delattr(converter_module, 'convert_from_path')
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', False)
    @patch('src.pdf.converter.PDFIUM_AVAILABLE', False)
    @patch('src.pdf.converter.PDF2IMAGE_AVAILABLE', True)
    def test_prefer_mineru_false_uses_pdf2image(self, temp_pdf_file, temp_dir):
        """测试prefer_mineru=False时使用pdf2image"""
        # 这个测试只需要验证prefer_mineru设置，不需要实际调用转换
        converter = PDFConverter(output_dir=temp_dir, prefer_mineru=False)
        assert converter.prefer_mineru is False

