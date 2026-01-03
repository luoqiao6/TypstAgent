"""
PDF转换器默认值处理测试
测试默认输出目录、DPI等默认值处理
"""
import os
import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import tempfile

from src.pdf.converter import PDFConverter


class TestPDFConverterDefaults:
    """PDFConverter默认值处理测试类"""
    
    @pytest.fixture
    def temp_pdf_file(self, tmp_path):
        """创建临时PDF文件"""
        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_bytes(b"fake pdf content")
        return str(pdf_path)
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', False)
    @patch('src.pdf.converter.PDFIUM_AVAILABLE', True)
    @patch('pypdfium2.PdfDocument')
    @patch('os.path.exists')
    @patch('os.makedirs')
    def test_default_output_dir(
        self, mock_makedirs, mock_exists, mock_pdf_doc_class, temp_pdf_file
    ):
        """测试默认输出目录（使用PDF文件所在目录的images子目录）"""
        mock_exists.return_value = True
        
        # Mock PDF文档
        mock_doc = Mock()
        mock_page = Mock()
        mock_bitmap = Mock()
        mock_pil_image = Mock()
        mock_pil_image.save = Mock()
        
        mock_bitmap.to_pil.return_value = mock_pil_image
        mock_bitmap.close = Mock()
        mock_page.render.return_value = mock_bitmap
        mock_doc.__len__ = Mock(return_value=1)
        mock_doc.__getitem__ = Mock(return_value=mock_page)
        mock_doc.close = Mock()
        mock_pdf_doc_class.return_value = mock_doc
        
        # 不指定output_dir和self.output_dir
        converter = PDFConverter(output_dir=None, prefer_mineru=False)
        results = converter.convert_to_images(temp_pdf_file, output_dir=None)
        
        # 验证使用了默认目录（PDF文件所在目录的images子目录）
        pdf_dir = os.path.dirname(temp_pdf_file)
        expected_dir = os.path.join(pdf_dir, "images")
        mock_makedirs.assert_called_with(expected_dir, exist_ok=True)
        
        # 验证图片路径包含images目录
        assert len(results) == 1
        assert 'images' in results[0]['image_path']
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', False)
    @patch('src.pdf.converter.PDFIUM_AVAILABLE', True)
    @patch('pypdfium2.PdfDocument')
    @patch('os.path.exists')
    @patch('os.makedirs')
    def test_custom_output_dir_in_init(
        self, mock_makedirs, mock_exists, mock_pdf_doc_class, temp_pdf_file, tmp_path
    ):
        """测试在初始化时指定output_dir"""
        mock_exists.return_value = True
        
        mock_doc = Mock()
        mock_page = Mock()
        mock_bitmap = Mock()
        mock_pil_image = Mock()
        mock_pil_image.save = Mock()
        
        mock_bitmap.to_pil.return_value = mock_pil_image
        mock_bitmap.close = Mock()
        mock_page.render.return_value = mock_bitmap
        mock_doc.__len__ = Mock(return_value=1)
        mock_doc.__getitem__ = Mock(return_value=mock_page)
        mock_doc.close = Mock()
        mock_pdf_doc_class.return_value = mock_doc
        
        custom_dir = str(tmp_path / "custom_output")
        converter = PDFConverter(output_dir=custom_dir, prefer_mineru=False)
        results = converter.convert_to_images(temp_pdf_file, output_dir=None)
        
        # 验证使用了初始化时指定的目录
        mock_makedirs.assert_called_with(custom_dir, exist_ok=True)
        assert custom_dir in results[0]['image_path']
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', False)
    @patch('src.pdf.converter.PDFIUM_AVAILABLE', True)
    @patch('pypdfium2.PdfDocument')
    @patch('os.path.exists')
    @patch('os.makedirs')
    def test_override_output_dir_in_call(
        self, mock_makedirs, mock_exists, mock_pdf_doc_class, temp_pdf_file, tmp_path
    ):
        """测试在调用时覆盖output_dir"""
        mock_exists.return_value = True
        
        mock_doc = Mock()
        mock_page = Mock()
        mock_bitmap = Mock()
        mock_pil_image = Mock()
        mock_pil_image.save = Mock()
        
        mock_bitmap.to_pil.return_value = mock_pil_image
        mock_bitmap.close = Mock()
        mock_page.render.return_value = mock_bitmap
        mock_doc.__len__ = Mock(return_value=1)
        mock_doc.__getitem__ = Mock(return_value=mock_page)
        mock_doc.close = Mock()
        mock_pdf_doc_class.return_value = mock_doc
        
        init_dir = str(tmp_path / "init_dir")
        override_dir = str(tmp_path / "override_dir")
        
        converter = PDFConverter(output_dir=init_dir, prefer_mineru=False)
        results = converter.convert_to_images(temp_pdf_file, output_dir=override_dir)
        
        # 验证使用了调用时指定的目录（覆盖初始化时的目录）
        mock_makedirs.assert_called_with(override_dir, exist_ok=True)
        assert override_dir in results[0]['image_path']
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', False)
    @patch('src.pdf.converter.PDFIUM_AVAILABLE', True)
    @patch('pypdfium2.PdfDocument')
    @patch('os.path.exists')
    @patch('os.makedirs')
    def test_default_dpi(
        self, mock_makedirs, mock_exists, mock_pdf_doc_class, temp_pdf_file
    ):
        """测试默认DPI（300）"""
        mock_exists.return_value = True
        
        mock_doc = Mock()
        mock_page = Mock()
        mock_bitmap = Mock()
        mock_pil_image = Mock()
        mock_pil_image.save = Mock()
        
        mock_bitmap.to_pil.return_value = mock_pil_image
        mock_bitmap.close = Mock()
        mock_page.render.return_value = mock_bitmap
        mock_doc.__len__ = Mock(return_value=1)
        mock_doc.__getitem__ = Mock(return_value=mock_page)
        mock_doc.close = Mock()
        mock_pdf_doc_class.return_value = mock_doc
        
        converter = PDFConverter(prefer_mineru=False)  # 默认DPI=300
        results = converter.convert_to_images(temp_pdf_file, dpi=None)
        
        # 验证使用了默认DPI（通过scale计算：dpi/72.0）
        mock_page.render.assert_called_once()
        call_kwargs = mock_page.render.call_args[1]
        expected_scale = 300 / 72.0
        assert abs(call_kwargs['scale'] - expected_scale) < 0.01
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', False)
    @patch('src.pdf.converter.PDFIUM_AVAILABLE', True)
    @patch('pypdfium2.PdfDocument')
    @patch('os.path.exists')
    @patch('os.makedirs')
    def test_custom_dpi_in_init(
        self, mock_makedirs, mock_exists, mock_pdf_doc_class, temp_pdf_file
    ):
        """测试在初始化时指定DPI"""
        mock_exists.return_value = True
        
        mock_doc = Mock()
        mock_page = Mock()
        mock_bitmap = Mock()
        mock_pil_image = Mock()
        mock_pil_image.save = Mock()
        
        mock_bitmap.to_pil.return_value = mock_pil_image
        mock_bitmap.close = Mock()
        mock_page.render.return_value = mock_bitmap
        mock_doc.__len__ = Mock(return_value=1)
        mock_doc.__getitem__ = Mock(return_value=mock_page)
        mock_doc.close = Mock()
        mock_pdf_doc_class.return_value = mock_doc
        
        converter = PDFConverter(dpi=150, prefer_mineru=False)
        results = converter.convert_to_images(temp_pdf_file, dpi=None)
        
        # 验证使用了初始化时指定的DPI
        call_kwargs = mock_page.render.call_args[1]
        expected_scale = 150 / 72.0
        assert abs(call_kwargs['scale'] - expected_scale) < 0.01
    
    @patch('src.pdf.converter.MINERU_AVAILABLE', False)
    @patch('src.pdf.converter.PDFIUM_AVAILABLE', True)
    @patch('pypdfium2.PdfDocument')
    @patch('os.path.exists')
    @patch('os.makedirs')
    def test_override_dpi_in_call(
        self, mock_makedirs, mock_exists, mock_pdf_doc_class, temp_pdf_file
    ):
        """测试在调用时覆盖DPI"""
        mock_exists.return_value = True
        
        mock_doc = Mock()
        mock_page = Mock()
        mock_bitmap = Mock()
        mock_pil_image = Mock()
        mock_pil_image.save = Mock()
        
        mock_bitmap.to_pil.return_value = mock_pil_image
        mock_bitmap.close = Mock()
        mock_page.render.return_value = mock_bitmap
        mock_doc.__len__ = Mock(return_value=1)
        mock_doc.__getitem__ = Mock(return_value=mock_page)
        mock_doc.close = Mock()
        mock_pdf_doc_class.return_value = mock_doc
        
        converter = PDFConverter(dpi=150, prefer_mineru=False)
        results = converter.convert_to_images(temp_pdf_file, dpi=600)
        
        # 验证使用了调用时指定的DPI（覆盖初始化时的DPI）
        call_kwargs = mock_page.render.call_args[1]
        expected_scale = 600 / 72.0
        assert abs(call_kwargs['scale'] - expected_scale) < 0.01

